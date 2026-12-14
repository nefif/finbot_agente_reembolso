import sys

def verificar_versao_python():
    versao_atual = sys.version_info
    if versao_atual.major < 3 or (versao_atual.major == 3 and versao_atual.minor < 10):
        print("❌ Erro: O Python 3.10 ou superior é necessário para este curso.")
    else:
        print(f"✅ Versão do Python compatível: {sys.version.split()[0]}")

verificar_versao_python()