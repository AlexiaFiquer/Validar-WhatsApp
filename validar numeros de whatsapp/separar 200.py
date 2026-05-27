import pandas as pd
import math
import os

# Nome do arquivo original
arquivo = "data/CPFL_CAMPINAS_2000_COMPLETO.xlsx"

# Quantidade de linhas por arquivo
linhas_por_arquivo = 200

# Pasta de saída
pasta_output = "output"

# Cria a pasta caso não exista
os.makedirs(pasta_output, exist_ok=True)

# Lê a planilha
df = pd.read_excel(arquivo)

# Total de partes
total_partes = math.ceil(len(df) / linhas_por_arquivo)

# Nome base do arquivo
nome_base = os.path.splitext(os.path.basename(arquivo))[0]

# Divide e salva
for i in range(total_partes):
    inicio = i * linhas_por_arquivo
    fim = inicio + linhas_por_arquivo

    parte_df = df.iloc[inicio:fim]

    novo_nome = f"{i + 1}-{nome_base}.xlsx"
    caminho_saida = os.path.join(pasta_output, novo_nome)

    parte_df.to_excel(caminho_saida, index=False)

    print(f"Arquivo criado: {caminho_saida}")

print("Processo concluído!")