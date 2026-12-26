# Fonte: capitulos/cap-05.md:86, 107, 134, 169
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Define a função que monta um rótulo
def rotulo(nome: str) -> str:

    # Devolve o nome entre colchetes
    return f"[{nome}]"

# Chama a função com um texto
print(rotulo("rede"))

# Traz a ferramenta oficial de endereços IP
import ipaddress

# Define a função que informa a versão do IP
def versao_ip(texto: str) -> int:

    # Converte o texto em endereço IP
    endereco = ipaddress.ip_address(texto)

    # Devolve 4 para IPv4 ou 6 para IPv6
    return endereco.version

# Chama a função com endereço fictício
print("Versão:", versao_ip("192.0.2.10"))

# Define a função que calcula a rede
def rede_de(texto: str) -> str:

    # Aceita endereço com prefixo, como /24
    rede = ipaddress.ip_network(texto, strict=False)

    # Devolve a rede em forma de texto
    return str(rede)

# Define a função do último endereço da rede
def broadcast_de(texto: str) -> str:

    # Calcula a rede a partir do texto
    rede = ipaddress.ip_network(texto, strict=False)

    # Devolve o endereço de broadcast
    return str(rede.broadcast_address)

# Define a função que conta os endereços
def total_enderecos(texto: str) -> int:

    # Calcula a rede a partir do texto
    rede = ipaddress.ip_network(texto, strict=False)

    # Devolve quantos endereços a rede tem
    return rede.num_addresses

# Define a função que testa se o IP pertence
def pertence(endereco: str, rede_texto: str) -> bool:

    # Converte o texto em endereço IP
    ip = ipaddress.ip_address(endereco)

    # Converte o texto em rede
    rede = ipaddress.ip_network(rede_texto, strict=False)

    # Devolve True se o IP está na rede
    return ip in rede

# Testa o endereço fictício na rede dele
print(pertence("192.0.2.10", "192.0.2.10/24"))
