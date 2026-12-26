# Fonte: capitulos/cap-06.md:100, 139, 192, 230, 269
# RECONSTRUÍDO por montagem de blocos do manuscrito — não é original confirmado.
# Correção editorial 2026-12-26: alvos definido + breakpoint removido.

import ipaddress
import logging
import socket
import time

# Alvos de exemplo do planejamento; use somente endereços autorizados.
ALVOS = ["127.0.0.1", "192.0.2.300", "192.0.2.10"]

logging.basicConfig(
    filename="monitor.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


def endereco_valido(alvo: str) -> bool:
    try:
        ipaddress.ip_address(alvo)
    except ValueError:
        return False
    return True


def testa_uma_vez(alvo: str) -> bool:
    soquete = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    soquete.settimeout(2)
    try:
        soquete.connect((alvo, 8000))
    except OSError as erro:
        logging.warning("%s falhou: %s", alvo, erro)
        return False
    else:
        return True
    finally:
        soquete.close()


def testa_com_tentativas(alvo: str) -> bool:
    tentativa = 1
    while tentativa <= 3:
        if testa_uma_vez(alvo):
            return True
        if tentativa < 3:
            time.sleep(1)
        tentativa += 1
    return False


def main() -> None:
    logging.info("Verificação iniciada")
    for alvo in ALVOS:
        if not endereco_valido(alvo):
            mensagem = f"{alvo} endereço inválido, seguindo"
            print(mensagem)
            logging.warning("%s", mensagem)
            continue

        if testa_com_tentativas(alvo):
            mensagem = f"{alvo} no ar"
            print(mensagem)
            logging.info("%s", mensagem)
        else:
            mensagem = f"{alvo} fora após 3 tentativas"
            print(mensagem)
            logging.error("%s", mensagem)

    logging.info("Verificação concluída")


if __name__ == "__main__":
    main()
