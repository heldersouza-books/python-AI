# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-22.md:390 (CH-022-R).
# Imprime o catálogo exposto (ferramentas, serviços, teto e transporte)
# para aprovação, sem ligar servidor nenhum: lê só ferramentas_mcp.py.

import argparse
from datetime import date
from typing import get_args

import ferramentas_mcp as fm


def catalogo() -> list[str]:
    return [
        "ferramentas (somente leitura): " + ", ".join(fm.PERMITIDAS),
        "servicos: " + ", ".join(get_args(fm.Servico)),
        f"teto: {fm.MAX_LOGS} linhas de log por consulta, "
        f"{fm.MAX_LINHA} caracteres por linha",
        "transporte: stdio local, sem porta na rede",
    ]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Catálogo MCP exposto, por escrito, sem ligar servidor.")
    parser.add_argument("--data", default=date.today().isoformat(),
                        help="data da revisão (padrão: hoje)")
    args = parser.parse_args(argv)
    for linha in catalogo():
        print(linha)
    print(f"revisao: {args.data}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
