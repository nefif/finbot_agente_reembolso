from pathlib import Path
from dotenv import load_dotenv
from loguru import logger
import os

# 1. Ancoragem segura do diretório base do projeto
BASE_DIR = Path(__file__).resolve().parent

# 2. Definição dos caminhos das pastas de trabalho
DIR_INPUTS = BASE_DIR / "inputs"
DIR_OUTPUTS = BASE_DIR / "outputs"
DIR_LOGS = BASE_DIR / "logs"

URL_COTACOES = "https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL"
TIMEOUT_API = 10

def configurar_logging() -> None:
    DIR_OUTPUTS.mkdir(parents=True, exist_ok=True)
    logger.add(
        DIR_LOGS / "finbot.log",
        level="INFO",
        rotation="1 MB",
        retention="7 days",
        encoding="utf-8",
    )

# 3. Criação automática e independente de diretórios (evita erros de caminho ausente)
for diretorio in [DIR_INPUTS, DIR_OUTPUTS, DIR_LOGS]:
    diretorio.mkdir(parents=True, exist_ok=True)

# 4. Carregamento seguro das variáveis de ambiente do arquivo .env
load_dotenv(dotenv_path=BASE_DIR / ".env")

# 5. Agente de reembolso (LangChain + DeepSeek)
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-flash")
CAMINHO_POLITICA = BASE_DIR / os.getenv("POLITICA_ARQUIVO", "politica/politica_reembolso.md")

# RAG: embeddings locais (gratuitos) e quantidade de regras por solicitação
EMBEDDINGS_MODEL = os.getenv(
    "EMBEDDINGS_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)
RAG_TRECHOS = int(os.getenv("RAG_TRECHOS", "8"))
# Seções cujo título contenha um destes termos vão em todas as análises
RAG_SECOES_FIXAS = tuple(os.getenv("RAG_SECOES_FIXAS", "gerais,matriz").split(","))

# 6. E-mail (Gmail com senha de app)
EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE", "")
EMAIL_SENHA_APP = os.getenv("EMAIL_SENHA_APP", "")
EMAIL_DESTINATARIOS = [e.strip() for e in os.getenv("EMAIL_DESTINATARIOS", "").split(",") if e.strip()]
