# FinBot: agente de análise de reembolsos

Portal web → consolidação em BRL → agente (LangChain + RAG + DeepSeek) → relatório local → e-mail.

## Como executar

1. Instale as dependências (Python 3.10+):

        pip install -r requirements.txt
        playwright install chromium

2. Copie `.env.example` para `.env` e preencha.
   A senha de app do Gmail é criada em https://myaccount.google.com/apppasswords
   (exige verificação em duas etapas).
3. Troque `politica/politica_reembolso.md` (POL-FIN-2026-v3) quando a política mudar,
   ou aponte `POLITICA_ARQUIVO` para ela.
4. Execute:

        python main.py                          # fluxo completo
        python main.py --sem-email              # testa a análise sem enviar e-mail
        python main.py --sem-web --sem-email    # usa o CSV que já está em inputs/

## Saídas (em `outputs/`)

- `despesas_consolidadas_finbot.csv`: valores convertidos para BRL.
- `email_previa.html`: o mesmo conteúdo do e-mail, para conferir no navegador.
- `relatorio_reembolsos_analisado.csv`: o consolidado mais `classificacao` e `regra_aplicada`.

## Como a decisão é protegida

- A IA devolve só o número da regra; o texto é copiado do documento pelo código.
- Aprovação ou reprovação sem regra válida vira **Análise Humana**.
- Também vão para Análise Humana: moeda sem cotação, câmbio em contingência
  (moeda estrangeira), valor não positivo e falha da API.
- Nome e CPF não são enviados à DeepSeek. A descrição da despesa e o valor são.

## RAG (documentação extensa)

1. A política é dividida em regras numeradas.
2. Cada regra é indexada com o título da seção, em memória, a cada execução.
3. Para cada solicitação, a busca híbrida (embeddings + BM25) escolhe `RAG_TRECHOS` regras.
4. As seções de `RAG_SECOES_FIXAS` vão sempre junto. Coloque ali definições, exceções e
   regras de conflito do seu documento.
5. Só esses trechos vão para a DeepSeek, e só eles podem ser citados.

A primeira execução baixa o modelo de embeddings (cerca de 220 MB) do Hugging Face.

Antes de confiar no resultado, confira se a busca encontra as regras certas:

    python -m modules.recuperador "Hospedagem em hotel (2 diárias)"

Se faltar regra, aumente `RAG_TRECHOS`. Uma regra conflitante que a busca não traga
não será considerada. As regras recuperadas de cada linha ficam em `logs/finbot.log`.

## Regras garantidas pelo código

- Status `reprovado` no portal: **Reprovado** (Art. 1.3), sem consultar a IA.
- Valor acima da alçada (R$ 1.000,00, lida do Art. 1.2): **Análise Humana**.

## E-mail padrão

Um único e-mail, com assunto, textos e ordem fixos: resumo, gráficos, aprovados,
reprovados, análise humana e regras citadas. Só os dados e a data mudam.
