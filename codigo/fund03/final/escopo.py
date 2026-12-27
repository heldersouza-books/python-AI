"""escopo.py — Python para IA e Automação.

Fundamento 3 — Funções, arquivos, módulos e erros.
"""

# Variável fora da função: vale no arquivo
contador = 10

# Define uma função com variável própria
def mostrar():

    # Variável local: só existe aqui dentro
    contador = 5

    # Mostra o valor de dentro da função
    print("dentro:", contador)

# Chama a função para ver o valor local
mostrar()

# Fora da função, o valor não mudou
print("fora:", contador)
