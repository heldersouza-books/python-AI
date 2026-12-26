# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-23.md:462 (CH-023-R).
# Lê o banco do ambiente (PAINEL_BANCO) em modo somente leitura e imprime
# total, ok, falha, período e as últimas falhas mascaradas.
# Não liga painel nenhum.

import argparse
import os
import sqlite3
from pathlib import Path

import banco


def resumir(caminho: Path, limite_falhas: int = 5) -> list[str]:
    if caminho.is_symlink() or not caminho.is_file():
        raise ValueError("banco do ambiente não encontrado")
    con = sqlite3.connect(f"file:{caminho}?mode=ro", uri=True)
    try:
        contagem = banco.resumo(con)
        inicio, fim = con.execute(
            "SELECT MIN(quando), MAX(quando) FROM execucoes").fetchone()
        falhas = banco.listar(con, limite_falhas, resultado="falha")
    finally:
        con.close()
    linhas = [
        f"total: {contagem['total']} ok: {contagem['ok']} "
        f"falha: {contagem['falha']}",
        f"periodo: {inicio or '-'} a {fim or '-'}",
    ]
    for falha in falhas:
        linhas.append(
            f"falha {falha['quando']} {falha['automacao']}: "
            f"{banco.mascarar(str(falha['detalhe']))}")
    return linhas


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Resumo do histórico, sem ligar o painel.")
    parser.add_argument("banco", type=Path, nargs="?",
                        default=Path(os.environ.get("PAINEL_BANCO", "")),
                        help="banco SQLite (padrão: PAINEL_BANCO do ambiente)")
    parser.add_argument("--falhas", type=int, default=5,
                        help="quantas últimas falhas mostrar (1 a 100)")
    args = parser.parse_args(argv)
    if not str(args.banco) or not 1 <= args.falhas <= banco.MAX_LINHAS:
        parser.error("defina PAINEL_BANCO e --falhas entre 1 e 100")
    try:
        linhas = resumir(args.banco, args.falhas)
    except (OSError, ValueError, sqlite3.Error) as erro:
        print(type(erro).__name__)
        return 1
    for linha in linhas:
        print(linha)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
