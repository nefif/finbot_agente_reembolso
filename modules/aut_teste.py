from playwright.sync_api import sync_playwright
from dotenv import load_dotenv
from config import BASE_DIR, DIR_OUTPUTS, DIR_INPUTS
import os

load_dotenv(dotenv_path=BASE_DIR / ".env")
login = os.getenv("LOGIN")
senha = os.getenv("SENHA")

caminho_print = DIR_OUTPUTS / "evidencia_sucesso_dashboard.png"

with sync_playwright() as p:
    # headless=False para assistir o robô trabalhar; True para rodar oculto
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://nefif.github.io/sistema-financeiro-teste/", wait_until="networkidle")
    print(f"Título da página carregada: {page.title()}")
    
    #BOA PRÁTICA: Usando os IDs únicos definidos no HTML do FinBot Portal
    page.locator("#usuario").fill(login)
    page.locator("#senha").fill(senha)
    page.locator("#btn-login").click()
     
    
    # 1. Interceptando e baixando o arquivo CSV consolidado para a pasta inputs
    with page.expect_download() as download_info:
        page.locator("#btn-csv").click()
            
    download_csv = download_info.value
    caminho_csv = DIR_INPUTS / download_csv.suggested_filename
    download_csv.save_as(caminho_csv)
    print(f"📥 Relatório CSV salvo em: {caminho_csv}")

    # 2. Interceptando e baixando o Relatório Geral em PDF para a pasta inputs
    with page.expect_download() as download_info_pdf:
        page.locator("#btn-pdf").click()
            
    download_pdf = download_info_pdf.value
    caminho_pdf_geral = DIR_INPUTS / download_pdf.suggested_filename
    download_pdf.save_as(caminho_pdf_geral)
    print(f"📄 Relatório Geral em PDF salvo em: {caminho_pdf_geral}")

    # 3. Interceptando e baixando o Comprovante Individual em PDF da Ana Paula Silva
    # Localizamos a linha ou botão específico da Ana Paula Silva na tabela
    # No nosso portal, a primeira linha de comprovante corresponde à Ana Paula Silva
    with page.expect_download() as download_info_individual:
        linha = page.locator("tr").filter(has_text="Ana Paula Silva")
        linha.get_by_role("button", name="Baixar Comprovante").click()
            
    download_individual = download_info_individual.value
    caminho_pdf_individual = DIR_INPUTS / download_individual.suggested_filename
    download_individual.save_as(caminho_pdf_individual)
    print(f"📄 Comprovante Individual (Ana Paula Silva) salvo em: {caminho_pdf_individual}")
    
    
    # Selecionando uma categoria específica de despesa no filtro do painel
    page.locator("#categoria-despesa").select_option(value="VIAGEM")
    
    # Aceitando automaticamente qualquer alerta nativo disparado no portal
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator("#btn-alerta-nativo").click()

    # Abrindo e fechando o modal HTML customizado de auditoria
    page.locator("#btn-abrir-modal").click()
    if page.locator("#modal-customizado").is_visible():
        page.locator("#btn-fechar-modal").click()
    
    # Aguardando até 5 segundos o painel assíncrono de sucesso aparecer no FinBot Portal
    try:
        painel = page.wait_for_selector("#alerta-sucesso-reembolso", state="visible", timeout=5000)
        print("Sucesso confirmado na tela pelo elemento visual do FinBot!")
    except Exception as e:
        print("Erro: O painel de confirmação não apareceu no tempo limite.")

    page.screenshot(path=caminho_print, full_page=True)
    print(f"Evidência visual salva com sucesso em: {caminho_print}")
    
    browser.close()
    