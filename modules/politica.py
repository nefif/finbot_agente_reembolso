# modules/politica.py
"""
Leitura do documento de política de reembolso (.md, .txt, .docx ou .pdf).

O documento é dividido em regras identificadas. O modelo de IA responde apenas com
o identificador da regra; o texto gravado no relatório é copiado daqui pelo código.
Assim a IA não consegue "inventar" ou parafrasear um trecho da política.
"""
import re
from pathlib import Path

# "2.1 texto", "2.1.3) texto", "Art. 5º texto", "Regra 3 - texto"
INICIO_REGRA = re.compile(
    r"^(?:[-*]\s+)?(?:\*\*)?"
    r"(\d+(?:\.\d+)+|(?:Art\.|Artigo|Regra|Cláusula)\s*\d+(?:\.\d+)*[ºo°]?)"
    r"(?:\*\*)?[\s.):–—-]+(.+)$",
    re.IGNORECASE,
)
# "## Viagens" ou "2. Viagens": encerra a regra anterior
TITULO = re.compile(r"^(#{1,6}\s+.+|\d+\.?\s+\S.{0,60}(?<![.;:]))$")


def ler_documento(caminho: Path) -> str:
    if not caminho.exists():
        raise FileNotFoundError(f"Documento de política não encontrado: {caminho}")

    extensao = caminho.suffix.lower()
    if extensao in (".md", ".txt"):
        return caminho.read_text(encoding="utf-8-sig")
    if extensao == ".docx":
        from docx import Document
        from docx.table import Table

        linhas = []
        for bloco in Document(caminho).iter_inner_content():
            if isinstance(bloco, Table):
                linhas += [" | ".join(c.text.strip() for c in linha.cells) for linha in bloco.rows]
            elif bloco.style.name.startswith(("Heading", "Title", "Título")):
                linhas.append(f"# {bloco.text}")
            elif bloco.text.strip():
                linhas.append(bloco.text)
        return "\n".join(linhas)
    if extensao == ".pdf":
        from pypdf import PdfReader

        return "\n".join(pagina.extract_text() or "" for pagina in PdfReader(caminho).pages)
    raise ValueError(f"Formato de política não suportado: {extensao}")


def dividir_em_regras(texto: str, secoes: dict[str, str] | None = None) -> dict[str, str]:
    """
    Retorna {identificador: texto da regra}.
    Se `secoes` for informado, é preenchido com {identificador: título da seção}.
    """
    secoes = {} if secoes is None else secoes
    titulo = ""
    # remove marcação markdown: marcador de lista, negrito, itálico e crases
    texto = re.sub(r"(?m)^[ \t]*[-*][ \t]+", "", texto)
    texto = texto.replace("*", "").replace("`", "")

    regras: dict[str, str] = {}
    atual, numeradas, gerais = None, 0, 0
    for linha in (l.strip() for l in texto.splitlines()):
        if not linha or linha.startswith(">") or re.fullmatch(r"[-_=]{3,}", linha):
            continue
        achado = INICIO_REGRA.match(linha)
        if achado:
            atual = achado.group(1)
            if atual in regras:  # numeração repetida no documento
                atual = f"{atual} ({sum(k.startswith(atual) for k in regras) + 1})"
            regras[atual] = achado.group(2).strip()
            secoes[atual] = titulo
            numeradas += 1
        elif TITULO.match(linha):
            atual, titulo = None, linha.lstrip("# ")
        elif atual:  # continuação: quebra de linha, subitens, parágrafo seguinte
            regras[atual] += " " + linha
        else:  # texto fora da numeração também chega à IA
            gerais += 1
            atual = f"G{gerais}"
            regras[atual] = linha
            secoes[atual] = titulo

    if numeradas:
        return regras

    # Documento sem numeração: cada parágrafo (ou linha) vira uma regra P1, P2...
    separador = r"\n\s*\n" if re.search(r"\n\s*\n", texto.strip()) else r"\n"
    regras, titulo = {}, ""
    secoes.clear()
    for bloco in (" ".join(b.split()) for b in re.split(separador, texto)):
        if bloco.startswith("#"):
            titulo = bloco.lstrip("# ")
        elif bloco and not bloco.startswith(">"):
            chave = f"P{len(regras) + 1}"
            regras[chave], secoes[chave] = bloco, titulo
    if not regras:
        raise ValueError("O documento de política está vazio (PDF digitalizado precisa de OCR).")
    return regras
