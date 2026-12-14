from playwright.sync_api import sync_playwright
from dotenv import load_dotenv
from config import BASE_DIR, DIR_OUTPUTS, DIR_INPUTS
import os
from loguru import logger

load_dotenv(dotenv_path=BASE_DIR / ".env")
login = os.getenv("LOGIN")
senha = os.getenv("SENHA")

caminho_print = DIR_OUTPUTS / "evidencia_sucesso_dashboard.png"


def executar_robo_web():
    print("Iniciando módulo de automação web do Finbot...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        
        page.goto(
            "https://nefif.github.io/sistema-financeiro-teste/",
            wait_until="networkidle",
        )

        page.locator("#usuario").fill(login)
        page.locator("#senha").fill(senha)
        page.locator("#btn-login").click()
        print("Login executado com sucesso no FinBot Portal!")

        # 1. Interceptando e baixando o arquivo CSV consolidado para a pasta inputs
        with page.expect_download() as download_info:
            page.locator("#btn-csv").click()

        download_csv = download_info.value
        caminho_csv = DIR_INPUTS / download_csv.suggested_filename
        download_csv.save_as(caminho_csv)
        print(f"Relatório CSV salvo em: {caminho_csv}")

        # 2. Interceptando e baixando o Relatório Geral em PDF para a pasta inputs
        with page.expect_download() as download_info_pdf:
            page.locator("#btn-pdf").click()

        download_pdf = download_info_pdf.value
        caminho_pdf_geral = DIR_INPUTS / download_pdf.suggested_filename
        download_pdf.save_as(caminho_pdf_geral)
        print(f"Relatório Geral em PDF salvo em: {caminho_pdf_geral}")

        # 3. Interceptando e baixando o Comprovante Individual em PDF da Ana Paula Silva
        # Localizamos a linha ou botão específico da Ana Paula Silva na tabela
        # No nosso portal, a primeira linha de comprovante corresponde à Ana Paula Silva
        with page.expect_download() as download_info_individual:
            linha = page.locator("tr").filter(has_text="Ana Paula Silva")
            linha.get_by_role("button", name="Baixar Comprovante").click()

        download_individual = download_info_individual.value
        caminho_pdf_individual = DIR_INPUTS / download_individual.suggested_filename
        download_individual.save_as(caminho_pdf_individual)
        print(
            f"Comprovante Individual (Ana Paula Silva) salvo em: {caminho_pdf_individual}"
        )

        caminho_print = DIR_OUTPUTS / "evidencia_laboratorio_aula2.png"
        page.screenshot(path=caminho_print, full_page=True)
        print(f"📸 Print de evidência salvo em: {caminho_print}")
