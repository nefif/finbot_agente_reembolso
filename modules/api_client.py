# modules/api_client.py
from loguru import logger
import requests
from config import TIMEOUT_API, URL_COTACOES

# Valores de contingência usados quando a API falha (ajuste conforme necessário)
COTACOES_CONTINGENCIA = {"BRL": 1.0, "USD": 5.00, "EUR": 5.50}

def buscar_cotacoes(url: str = URL_COTACOES) -> dict[str, float]:
    try:
        logger.info("Consultando API de câmbio para normalização em BRL...")
        resposta = requests.get(url, timeout=TIMEOUT_API)
        resposta.raise_for_status()
        dados = resposta.json()

        cotacoes = {
            "BRL": 1.0,
            "USD": float(dados["USDBRL"]["bid"]),
            "EUR": float(dados["EURBRL"]["bid"]),
        }
        logger.success(
            f"Cotações obtidas com sucesso: USD={cotacoes['USD']:.4f} | EUR={cotacoes['EUR']:.4f}"
        )
        return cotacoes

    except requests.Timeout:
        logger.warning("Timeout na consulta à API de câmbio. Aplicando contingência.")
    except requests.RequestException as exc:
        logger.error(f"Falha de rede/HTTP na API de câmbio: {exc}. Aplicando contingência.")
    except (KeyError, ValueError, TypeError) as exc:
        logger.error(f"Resposta JSON inválida da API: {exc}. Aplicando contingência.")

    # Sem este return a função devolvia None e o processor quebrava em .map(None)
    return COTACOES_CONTINGENCIA.copy()