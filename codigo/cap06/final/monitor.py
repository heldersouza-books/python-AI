# Fonte: capitulos/cap-06.md:100, 139, 192, 230, 269
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz a validação de endereços IP
import ipaddress

# Define a função que valida o endereço
def endereco_valido(alvo: str) -> bool:

    # Tenta converter o texto em endereço
    try:

        # Converte; gera ValueError se inválido
        ipaddress.ip_address(alvo)

    # Quando o endereço é inválido
    except ValueError:

        # Devolve falso para endereço inválido
        return False

    # Sem erro, o endereço é válido
    else:

        # Devolve verdadeiro para endereço válido
        return True

# Testa um endereço inválido de propósito
print(endereco_valido("192.0.2.300"))

# Traz a ferramenta de rede
import socket

# Define a função que testa uma vez
def testa_uma_vez(alvo: str) -> bool:

    # Guarda a família IPv4
    familia = socket.AF_INET

    # Guarda o tipo TCP
    tipo = socket.SOCK_STREAM

    # Cria o soquete com família e tipo
    soquete = socket.socket(familia, tipo)

    # Define dois segundos de espera
    soquete.settimeout(2)

    # Tenta conectar na porta 8000
    try:

        # Conecta; gera OSError se falhar
        soquete.connect((alvo, 8000))

    # Quando a conexão falha
    except OSError as erro:

        # Mostra o motivo da falha
        print(alvo, "falhou:", erro)

        # Devolve falso: não respondeu
        return False

    # Sem erro, a conexão funcionou
    else:

        # Devolve verdadeiro: respondeu
        return True

    # Aconteça o que acontecer
    finally:

        # Libera o soquete sempre
        soquete.close()

# Traz a pausa entre tentativas
import time

# Define a função com novas tentativas
def testa_com_tentativas(alvo: str) -> bool:

    # Começa na primeira tentativa
    tentativa = 1

    # Repete até três tentativas
    while tentativa <= 3:

        # Testa o alvo uma vez
        if testa_uma_vez(alvo):

            # Respondeu: encerra com sucesso
            return True

        # Ainda há tentativa sobrando?
        if tentativa < 3:

            # Espera um segundo antes de repetir
            time.sleep(1)

        # Avança para a próxima tentativa
        tentativa = tentativa + 1

    # Esgotou as tentativas sem resposta
    return False

# Traz o registro de eventos
import logging

# Configura o registro em arquivo
logging.basicConfig(

    # Nome do arquivo de registro
    filename="monitor.log",

    # Registra INFO e os níveis acima
    level=logging.INFO,

    # Mostra hora, nível e mensagem
    format="%(asctime)s %(levelname)s %(message)s",
)

# Registra uma informação normal
logging.info("Verificação iniciada")

# Registra um aviso de falha
logging.warning("%s: %s", "192.0.2.10", "sem resposta")

# Registra um erro confirmado
logging.error("%s fora", "192.0.2.10")

# Percorre cada alvo da lista
for alvo in alvos:

    # Pausa aqui só durante a investigação
    breakpoint()

    # Mostra o alvo atual
    print("Alvo:", alvo)
