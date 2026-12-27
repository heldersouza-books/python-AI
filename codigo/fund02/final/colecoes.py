"""colecoes.py — Python para IA e Automação.

Fundamento 2 — Decidir e repetir: if, for e while.
"""

# Cria uma lista de tarefas
tarefas = ["estudar", "treinar"]

# Acrescenta uma tarefa no fim
tarefas.append("revisar")

# Mostra a primeira tarefa, índice zero
print(tarefas[0])

# Mostra quantas tarefas existem
print(f"Total de tarefas: {len(tarefas)}")

# Percorre a lista tarefa por tarefa
for tarefa in tarefas:
    # Mostra a tarefa da vez
    print(f"- {tarefa}")

# Cria um dicionário de pessoa
pessoa = {"nome": "Ana", "idade": 30}

# Mostra o valor da chave nome
print(pessoa["nome"])

# Busca a cidade, que não existe
cidade = pessoa.get("cidade", "não informada")

# Mostra o valor padrão devolvido
print(f"Cidade: {cidade}")

# Cria um conjunto com repetição
numeros = {1, 2, 2, 3, 3, 3}

# Mostra quantos valores únicos restaram
print(f"Valores únicos: {len(numeros)}")

# Testa se o dois está no conjunto
print(2 in numeros)

# Máquinas do inventário de antes
antes = {"srv-a", "srv-b", "srv-c"}

# Máquinas do inventário de depois
depois = {"srv-b", "srv-c", "srv-d"}

# Diferença: estava antes e sumiu depois
print(antes - depois)

# Interseção: está nos dois inventários
print(antes & depois)
