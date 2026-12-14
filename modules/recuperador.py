# modules/recuperador.py
"""
RAG da política de reembolso: para cada solicitação, seleciona só as regras relevantes.

Busca híbrida:
- semântica (embeddings locais, multilíngue): "hotel" encontra "hospedagem";
- por palavras (BM25): garante termos exatos como "pedágio" ou "coffee break".
Além disso, as seções gerais (ex.: "Regras gerais") vão sempre junto.

Teste a busca sem chamar a DeepSeek:
    python -m modules.recuperador "Hospedagem em hotel (2 diárias)"
"""
import re
import unicodedata

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import InMemoryVectorStore
from rank_bm25 import BM25Okapi

# O modelo de embeddings corta textos longos; regras grandes são indexadas em pedaços
TAMANHO_PEDACO = 400
SOBREPOSICAO = 80
PALAVRAS_VAZIAS = set("a ao aos as com da das de do dos e em na nas no nos o os ou para "
                      "por que se um uma ate valor".split())


class EmbeddingsLocais(Embeddings):
    """Adaptador do FastEmbed para a interface do LangChain (sem custo e sem chave)."""

    def __init__(self, modelo: str):
        from fastembed import TextEmbedding

        # Na 1ª execução o modelo é baixado (cerca de 220 MB no padrão)
        self.modelo = TextEmbedding(modelo)

    def embed_documents(self, textos: list[str]) -> list[list[float]]:
        return [v.tolist() for v in self.modelo.passage_embed(textos)]

    def embed_query(self, texto: str) -> list[float]:
        return next(iter(self.modelo.query_embed(texto))).tolist()


def _palavras(texto: str) -> list[str]:
    sem_acento = unicodedata.normalize("NFKD", texto.lower()).encode("ascii", "ignore").decode()
    return [_singular(p) for p in re.findall(r"[a-z0-9]+", sem_acento) if p not in PALAVRAS_VAZIAS]


def _singular(palavra: str) -> str:
    """Iguala plurais simples: 'inscrições' e 'inscrição', 'conferências' e 'conferência'."""
    if palavra.endswith("oes"):
        return palavra[:-3] + "ao"
    return palavra[:-1] if len(palavra) > 3 and palavra.endswith("s") else palavra


def _pedacos(texto: str) -> list[str]:
    passo = TAMANHO_PEDACO - SOBREPOSICAO
    return [texto[i:i + TAMANHO_PEDACO] for i in range(0, max(len(texto) - SOBREPOSICAO, 1), passo)]


class Recuperador:
    def __init__(self, regras: dict[str, str], secoes: dict[str, str], embeddings: Embeddings,
                 quantidade: int = 8, secoes_fixas: tuple[str, ...] = ("gerais",)):
        self.quantidade = quantidade
        fixas = [" ".join(_palavras(s)) for s in secoes_fixas if _palavras(s)]
        self.fixas = [i for i in regras
                      if any(f in " ".join(_palavras(secoes.get(i, ""))) for f in fixas)]

        # O título da seção entra no índice: dá contexto a regras como "até R$ 100"
        documentos = [
            Document(page_content=f"{secoes.get(i, '')}. {pedaco}", metadata={"regra": i})
            for i, texto in regras.items() for pedaco in _pedacos(texto)
        ]
        self.vetores = InMemoryVectorStore(embeddings)
        self.vetores.add_documents(documentos)

        self.ids = list(regras)
        self.termos = [_palavras(f"{secoes.get(i, '')} {regras[i]}") for i in self.ids]
        self.bm25 = BM25Okapi(self.termos)

    def _busca_semantica(self, consulta: str) -> list[str]:
        achados = self.vetores.similarity_search(consulta, k=self.quantidade * 3)
        return list(dict.fromkeys(d.metadata["regra"] for d in achados))

    def _busca_palavras(self, consulta: str) -> list[str]:
        termos = _palavras(consulta)
        notas = self.bm25.get_scores(termos)
        candidatos = [p for p, t in enumerate(self.termos) if set(termos) & set(t)]
        return [self.ids[p] for p in sorted(candidatos, key=lambda p: -notas[p])]

    def buscar(self, consulta: str) -> list[str]:
        """Identificadores das regras mais relevantes + as fixas, na ordem do documento."""
        pontos: dict[str, float] = {}
        for ranking in (self._busca_semantica(consulta), self._busca_palavras(consulta)):
            for posicao, regra in enumerate(ranking):  # fusão RRF dos dois rankings
                pontos[regra] = pontos.get(regra, 0) + 1 / (60 + posicao)
        melhores = sorted(pontos, key=pontos.get, reverse=True)[:self.quantidade]
        escolhidas = set(melhores) | set(self.fixas)
        return [i for i in self.ids if i in escolhidas]


if __name__ == "__main__":
    import sys

    import config
    from modules.politica import dividir_em_regras, ler_documento

    secoes: dict[str, str] = {}
    regras = dividir_em_regras(ler_documento(config.CAMINHO_POLITICA), secoes)
    recuperador = Recuperador(regras, secoes, EmbeddingsLocais(config.EMBEDDINGS_MODEL),
                              config.RAG_TRECHOS, config.RAG_SECOES_FIXAS)
    for regra in recuperador.buscar(" ".join(sys.argv[1:]) or "hotel"):
        print(f"[{regra}] ({secoes.get(regra, '')}) {regras[regra]}")
