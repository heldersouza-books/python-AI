# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-15.md:450 (CH-015-R).
# Somente leitura: roda "disco" e "memoria" da lista fixa de servidores.py,
# reusando a mesma lista conferida e a mesma configuração nas duas leituras.

import argparse
import os
from pathlib import Path

from servidores import executar, ler_config, ler_hosts


def resumir(hosts, config, paralelo=1, executar_fn=executar):
    """Devolve (linhas, falhou): disco e memória lado a lado por servidor."""
    disco = executar_fn(hosts, "disco", config, paralelo)
    memoria = executar_fn(hosts, "memoria", config, paralelo)
    linhas = []
    falhou = False
    for host, item_disco, item_memoria in zip(hosts, disco, memoria):
        partes = [host]
        for rotulo, item in (("disco", item_disco), ("memoria", item_memoria)):
            if "erro" in item or item.get("codigo", 0):
                falhou = True
                partes.append(f"{rotulo}: FALHA")
            else:
                texto = " / ".join(
                    linha.strip() for linha in item["saida"].splitlines()
                    if linha.strip())
                partes.append(f"{rotulo}: {texto}")
        linhas.append(" | ".join(partes))
    return linhas, falhou


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Disco e memória de cada servidor da lista, lado a lado.")
    parser.add_argument("arquivo", type=Path,
                        help="arquivo com um servidor de teste por linha")
    parser.add_argument("--paralelo", type=int, default=1)
    args = parser.parse_args(argv)
    try:
        hosts = ler_hosts(args.arquivo)
        config = ler_config(os.environ)
        linhas, falhou = resumir(hosts, config, args.paralelo)
    except Exception as erro:  # SDK/SSH: só o tipo, sem dado interno
        print(type(erro).__name__)
        return 1
    for linha in linhas:
        print(linha)
    return 1 if falhou else 0


if __name__ == "__main__":
    raise SystemExit(main())
