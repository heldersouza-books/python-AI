# Fonte: capitulos/cap-04.md:86, 109, 133, 178, 228, 270, 347, 352
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Lista com os nomes da primeira planilha
nomes = ["orbital-srv01", "orbital-srv02"]

# Acrescenta um nome no fim da lista
nomes.append("orbital-rt01")

# Mostra quantos nomes a lista tem
print("Total:", len(nomes))

# Mostra o primeiro nome da lista
print("Primeiro:", nomes[0])

# Dicionário que descreve um ativo
ativo = {"nome": "orbital-srv01", "tipo": "servidor"}

# Mostra o valor da chave nome
print("Nome:", ativo["nome"])

# Mostra o valor da chave tipo
print("Tipo:", ativo["tipo"])

# Mostra None porque a chave dono não existe
print("Dono:", ativo.get("dono"))

# Primeira lista de ativos da Marina
inventario_a = [

    # Servidor de chamados fictício
    {"nome": "orbital-srv01", "tipo": "servidor"},

    # Servidor de alertas fictício
    {"nome": "orbital-srv02", "tipo": "servidor"},

    # Roteador fictício do laboratório
    {"nome": "orbital-rt01", "tipo": "roteador"},

    # Computador fictício de um usuário
    {"nome": "orbital-pc01", "tipo": "computador"},

    # Fecha a lista de ativos
]

# Lista vazia para guardar o filtro
servidores = []

# Percorre cada ativo do inventário
for ativo in inventario_a:

    # Verifica se o tipo é servidor
    if ativo["tipo"] == "servidor":

        # Guarda o nome na lista do filtro
        servidores.append(ativo["nome"])

# Mostra os servidores encontrados
print("Servidores:", servidores)

# Segunda lista de ativos da Marina
inventario_b = [

    # Servidor que continua no inventário
    {"nome": "orbital-srv01", "tipo": "servidor"},

    # Servidor novo na segunda lista
    {"nome": "orbital-srv03", "tipo": "servidor"},

    # Roteador que continua no inventário
    {"nome": "orbital-rt01", "tipo": "roteador"},

    # Serviço novo na segunda lista
    {"nome": "portal-teste", "tipo": "servico"},

    # Fecha a lista de ativos
]

# Lista vazia para os nomes da primeira
nomes_a = []

# Percorre a primeira lista de ativos
for ativo in inventario_a:

    # Guarda só o nome do ativo
    nomes_a.append(ativo["nome"])

# Lista vazia para os nomes da segunda
nomes_b = []

# Percorre a segunda lista de ativos
for ativo in inventario_b:

    # Guarda só o nome do ativo
    nomes_b.append(ativo["nome"])

# Conjunto com os nomes da primeira
conjunto_a = set(nomes_a)

# Conjunto com os nomes da segunda
conjunto_b = set(nomes_b)

# Quem está só na primeira lista
so_a = sorted(conjunto_a - conjunto_b)

# Quem está só na segunda lista
so_b = sorted(conjunto_b - conjunto_a)

# Quem está nas duas listas
nas_duas = sorted(conjunto_a & conjunto_b)

# Mostra o título e o total do grupo
print("Só na primeira:", len(so_a))

# Percorre os nomes do grupo
for nome in so_a:

    # Mostra um nome por linha
    print("-", nome)

# Mostra o título e o total do grupo
print("Só na segunda:", len(so_b))

# Percorre os nomes do grupo
for nome in so_b:

    # Mostra um nome por linha
    print("-", nome)

# Mostra o título e o total do grupo
print("Nas duas:", len(nas_duas))

# Percorre os nomes do grupo
for nome in nas_duas:

    # Mostra um nome por linha
    print("-", nome)

# Primeira lista de ativos da Marina
inventario_a = [

    # Servidor de chamados fictício
    {"nome": "orbital-srv01", "tipo": "servidor"},

    # Servidor de alertas fictício
    {"nome": "orbital-srv02", "tipo": "servidor"},

    # Roteador fictício do laboratório
    {"nome": "orbital-rt01", "tipo": "roteador"},

    # Computador fictício de um usuário
    {"nome": "orbital-pc01", "tipo": "computador"},

    # Fecha a lista de ativos
]

# Segunda lista de ativos da Marina
inventario_b = [

    # Servidor que continua no inventário
    {"nome": "orbital-srv01", "tipo": "servidor"},

    # Servidor novo na segunda lista
    {"nome": "orbital-srv03", "tipo": "servidor"},

    # Roteador que continua no inventário
    {"nome": "orbital-rt01", "tipo": "roteador"},

    # Serviço novo na segunda lista
    {"nome": "portal-teste", "tipo": "servico"},

    # Fecha a lista de ativos
]

# Lista vazia para os nomes da primeira
nomes_a = []

# Percorre a primeira lista de ativos
for ativo in inventario_a:

    # Guarda só o nome do ativo
    nomes_a.append(ativo["nome"])

# Lista vazia para os nomes da segunda
nomes_b = []

# Percorre a segunda lista de ativos
for ativo in inventario_b:

    # Guarda só o nome do ativo
    nomes_b.append(ativo["nome"])

# Conjunto com os nomes da primeira
conjunto_a = set(nomes_a)

# Conjunto com os nomes da segunda
conjunto_b = set(nomes_b)

# Quem está só na primeira lista
so_a = sorted(conjunto_a - conjunto_b)

# Quem está só na segunda lista
so_b = sorted(conjunto_b - conjunto_a)

# Quem está nas duas listas
nas_duas = sorted(conjunto_a & conjunto_b)

# Mostra o título e o total do grupo
print("Só na primeira:", len(so_a))

# Percorre os nomes do grupo
for nome in so_a:

    # Mostra um nome por linha
    print("-", nome)

# Mostra o título e o total do grupo
print("Só na segunda:", len(so_b))

# Percorre os nomes do grupo
for nome in so_b:

    # Mostra um nome por linha
    print("-", nome)

# Mostra o título e o total do grupo
print("Nas duas:", len(nas_duas))

# Percorre os nomes do grupo
for nome in nas_duas:

    # Mostra um nome por linha
    print("-", nome)
