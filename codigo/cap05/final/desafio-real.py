# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-05.md:432-440.

import argparse
import contextlib
import io

with contextlib.redirect_stdout(io.StringIO()):
    from ferramentas import broadcast_de, pertence, rede_de, total_enderecos


def main() -> None:
    endereco = "192.0.2.130/25"
    rede = rede_de(endereco)
    print("Rede:", rede)
    print("Broadcast:", broadcast_de(endereco))
    print("Total de endereços:", total_enderecos(endereco))
    print("192.0.2.200 pertence:", pertence("192.0.2.200", rede))


if __name__ == "__main__":
    main()
