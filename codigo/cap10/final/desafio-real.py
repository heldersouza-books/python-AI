# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-10.md:510-518.

import argparse
import os
import platform
import time
from datetime import timedelta

import psutil


def memoria_disponivel() -> int:
    return psutil.virtual_memory().available


def tempo_ligado() -> str:
    segundos = max(0, int(time.time() - psutil.boot_time()))
    duracao = timedelta(seconds=segundos)
    return str(duracao)


def main() -> int:
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        print("Rode como usuário comum, sem sudo.")
        return 2
    disco = psutil.disk_usage("/")
    memoria = memoria_disponivel() / 1024 ** 3
    ligado = tempo_ligado()
    print("Máquina:", platform.node())
    print(f"Memória disponível: {memoria:.2f} GB")
    print("Tempo ligado:", ligado)
    print(f"Disco: {disco.percent}% usado")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
