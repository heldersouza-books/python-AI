"""desafio-real.py — Capítulo 1 — Relatório de saúde do computador.

Python para IA e Automação.
"""

import shutil


def main() -> None:
    disco = shutil.disk_usage("/")
    gb = 1024 ** 3
    livre_gb = disco.free / gb
    total_gb = disco.total / gb
    usado_gb = disco.used / gb
    print(f"Espaço livre: {livre_gb:.2f} GB")
    print(f"Espaço total: {total_gb:.2f} GB")
    print(f"Espaço usado: {usado_gb:.2f} GB")
    if livre_gb < total_gb * 0.15:
        print("ATENÇÃO: Espaço crítico!")


if __name__ == "__main__":
    main()
