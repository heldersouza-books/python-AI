# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-06.md:451-459.

import argparse
import ipaddress
import logging
import socket
import time


ALVOS = ("192.0.2.10", "192.0.2.11")
TENTATIVAS = 2
PORTA = 8000


def endereco_valido(alvo: str) -> bool:
    try:
        ipaddress.ip_address(alvo)
    except ValueError:
        return False
    return True


def uma_tentativa(alvo: str) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
        cliente.settimeout(2)
        try:
            cliente.connect((alvo, PORTA))
        except OSError as erro:
            logging.warning("%s: %s", alvo, type(erro).__name__)
            return False
        return True


def verificar(alvo: str, tentativas: int = TENTATIVAS) -> bool:
    if not endereco_valido(alvo):
        logging.error("%s: endereço inválido", alvo)
        print(f"Endereço inválido: {alvo}")
        return False
    for numero in range(1, tentativas + 1):
        logging.info("%s tentativa %d/%d", alvo, numero, tentativas)
        if uma_tentativa(alvo):
            return True
        if numero < tentativas:
            time.sleep(1)
    return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", default="monitor.log")
    args = parser.parse_args(argv)
    logging.basicConfig(
        filename=args.log, level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s")
    falhas = 0
    for alvo in ALVOS:
        if not verificar(alvo):
            falhas += 1
    return int(falhas > 0)


if __name__ == "__main__":
    raise SystemExit(main())
