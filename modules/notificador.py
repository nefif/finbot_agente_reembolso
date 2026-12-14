# modules/notificador.py
"""
E-mail padrão da auditoria de reembolsos (Gmail com senha de app).

UM único e-mail, sempre com a mesma estrutura e os mesmos textos: resumo, gráficos,
aprovados, reprovados, análise humana e regras citadas. Só os dados e a data mudam.
Nenhum texto do e-mail é escrito pela IA, exceto o motivo quando não há regra aplicável.
"""
import base64
import smtplib
from datetime import date
from email.message import EmailMessage
from html import escape
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from loguru import logger

from modules.agente_reembolso import ANALISE, APROVADO, REPROVADO

ASSUNTO = "FinBot | Auditoria de Reembolsos - {data}"
INTRODUCAO = ("Olá,\n\nSegue o resultado da auditoria automática das solicitações de reembolso, "
              "conforme a política corporativa vigente.")
RODAPE = ("E-mail gerado automaticamente pelo FinBot. Os itens em análise humana precisam do "
          "parecer da diretoria financeira. O relatório completo fica salvo localmente: {arquivo}")

# (classificação, título da seção, cor do status, fundo claro), sempre nesta ordem
SECOES = [
    (APROVADO, "Aprovados", "#0ca30c", "#e7f6e7"),
    (REPROVADO, "Reprovados", "#d03b3b", "#fbeaea"),
    (ANALISE, "Precisam de análise humana", "#fab219", "#fef4dd"),
]
CELULA = "padding:7px 8px;border-bottom:1px solid #e1e0d9;vertical-align:top"


