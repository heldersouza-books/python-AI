"""desafio-real.py — Capítulo 5 — Caixa de ferramentas de rede.

Python para IA e Automação.
"""

from autoops.ferramentas import (broadcast_de, pertence, rede_de,
                                 total_enderecos)


def main() -> None:
    endereco = "192.0.2.130/25"
    rede = rede_de(endereco)
    print("Rede:", rede)
    print("Broadcast:", broadcast_de(endereco))
    print("Total de endereços:", total_enderecos(endereco))
    print("192.0.2.200 pertence:", pertence("192.0.2.200", rede))


if __name__ == "__main__":
    main()
