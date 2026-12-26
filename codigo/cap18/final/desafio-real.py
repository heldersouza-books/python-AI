# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-18.md:361 (CH-018-R).
# Separa o último traceback do registro, mascara e limita como o explicador
# e mostra o texto pronto. Não chama o modelo.

import argparse
from pathlib import Path

from explicador import limitar, mascarar

MARCA = "Traceback (most recent call last):"


def ultimo_traceback(texto: str) -> str:
    posicao = texto.rfind(MARCA)
    if posicao < 0:
        raise ValueError("nenhum traceback no registro")
    return texto[posicao:].strip()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Último traceback do registro, mascarado e limitado.")
    parser.add_argument("registro", type=Path,
                        help="arquivo de registro com vários tracebacks")
    args = parser.parse_args(argv)
    try:
        texto = args.registro.read_text(encoding="utf-8", errors="replace")
        pronto = limitar(mascarar(ultimo_traceback(texto)))
    except (OSError, ValueError) as erro:
        print(type(erro).__name__)
        return 1
    print(pronto)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
