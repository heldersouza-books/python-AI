# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-02.md:374-382.

import argparse


def padronizar_maquina(texto: str) -> tuple[str, bool]:
    maquina = texto.strip().lower().replace(" ", "-").replace("_", "-")
    sem_separadores = maquina.replace("-", "").replace(".", "")
    valida = (
        bool(sem_separadores)
        and sem_separadores.isalnum()
        and sem_separadores.isascii()
    )
    return maquina, valida


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("maquina")
    args = parser.parse_args(argv)
    maquina, valida = padronizar_maquina(args.maquina)
    print(f"Máquina: {maquina}")
    print(f"Máquina válida: {valida}")
    return 0 if valida else 1


if __name__ == "__main__":
    raise SystemExit(main())
