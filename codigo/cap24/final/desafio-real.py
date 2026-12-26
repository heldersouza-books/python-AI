# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-24.md:449 (CH-024-R).
# Confere os arquivos obrigatórios da entrega e as versões fixadas,
# sem rede e sem segredo, e imprime o que está presente ou faltando.
# Somente leitura: não grava nada na pasta conferida.

import argparse
import re
from pathlib import Path

OBRIGATORIOS = (
    "autoops_saude.py",
    "tests/test_autoops_saude.py",
    "requirements.txt",
    "requirements-dev.txt",
    ".gitignore",
    ".dockerignore",
    "Dockerfile",
    ".github/workflows/ci.yml",
)
MANIFESTOS = ("requirements.txt", "requirements-dev.txt")
NOME_PACOTE = re.compile(r"[A-Za-z0-9_.-]+")


def conferir_versoes(caminho: Path) -> tuple[int, list[str]]:
    """Devolve (fixadas, pacotes sem versão fixada) sem imprimir segredo."""
    fixadas = 0
    sem_fixar = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.split("#", 1)[0].strip()
        if not linha or linha.startswith("-"):
            continue
        nome = NOME_PACOTE.match(linha)
        rotulo = nome.group(0) if nome else "linha-invalida"
        if "==" in linha and "://" not in linha:
            fixadas += 1
        else:
            sem_fixar.append(rotulo)
    return fixadas, sem_fixar


def conferir(pasta: Path) -> tuple[list[str], bool]:
    linhas = []
    completo = True
    for relativo in OBRIGATORIOS:
        presente = (pasta / relativo).is_file()
        completo = completo and presente
        linhas.append(f"{'presente' if presente else 'faltando'}: {relativo}")
    for manifesto in MANIFESTOS:
        caminho = pasta / manifesto
        if not caminho.is_file():
            continue
        fixadas, sem_fixar = conferir_versoes(caminho)
        linhas.append(f"{manifesto}: {fixadas} versao(oes) fixada(s)")
        for pacote in sem_fixar:
            completo = False
            linhas.append(f"sem-fixar: {manifesto} {pacote}")
    return linhas, completo


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Resumo da entrega: arquivos e versões fixadas.")
    parser.add_argument("--pasta", type=Path, default=Path("."),
                        help="pasta do projeto (padrão: .)")
    args = parser.parse_args(argv)
    if not args.pasta.is_dir():
        print("ValueError")
        return 1
    try:
        linhas, completo = conferir(args.pasta)
    except OSError as erro:
        print(type(erro).__name__)
        return 1
    for linha in linhas:
        print(linha)
    return 0 if completo else 1


if __name__ == "__main__":
    raise SystemExit(main())
