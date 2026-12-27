"""manuais.py — Capítulo 20: Pergunte aos seus manuais.

Entrada pelo terminal: lê só a pasta de manuais indicada, indexa com o
modelo de embeddings local e responde com a fonte citada, ou "não sei".
Os nomes dos modelos vêm do ambiente: MODELO_EMBEDDINGS_LOCAL e
MODELO_LOCAL. Com --so-mascarar, só mostra os fragmentos mascarados.
Com --indice, salva o índice local ou reaproveita o já salvo, conferindo
o nome do modelo gravado nele.
"""

import argparse
import os
import sys
from pathlib import Path

import httpx

from consulta import responder
from indice import carregar_indice, indexar, ler_manuais, salvar_indice


# Mostra os fragmentos mascarados para revisão
def mostrar_mascarados(pasta: Path) -> int:
    for fragmento in ler_manuais(pasta):
        print(f"[{fragmento['id']}] {fragmento['arquivo']} · "
              f"{fragmento['secao']}")
        print(fragmento["texto"])
    return 0


# Indexa a pasta ou reaproveita o índice salvo
def obter_indice(pasta: Path, caminho_indice, modelo_emb: str,
                 cliente: httpx.Client) -> tuple[list, list]:

    # Índice já salvo: carrega conferindo o modelo
    if caminho_indice is not None and caminho_indice.is_file():
        return carregar_indice(caminho_indice, modelo_emb)

    # Sem índice salvo, indexa os manuais da pasta
    fragmentos, vetores = indexar(pasta, modelo_emb, cliente)

    # Salva para reaproveitar, se foi pedido
    if caminho_indice is not None:
        salvar_indice(caminho_indice, modelo_emb, fragmentos, vetores)

    return fragmentos, vetores


# Programa principal do capítulo
def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Pergunte aos manuais da pasta indicada.")
    parser.add_argument("pasta", type=Path,
                        help="pasta de manuais autorizada")
    parser.add_argument("pergunta", help="pergunta em linguagem natural")
    parser.add_argument("--so-mascarar", action="store_true",
                        help="mostra os fragmentos mascarados e sai")
    parser.add_argument("--indice", type=Path,
                        help="arquivo do índice local a salvar ou reusar")
    args = parser.parse_args(argv)

    try:

        # Revisão dos fragmentos, sem modelo nenhum
        if args.so_mascarar:
            return mostrar_mascarados(args.pasta)

        # Nomes dos modelos locais, fora do código
        modelo_emb = os.environ.get("MODELO_EMBEDDINGS_LOCAL", "")
        modelo_ger = os.environ.get("MODELO_LOCAL", "")
        if not modelo_emb or not modelo_ger:
            print("Faltam MODELO_EMBEDDINGS_LOCAL e/ou MODELO_LOCAL.",
                  file=sys.stderr)
            return 1

        # Busca e geração só na própria máquina
        with httpx.Client(timeout=120, trust_env=False) as cliente:
            fragmentos, vetores = obter_indice(
                args.pasta, args.indice, modelo_emb, cliente)
            texto, fontes = responder(
                args.pergunta, fragmentos, vetores,
                modelo_emb, modelo_ger, cliente)

    except (OSError, ValueError, httpx.HTTPError) as erro:

        # Só o tipo do erro, sem trecho de manual
        print(type(erro).__name__, file=sys.stderr)
        return 1

    # Resposta, ou exatamente "não sei"
    print(texto)

    # Fontes citadas, para conferir no manual
    if fontes:
        citadas = "; ".join(
            f"[{fonte['id']}] {fonte['arquivo']} · {fonte['secao']}"
            for fonte in fontes)
        print(f"Fontes: {citadas}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
