# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-14.md:508-516.

import argparse
import os
from pathlib import Path

from robo import (
    PERIODOS,
    baixar,
    destino_livre,
    entrar,
    ler_config,
)
from playwright.sync_api import sync_playwright


def rodar_periodos(pasta: Path, visivel: bool = True) -> list[tuple[Path, str]]:
    config = ler_config(os.environ)
    destinos = [destino_livre(pasta, periodo) for periodo in PERIODOS]
    resultados = []
    with sync_playwright() as playwright:
        navegador = playwright.chromium.launch(headless=not visivel)
        try:
            pagina = navegador.new_page()
            entrar(pagina, config)
            for periodo, destino in zip(PERIODOS, destinos):
                digest = baixar(pagina, periodo, destino)
                resultados.append((destino, digest))
        finally:
            navegador.close()
    return resultados


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pasta", type=Path, default=Path("relatorios"))
    parser.add_argument("--sem-janela", action="store_true")
    args = parser.parse_args(argv)
    try:
        resultados = rodar_periodos(args.pasta, not args.sem_janela)
    except (OSError, ValueError) as erro:
        print(type(erro).__name__)
        return 1
    for caminho, digest in resultados:
        print(f"{caminho.name} SHA-256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
