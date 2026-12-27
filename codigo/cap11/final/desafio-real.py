"""desafio-real.py — Capítulo 11 — Comando `autoops` agendado.

Python para IA e Automação.
"""

import argparse
import sys
from pathlib import Path

import autoops


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="autoops", description="Automações do dia a dia")
    parser.add_argument("tarefa", choices=sorted(autoops.TAREFAS))
    parser.add_argument("--saida", "-s", default="")
    parser.add_argument("--silencioso", action="store_true")
    args = parser.parse_args(argv)
    try:
        resultado = autoops.TAREFAS[args.tarefa]()
    except OSError as erro:
        print(f"Falhou: {erro}", file=sys.stderr)
        return 1
    if args.saida:
        Path(args.saida).write_text(resultado + "\n", encoding="utf-8")
    if not args.silencioso:
        print(resultado)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
