# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-21.md:441 (CH-021-R); comando citado no capítulo e
# no apêndice G: python desafio-real.py auditoria.jsonl
# Mostra só a contagem por tipo de evento, sem mostrar conteúdo nenhum.

import argparse
import json
import re
from collections import Counter
from pathlib import Path

TIPO_VALIDO = re.compile(r"[A-Za-z0-9_-]{1,40}\Z")


def contar(caminho: Path) -> Counter:
    contagem = Counter()
    with caminho.open(encoding="utf-8") as arquivo:
        for linha in arquivo:
            linha = linha.strip()
            if not linha:
                continue
            try:
                registro = json.loads(linha)
            except ValueError:
                contagem["invalido"] += 1
                continue
            tipo = None
            if isinstance(registro, dict):
                tipo = registro.get("evento") or registro.get("tipo")
            if isinstance(tipo, str) and TIPO_VALIDO.fullmatch(tipo):
                contagem[tipo] += 1
            else:
                contagem["invalido"] += 1
    return contagem


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Resumo da auditoria: contagem por tipo de evento.")
    parser.add_argument("auditoria", type=Path,
                        help="arquivo de auditoria (JSONL)")
    args = parser.parse_args(argv)
    try:
        contagem = contar(args.auditoria)
    except OSError as erro:
        print(type(erro).__name__)
        return 1
    for tipo in sorted(contagem):
        print(f"{tipo}: {contagem[tipo]}")
    print(f"total: {sum(contagem.values())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
