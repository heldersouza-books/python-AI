"""desafio-real.py — Capítulo 20 (CH-020-R).

Lê a pasta de manuais e um arquivo JSON de perguntas, responde uma a
uma pelo desenho do capítulo (busca com limiar, resposta citada
conferida, reusando indice.py e consulta.py) e mostra só as perguntas
que voltaram "não sei", para a Paula providenciar o manual que falta.
"""

import argparse
import json
import os
from pathlib import Path

import httpx

from consulta import LIMIAR, TOP_K, responder
from indice import indexar, mascarar


# Teto de perguntas por rodada
MAX_PERGUNTAS = 50


# Lê a lista de perguntas do arquivo JSON
def ler_perguntas(caminho: Path) -> list:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if not isinstance(dados, list) or len(dados) > MAX_PERGUNTAS:
        raise ValueError("perguntas precisam ser lista de até 50 itens")
    perguntas = []
    for item in dados:
        if isinstance(item, dict):
            item = item.get("pergunta") or item.get("texto")
        if not isinstance(item, str):
            raise ValueError("cada pergunta precisa ser texto")
        perguntas.append(item)
    return perguntas


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description='Perguntas que os manuais não respondem ("não sei").')
    parser.add_argument("pasta", type=Path,
                        help="pasta de manuais autorizada")
    parser.add_argument("perguntas", type=Path,
                        help="arquivo JSON com a lista de perguntas")
    parser.add_argument("--limiar", type=float, default=LIMIAR)
    parser.add_argument("--top-k", type=int, default=TOP_K)
    args = parser.parse_args(argv)

    modelo_emb = os.environ.get("MODELO_EMBEDDINGS_LOCAL", "")
    modelo_ger = os.environ.get("MODELO_LOCAL", "")
    if not modelo_emb or not modelo_ger:
        print("ValueError")
        return 1

    try:
        perguntas = ler_perguntas(args.perguntas)
        with httpx.Client(timeout=120, trust_env=False) as cliente:
            fragmentos, vetores = indexar(
                args.pasta, modelo_emb, cliente)
            sem_resposta = []
            for pergunta in perguntas:
                texto, _fontes = responder(
                    pergunta, fragmentos, vetores,
                    modelo_emb, modelo_ger, cliente,
                    top_k=args.top_k, limiar=args.limiar)
                if texto == "não sei":
                    sem_resposta.append(pergunta)
    except (OSError, ValueError, httpx.HTTPError) as erro:
        print(type(erro).__name__)
        return 1

    for pergunta in sem_resposta:
        print(mascarar(pergunta.strip()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
