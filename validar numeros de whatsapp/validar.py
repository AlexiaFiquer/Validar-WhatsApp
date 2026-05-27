import pandas as pd
import re
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.common.exceptions import NoSuchElementException
from webdriver_manager.microsoft import EdgeChromiumDriverManager


# =========================
# CONFIG
# =========================

ARQUIVOS = [
    "output/8-CPFL_CAMPINAS_2000_COMPLETO.xlsx",
    "output/9-CPFL_CAMPINAS_2000_COMPLETO.xlsx",
]

COLUNAS_TELEFONE = ["MOVEL1", "MOVEL2", "MOVEL3"]


# =========================
# FUNÇÕES
# =========================

def limpar(numero):

    if pd.isna(numero):
        return ""

    numero = str(numero)

    numero = re.sub(r"\D", "", numero)

    # remove .0 do excel
    if numero.endswith("0") and len(numero) == 12:
        numero = numero[:-1]

    # remove 0 extra no final
    if len(numero) > 11:
        numero = numero[:11]

    # adiciona DDI
    if numero and not numero.startswith("55"):
        numero = "55" + numero

    return numero


def verificar_whatsapp(driver, numero):

    if not numero:
        return "SEM_NUMERO"

    url = f"https://web.whatsapp.com/send?phone={numero}"

    driver.get(url)

    # tempo seguro para carregar
    time.sleep(4)

    try:
        texto = driver.find_element(By.TAG_NAME, "body").text.lower()
    except:
        return "INVALIDO"

    erros = [
        "isn't on whatsapp",
        "not on whatsapp",
        "não está no whatsapp",
        "número não está no whatsapp",
        "invalid",
        "phone number shared via url is invalid"
    ]

    for erro in erros:
        if erro in texto:
            return "INVALIDO"

    try:
        driver.find_element(By.XPATH, '//div[@contenteditable="true"]')
        return "VALIDO"
    except NoSuchElementException:
        return "INVALIDO"


# =========================
# SELENIUM EDGE
# =========================

driver = webdriver.Edge(
    service=Service(EdgeChromiumDriverManager().install())
)

driver.get("https://web.whatsapp.com")

input("Escaneie o QR Code e pressione ENTER")


# =========================
# PROCESSAMENTO
# =========================

for arquivo in ARQUIVOS:

    print(f"\nProcessando: {arquivo}")

    df = pd.read_excel(arquivo)

    total = len(df)

    for coluna in COLUNAS_TELEFONE:

        print(f"\nValidando coluna: {coluna}")

        resultados = []

        for i, telefone in enumerate(df[coluna], start=1):

            numero = limpar(telefone)

            status = verificar_whatsapp(driver, numero)

            print(f"[{i}/{total}] {coluna} -> {numero} -> {status}")

            resultados.append(status)

            # pausa segura entre consultas
            time.sleep(1.5)

        df[f"{coluna}_WHATSAPP"] = resultados

    novo = arquivo.replace(".xlsx", "_VALIDADO.xlsx")

    df.to_excel(novo, index=False)

    print(f"\nSalvo: {novo}")

driver.quit()

print("\nFINALIZADO")