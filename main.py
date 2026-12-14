# main.py (portal web -> consolidação -> agente de reembolso -> e-mail)
import argparse

import config
from config import DIR_INPUTS, DIR_OUTPUTS, configurar_logging
from modules.agente_reembolso import AgenteReembolso, analisar_relatorio, criar_modelo
from modules.api_client import COTACOES_CONTINGENCIA, buscar_cotacoes
from modules.notificador import enviar_email, montar_email, salvar_previa
from modules.processor import consolidar_despesas
from modules.recuperador import EmbeddingsLocais
from loguru import logger


def executar_pipeline_completo(usar_web: bool = True, mandar_email: bool = True):
    configurar_logging()
    logger.info("Iniciando execução integrada do FinBot...")

    try:
        # Cria o agente antes de tudo: chave ou política ausente falha logo no início
        agente = AgenteReembolso(
            criar_modelo(config.DEEPSEEK_API_KEY, config.DEEPSEEK_BASE_URL, config.DEEPSEEK_MODEL),
            config.CAMINHO_POLITICA,
            EmbeddingsLocais(config.EMBEDDINGS_MODEL),
            config.RAG_TRECHOS,
            config.RAG_SECOES_FIXAS,
        )

        # 1. Automação web: baixa os arquivos do portal para inputs/
        if usar_web:
            from modules.web_automation import executar_robo_web
            executar_robo_web()

        # 2. Seleciona o CSV mais recente
        arquivos_csv = sorted(DIR_INPUTS.glob("*.csv"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not arquivos_csv:
            raise FileNotFoundError(f"Nenhum arquivo CSV encontrado em {DIR_INPUTS}.")
        arquivo_entrada = arquivos_csv[0]
        logger.info(f"Base selecionada para processamento: {arquivo_entrada.name}")

        # 3. Cotações + consolidação em BRL (salva localmente)
        cotacoes = buscar_cotacoes()
        consolidado = DIR_OUTPUTS / "despesas_consolidadas_finbot.csv"
        consolidar_despesas(arquivo_entrada, consolidado, cotacoes)

        # 4. Análise linha a linha pelo agente
        relatorio = DIR_OUTPUTS / "relatorio_reembolsos_analisado.csv"
        df, detalhes = analisar_relatorio(
            agente, consolidado, relatorio, cotacoes,
            cotacao_contingencia=cotacoes == COTACOES_CONTINGENCIA,
        )

        # 5. E-mail padrão (um único envio) + prévia em HTML
        email = montar_email(df, detalhes, agente.regras, config.EMAIL_REMETENTE,
                             config.EMAIL_DESTINATARIOS, str(relatorio))
        salvar_previa(email, DIR_OUTPUTS / "email_previa.html")
        if mandar_email:
            if not (config.EMAIL_REMETENTE and config.EMAIL_SENHA_APP and config.EMAIL_DESTINATARIOS):
                logger.error("E-mail não enviado: preencha as variáveis EMAIL_* no arquivo .env")
            else:
                try:
                    enviar_email(email, config.EMAIL_REMETENTE, config.EMAIL_SENHA_APP)
                except Exception as exc:
                    logger.error(f"Falha no envio do e-mail (relatório mantido em {relatorio}): {exc}")

        logger.success("=== Pipeline do FinBot finalizado ===")

    except Exception as exc:
        logger.exception(f"Falha crítica na execução do FinBot: {exc}")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FinBot: análise de reembolsos")
    parser.add_argument("--sem-web", action="store_true", help="usa o CSV que já está em inputs/")
    parser.add_argument("--sem-email", action="store_true", help="gera o relatório sem enviar e-mail")
    args = parser.parse_args()
    executar_pipeline_completo(usar_web=not args.sem_web, mandar_email=not args.sem_email)
