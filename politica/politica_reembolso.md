# POLÍTICA CORPORATIVA DE REEMBOLSO E AUDITORIA DE DESPESAS
**Documento Interno:** POL-FIN-2026-v3  
**Empresa:** Horizon Tech & Soluções Corporativas S.A.  
**Vigência:** Exercício 2026  
**Aplicação:** Todos os colaboradores e gestores submetidos ao sistema FinBot Portal.

---

## 1. DISPOSIÇÕES GERAIS E CONVERSÃO CAMBIAL

* **Art. 1.1 (Moeda Base):** Toda auditoria financeira da empresa é consolidada em Reais (**BRL**). Despesas submetidas em **USD** ou **EUR** devem ser convertidas utilizando a cotação oficial do dia obtida pelo sistema FinBot antes da aplicação dos tetos desta política.
* **Art. 1.2 (Alçada de Valor Elevado):** Qualquer despesa cujo valor final convertido ultrapasse **R$ 1.000,00** exige obrigatoriamente parecer de **REVISAO_HUMANA** pela diretoria financeira, independentemente da categoria, salvo exceções expressas previstas neste documento.
* **Art. 1.3 (Bloqueio Prévio de Origem):** Lançamentos que já constem no portal com status `reprovado` por inconsistência documental prévia não devem ser aprovados automaticamente pelo agente auditor, devendo receber decisão **REPROVAR** com o apontamento do motivo.

---

## 2. ALIMENTAÇÃO, REFEIÇÕES E EVENTOS INTERNOS

* **Art. 2.1 (Refeições com Clientes ou em Viagem):** Almoços e jantares corporativos possuem teto de reembolso de até **R$ 200,00** por refeição (ou valor equivalente convertido em BRL para viagens internacionais). Valores dentro desse limite e com finalidade clara têm aprovação direta (**APROVAR**).
* **Art. 2.2 (Eventos e Treinamentos Internos):** Despesas com *coffee break* e lanches para treinamentos internos têm teto máximo de **R$ 250,00** por evento. Valores superiores a este limite devem ser reprovados (**REPROVAR**) por excederem a verba departamental.

---

## 3. VIAGENS, HOSPEDAGEM E MOBILIDADE

* **Art. 3.1 (Passagens Aéreas):** Passagens aéreas nacionais devem ser adquiridas preferencialmente com antecedência mínima de 15 dias e limite de **R$ 1.200,00** por trecho. Valores acima desse teto sem código de autorização emergencial são passíveis de **REPROVAR**.
* **Art. 3.2 (Hospedagem):** O teto para diárias em hotéis no território nacional é de **R$ 350,00 por diária**. Pacotes de múltiplas diárias dentro da média diária permitida devem ser aprovados (**APROVAR**).
* **Art. 3.3 (Mobilidade Urbana, Pedágio e Frota):** Corridas por aplicativo para reuniões, estacionamento em aeroportos, pedágios e abastecimento de veículos da frota possuem aprovação direta (**APROVAR**) até o limite de **R$ 250,00** por lançamento, desde que não haja bloqueio documental prévio.

---

## 4. TECNOLOGIA, SOFTWARES E INFRAESTRUTURA

* **Art. 4.1 (Assinaturas de Software e Serviços em Nuvem):** Licenças e assinaturas mensais de ferramentas corporativas em moeda estrangeira acima de **R$ 1.200,00** convertidos exigem validação de centro de custo e contrato de TI, devendo ser encaminhadas para **REVISAO_HUMANA**.
* **Art. 4.2 (Periféricos e Material de Escritório):** Aquisição de material de escritório e periféricos básicos (mouse, teclado, cabos) tem teto de **R$ 300,00** por solicitação. Dentro do teto, o agente deve emitir **APROVAR**.
* **Art. 4.3 (Manutenção de Equipamentos):** Reparos de notebooks corporativos em moeda estrangeira ou sem abertura prévia de chamado técnico no HelpDesk devem ser classificados como **REPROVAR** ou **REVISAO_HUMANA** caso haja dúvida documental.

---

## 5. CAPACITAÇÃO, LOCAÇÃO DE ESPAÇOS E SERVIÇOS ADMINISTRATIVOS

* **Art. 5.1 (Conferências e Locação de Salas):** Inscrições em conferências internacionais e aluguel de salas para workshops cujo valor convertido ultrapasse **R$ 2.000,00** exigem validação orçamentária da diretoria (**REVISAO_HUMANA**).
* **Art. 5.2 (Livros Técnicos e Certificações):** Compra de livros técnicos e emissão de certificados digitais profissionais são incentivadas pela empresa e possuem aprovação direta (**APROVAR**) até o teto de **R$ 1.200,00** convertidos.
* **Art. 5.3 (Serviços Administrativos, Tradução e Correios):** Envios via Sedex e recargas de celular corporativo até **R$ 100,00** têm aprovação direta (**APROVAR**). Serviços de tradução juramentada em moeda estrangeira acima de **R$ 1.500,00** convertidos exigem conferência contratual (**REVISAO_HUMANA**).

---

## 6. MATRIZ DE DECISÃO DO AGENTE AUDITOR (FINBOT)

Ao analisar cada lançamento, o agente deve retornar exclusivamente um JSON estruturado contendo:
1. **`APROVAR`**: Despesa em conformidade com a categoria, finalidade corporativa clara e dentro do teto da política.
2. **`REPROVAR`**: Despesa que viola diretamente um teto específico (ex.: *coffee break* acima de R$ 250,00) ou já possui inconsistência crítica de origem.
3. **`REVISAO_HUMANA`**: Despesa acima da alçada geral (**R$ 1.000,00**), transações em moeda estrangeira de alto valor ou casos que exigem conferência de centro de custo/contrato.