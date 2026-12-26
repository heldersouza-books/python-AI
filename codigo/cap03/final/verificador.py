# Fonte: capitulos/cap-03.md:86, 107, 122, 161, 202
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Guarda o alvo de teste
alvo = "192.0.2.10"

# Verifica se o alvo pertence à documentação
if alvo.startswith("192.0.2."):

    # Avisa que o alvo é fictício
    print("Alvo fictício")

# Quando a condição é falsa
else:

    # Avisa que é preciso autorização
    print("Só teste com autorização")

# Lista com o alvo local e um alvo de documentação
alvos = ["127.0.0.1", "192.0.2.10"]

# Percorre cada alvo da lista
for alvo in alvos:

    # Mostra o alvo atual
    print("Alvo:", alvo)

# Começa a contagem em zero
tentativa = 0

# Repete enquanto houver menos de três tentativas
while tentativa < 3:

    # Mostra o número da tentativa
    print("Tentativa:", tentativa)

    # Aumenta a contagem para garantir o fim
    tentativa = tentativa + 1

# Traz a ferramenta de rede
import socket

# Guarda a família IPv4
familia = socket.AF_INET

# Guarda o tipo TCP
tipo = socket.SOCK_STREAM

# Cria o soquete com família e tipo
soquete = socket.socket(familia, tipo)

# Define dois segundos de espera
soquete.settimeout(2)

# Tenta conectar e guarda o código
resultado = soquete.connect_ex(("127.0.0.1", 8000))

# Libera o soquete
soquete.close()

# Verifica o código recebido
if resultado == 0:

    # Avisa que o serviço respondeu
    print("Serviço no ar")

# Quando a conexão falha
else:

    # Avisa que a porta não respondeu
    print("Serviço fora")


# Guarda a família IPv4
familia = socket.AF_INET

# Guarda o tipo TCP
tipo = socket.SOCK_STREAM

# Lista com o alvo local e um alvo de documentação
alvos = ["127.0.0.1", "192.0.2.10"]

# Percorre cada alvo da lista
for alvo in alvos:

    # Cria o soquete com família e tipo
    soquete = socket.socket(familia, tipo)

    # Define dois segundos de espera
    soquete.settimeout(2)

    # Tenta conectar na porta 8000
    resultado = soquete.connect_ex((alvo, 8000))

    # Libera o soquete
    soquete.close()

    # Verifica o código recebido
    if resultado == 0:

        # Avisa que o serviço respondeu
        print(alvo, "no ar")

    # Quando a conexão falha
    else:

        # Avisa que a porta não respondeu
        print(alvo, "fora")