def _reais(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")


def _rotulo_regra(identificador: str, regras: dict[str, str]) -> str:
    """'Art. 3.3' + nome entre parênteses no início da regra, quando houver."""
    texto = regras.get(identificador, "")
    nome = texto[: texto.find(")") + 1] if texto.startswith("(") else ""
    return f"{identificador} {nome}".strip()


def _grafico(titulo: str, valores: list[float], rotulos: list[str]) -> bytes:
    figura, eixo = plt.subplots(figsize=(7.2, 2.1), dpi=200)
    nomes = [titulo_secao for _, titulo_secao, _, _ in SECOES]
    barras = eixo.barh(nomes, valores, color=[cor for _, _, cor, _ in SECOES], height=0.55)
    eixo.bar_label(barras, labels=rotulos, padding=5, fontsize=9, color="#0b0b0b")
    eixo.invert_yaxis()
    eixo.set_title(titulo, loc="left", fontsize=11, fontweight="bold", color="#0b0b0b")
    eixo.set_xlim(0, max(max(valores), 1) * 1.25)
    eixo.set_xticks([])
    eixo.tick_params(axis="y", length=0, labelsize=9, labelcolor="#52514e")
    for lado in ("top", "right", "bottom"):
        eixo.spines[lado].set_visible(False)
    eixo.spines["left"].set_color("#c3c2b7")
    figura.tight_layout()
    saida = BytesIO()
    figura.savefig(saida, format="png", facecolor="white")
    plt.close(figura)
    return saida.getvalue()


def _tabela(cabecalho: list[str], linhas: list[list[str]], direita: tuple[int, ...] = ()) -> str:
    def celulas(tag, valores, extra=""):
        return "".join(
            f'<{tag} style="{CELULA};text-align:{"right;white-space:nowrap" if i in direita else "left"};{extra}">'
            f"{escape(v)}</{tag}>"
            for i, v in enumerate(valores)
        )

    corpo = "".join(f"<tr>{celulas('td', linha)}</tr>" for linha in linhas)
    return ('<table width="100%" cellspacing="0" cellpadding="0" '
            'style="border-collapse:collapse;font-size:12px">'
            f"<tr>{celulas('th', cabecalho, 'background:#f4f3ef')}</tr>{corpo}</table>")


def montar_email(df: pd.DataFrame, detalhes: dict[int, dict], regras: dict[str, str],
                 remetente: str, destinatarios: list[str], nome_relatorio: str,
                 data: date | None = None) -> EmailMessage:
    df = df.reset_index(drop=True)
    data_texto = (data or date.today()).strftime("%d/%m/%Y")
    total_geral = df["valor_brl"].sum()

    resumo, quantidades, valores = [], [], []
    for tipo, titulo, _, _ in SECOES:
        grupo = df[df["classificacao"] == tipo]
        quantidades.append(len(grupo))
        valores.append(float(grupo["valor_brl"].sum()))
        parte = valores[-1] / total_geral * 100 if total_geral else 0
        resumo.append([titulo, str(len(grupo)), _reais(valores[-1]), f"{parte:.1f}%".replace(".", ",")])
    resumo.append(["Total", str(len(df)), _reais(total_geral), "100,0%" if total_geral else "0,0%"])
    cabecalho_resumo = ["Situação", "Solicitações", "Valor (BRL)", "% do valor"]

    graficos = [
        ("qtd", "Gráfico de solicitações por situação",
         _grafico("Solicitações por situação", quantidades, [str(q) for q in quantidades])),
        ("valor", "Gráfico de valor em reais por situação",
         _grafico("Valor por situação (BRL)", valores, [_reais(v) for v in valores])),
    ]

    texto = [INTRODUCAO, "", "RESUMO"]
    texto += [f"- {l[0]}: {l[1]} solicitações, {l[2]} ({l[3]})" for l in resumo]
    html = [
        '<div style="font-family:Arial,sans-serif;color:#0b0b0b;max-width:760px;margin:0 auto">',
        '<div style="background:#14213d;color:#ffffff;padding:20px 24px">'
        '<div style="font-size:20px;font-weight:bold">FinBot | Auditoria de Reembolsos</div>'
        f'<div style="font-size:13px;margin-top:4px">{data_texto}</div></div>',
        f'<p style="font-size:14px;line-height:1.5">{escape(INTRODUCAO).replace(chr(10), "<br>")}</p>',
        "<h3>Resumo</h3>",
        _tabela(cabecalho_resumo, resumo, direita=(1, 2, 3)),
    ]
    html += [f'<p><img src="cid:{cid}" alt="{alt}" width="720" style="width:100%;max-width:720px"></p>'
             for cid, alt, _ in graficos]

    citadas: list[str] = []
    for tipo, titulo, cor, fundo in SECOES:
        grupo = df[df["classificacao"] == tipo]
        titulo_secao = f"{titulo}: {len(grupo)} ({_reais(grupo['valor_brl'].sum())})"
        texto += ["", titulo_secao.upper()]
        html.append(f'<h3 style="background:{fundo};border-left:6px solid {cor};padding:9px 12px">'
                    f"{escape(titulo_secao)}</h3>")
        linhas = []
        for posicao, linha in grupo.iterrows():
            detalhe = detalhes[posicao]
            citadas += [i for i in detalhe["regras"] if i not in citadas]
            fundamento = "; ".join(_rotulo_regra(i, regras) for i in detalhe["regras"]) or detalhe["motivo"]
            original = f"{linha['moeda_limpa']} {linha['valor_numerico']:.2f}".replace(".", ",")
            linhas.append([str(linha["Colaborador"]), str(linha["Descricao"]), original,
                           _reais(linha["valor_brl"]), fundamento])
        if linhas:
            html.append(_tabela(["Colaborador", "Despesa", "Valor original", "Valor (BRL)",
                                 "Regra aplicada"], linhas, direita=(2, 3)))
            texto += [f"- {l[0]} | {l[1]} | {l[3]} | {l[4]}" for l in linhas]
        else:
            html.append('<p style="font-size:13px">Nenhuma solicitação.</p>')
            texto.append("Nenhuma solicitação.")

    citadas.sort(key=list(regras).index)
    html.append("<h3>Regras citadas</h3>")
    html.append(_tabela(["Regra", "Texto da política"], [[i, regras[i]] for i in citadas]))
    texto += ["", "REGRAS CITADAS"] + [f"- {i}: {regras[i]}" for i in citadas]

    rodape = RODAPE.format(arquivo=f"outputs/{Path(nome_relatorio).name}")
    texto += ["", rodape]
    html.append(f'<p style="font-size:11px;color:#52514e;margin-top:24px">{escape(rodape)}</p></div>')

    email = EmailMessage()
    email["Subject"] = ASSUNTO.format(data=data_texto)
    email["From"] = remetente
    email["To"] = ", ".join(destinatarios)
    email.set_content("\n".join(texto))
    email.add_alternative("".join(html), subtype="html")
    # Imagens embutidas (CID): aparecem no corpo do e-mail, sem links externos
    corpo_html = email.get_payload()[1]
    for cid, _, png in graficos:
        corpo_html.add_related(png, "image", "png", cid=f"<{cid}>")
    return email


def salvar_previa(email: EmailMessage, caminho: Path) -> None:
    """Grava o mesmo conteúdo do e-mail em HTML, para conferir no navegador."""
    html = email.get_body(("html",)).get_content()
    for parte in email.walk():
        if parte.get_content_type() == "image/png":
            dados = base64.b64encode(parte.get_content()).decode()
            html = html.replace(f"cid:{parte['Content-ID'].strip('<>')}", f"data:image/png;base64,{dados}")
    caminho.write_text(f'<meta charset="utf-8">{html}', encoding="utf-8")
    logger.info(f"Prévia do e-mail salva em: {caminho}")


def enviar_email(email: EmailMessage, usuario: str, senha_app: str,
                 servidor: str = "smtp.gmail.com", porta: int = 465) -> None:
    with smtplib.SMTP_SSL(servidor, porta, timeout=30) as smtp:
        smtp.login(usuario, senha_app.replace(" ", ""))
        smtp.send_message(email)
    logger.success(f"E-mail enviado para: {email['To']}")
