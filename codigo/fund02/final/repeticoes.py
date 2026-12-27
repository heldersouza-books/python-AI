"""repeticoes.py — Python para IA e Automação.

Fundamento 2 — Decidir e repetir: if, for e while.
"""

# Guarda uma lista de nomes
nomes = ["Ana", "Bia", "Caio"]

# Percorre a lista nome por nome
for nome in nomes:
    # Mostra o nome da vez
    print(nome)

# Conta de um até três com range
for numero in range(1, 4):
    # Mostra o número da vez
    print(numero)

# Começa o contador em zero
contador = 0

# Repete enquanto o contador for menor
while contador < 3:
    # Mostra o contador atual
    print(f"Contador: {contador}")

    # Aumenta o contador de um em um
    contador = contador + 1

# Percorre os números de um a sete
for numero in range(1, 8):
    # Testa se o número é três
    if numero == 3:
        # Pula o três e vai ao próximo
        continue

    # Testa se o número é seis
    if numero == 6:
        # Para o laço de vez
        break

    # Mostra os números que sobraram
    print(numero)

# Começa o total em zero
total = 0

# Percorre os valores da lista
for valor in [10, 20, 30]:
    # Acumula cada valor no total
    total = total + valor

# Mostra a soma de todos os valores
print(f"Total: {total}")
