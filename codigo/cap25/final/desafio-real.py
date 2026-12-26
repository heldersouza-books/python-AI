# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-25.md:723 (CH-025-R); comando do apêndice G:
# python desafio-real.py --pasta .
# Lista propostas pendentes (código, serviço e ação) e o resumo do
# histórico, sem chamar modelo e sem rede. Somente leitura.

import argparse
import sqlite3
from pathlib import Path

import nucleo


def pendentes(pasta: Path) -> list[str]:
    propostas = nucleo.carregar_json(pasta / "propostas.json", {})
    if not isinstance(propostas, dict):
        raise ValueError("propostas fora do formato")
    linhas = []
    for codigo in sorted(propostas):
        proposta = propostas[codigo]
        if not isinstance(proposta, dict):
            raise ValueError("proposta fora do formato")
        if proposta.get("estado") != "pendente":
            continue
        linhas.append(
            f"pendente {codigo} {proposta.get('servico', '?')} "
            f"{proposta.get('acao', '?')}")
    return linhas


def historico(pasta: Path) -> dict:
    caminho = pasta / "historico.db"
    if not caminho.is_file():
        return {"ok": 0, "falha": 0, "pendente": 0, "recusado": 0,
                "total": 0}
    if caminho.is_symlink():
        raise ValueError("histórico não pode ser link simbólico")
    con = sqlite3.connect(f"file:{caminho}?mode=ro", uri=True)
    try:
        return nucleo.resumo(con)
    finally:
        con.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Resumo da central: pendentes e histórico, só leitura.")
    parser.add_argument("--pasta", type=Path, default=Path("."),
                        help="pasta de trabalho da central (padrão: .)")
    args = parser.parse_args(argv)
    try:
        linhas = pendentes(args.pasta)
        contagem = historico(args.pasta)
    except (OSError, ValueError, sqlite3.Error) as erro:
        print(type(erro).__name__)
        return 1
    for linha in linhas:
        print(linha)
    if not linhas:
        print("pendente: nenhuma")
    print(
        f"historico: total {contagem['total']} ok {contagem['ok']} "
        f"falha {contagem['falha']} pendente {contagem['pendente']} "
        f"recusado {contagem['recusado']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
