"""funcoes.py — Python para IA e Automação.

Fundamento 3 — Funções, arquivos, módulos e erros.
"""

# Define uma função que monta uma saudação
def saudacao(nome):

    # Devolve o texto para quem chamou
    return f"Olá, {nome}!"

# Define uma função que soma dois números
def somar(a, b):

    # Devolve o resultado da soma
    return a + b

# Só roda quando o arquivo é executado
if __name__ == "__main__":

    # Chama a função e guarda o retorno
    mensagem = saudacao("Ana")

    # Mostra o texto guardado na tela
    print(mensagem)

    # Chama somar e mostra o retorno
    print(somar(2, 3))
