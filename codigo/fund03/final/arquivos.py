"""arquivos.py — Python para IA e Automação.

Fundamento 3 — Funções, arquivos, módulos e erros.
"""

# Traz a ferramenta de caminhos de arquivo
from pathlib import Path

# Caminho do arquivo de notas
caminho = Path("notas.txt")

# Abre para escrever, com acentos certos
with caminho.open("w", encoding="utf-8") as arq:

    # Escreve a primeira linha
    arq.write("Primeira nota\n")

    # Escreve a segunda linha
    arq.write("Reunião às 10h\n")

# Abre para ler o que foi escrito
with caminho.open("r", encoding="utf-8") as arq:

    # Lê o conteúdo inteiro de uma vez
    conteudo = arq.read()

# Mostra o conteúdo lido, sem linha extra
print(conteudo, end="")
