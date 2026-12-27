"""desafio-real.py — Capítulo 3 — Verificador de serviços no ar.

Python para IA e Automação.
"""

import argparse
import socket


ALVOS = ("192.0.2.10", "192.0.2.11", "192.0.2.12")
PORTA = 8000
TEMPO_LIMITE = 2


def verificar(alvo: str, porta: int = PORTA) -> bool:
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    cliente.settimeout(TEMPO_LIMITE)
    try:
        return cliente.connect_ex((alvo, porta)) == 0
    finally:
        cliente.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Verifica três servidores na porta 8000.")
    parser.parse_args(argv)
    falhas = 0
    for alvo in ALVOS:
        estado = "OK" if verificar(alvo) else "FALHOU"
        print(f"{alvo}: {estado}")
        falhas += estado != "OK"
    return int(falhas > 0)


if __name__ == "__main__":
    raise SystemExit(main())
