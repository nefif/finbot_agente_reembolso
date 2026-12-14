# modules/processor.py
from pathlib import Path
from loguru import logger
import pandas as pd

def _normalizar_valor(valor) -> float:
    if pd.isna(valor):
        raise ValueError("Valor monetário ausente/nulo.")
    texto = str(valor).strip()
    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif "," in texto:
        texto = texto.replace(",", ".")
    return float(texto)

def consolidar_despesas(caminho_csv: Path, caminho_saida: Path, cotacoes: dict[str, float]) -> Path:
    if not caminho_csv.exists():
        raise FileNotFoundError(f"Arquivo de entrada não encontrado: {caminho_csv}")

    df = pd.read_csv(caminho_csv)
    df["valor_numerico"] = df["Valor"].apply(_normalizar_valor)
    df["moeda_limpa"] = df["Moeda"].astype(str).str.strip().str.upper()
    df["cotacao_utilizada"] = df["moeda_limpa"].map(cotacoes).fillna(1.0)
    df["valor_brl"] = (df["valor_numerico"] * df["cotacao_utilizada"]).round(2)

    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(caminho_saida, index=False, encoding="utf-8-sig")
    logger.success(f"Consolidado salvo em: {caminho_saida} ({len(df)} registros)")
    return caminho_saida