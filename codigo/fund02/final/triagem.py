"""triagem.py — Python para IA e Automação.

Fundamento 2 — Decidir e repetir: if, for e while.
"""

# Linhas de log fictícias para triar
linhas = ["INFO ok", "ERRO disco", "INFO ok",
          "ERRO rede"]

# Começa o contador de erros em zero
erros = 0

# Percorre linha por linha
for linha in linhas:

    # Só conta quem começa com ERRO
    if linha.startswith("ERRO"):

        # Soma um erro encontrado
        erros = erros + 1

        # Mostra a linha separada
        print(f"Separada: {linha}")

# Mostra quantas linhas foram separadas
print(f"Linhas separadas: {erros}")
