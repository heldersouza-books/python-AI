# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-19.md:361 (CH-019-R).
# Lê o arquivo de resultados já classificados, valida cada classificação
# contra o mesmo formato (Triagem) e mostra só urgente e revisar.
# Aceita lista JSON de classificações ou linhas "fila {json}" da triagem.py.

import argparse
import json
from pathlib import Path

from pydantic import ValidationError

from triagem import Triagem, fila, mascarar

MAX_ITENS = 200


def ler_resultados(caminho: Path) -> list:
    texto = caminho.read_text(encoding="utf-8").strip()
    if not texto:
        return []
    if texto.startswith("["):
        dados = json.loads(texto)
        if not isinstance(dados, list):
            raise ValueError("resultados precisam ser uma lista")
        itens = dados
    else:
        itens = []
        for linha in texto.splitlines():
            linha = linha.strip()
            if not linha:
                continue
            if linha == "revisar formato-invalido":
                itens.append(None)
                continue
            _destino, _, resto = linha.partition(" ")
            itens.append(json.loads(resto) if resto else None)
    if len(itens) > MAX_ITENS:
        raise ValueError("resultados acima do teto de 200 itens")
    return itens


def atencao(itens: list) -> list[str]:
    """Só urgente e revisar; classificação fora do formato vira revisar."""
    linhas = []
    for item in itens:
        try:
            triagem = Triagem.model_validate(item)
        except ValidationError:
            linhas.append("revisar formato-invalido")
            continue
        destino = fila(triagem)
        if destino == "normal":
            continue
        linhas.append(
            f"{destino} {triagem.categoria} {triagem.urgencia} "
            f"{mascarar(triagem.resumo)}")
    return linhas


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Da lista classificada, só urgente e revisar.")
    parser.add_argument("resultados", type=Path,
                        help="arquivo de resultados da triagem")
    args = parser.parse_args(argv)
    try:
        linhas = atencao(ler_resultados(args.resultados))
    except (OSError, ValueError) as erro:
        print(type(erro).__name__)
        return 1
    for linha in linhas:
        print(linha)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
