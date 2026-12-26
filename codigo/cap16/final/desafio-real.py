# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-16.md:390 (CH-016-R).
# Somente leitura: coleta um roteador por vez, guarda backup mascarado de
# cada um e conta os problemas de conformidade. Não corrige nenhum.

import argparse
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from rede import avaliar, coletar, conectar, mascarar_config

MAX_ROTEADORES = 20


def ler_lista(caminho: Path) -> list[str]:
    hosts = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        nome = linha.split("#", 1)[0].strip()
        if not nome:
            continue
        if (not re.fullmatch(r"[A-Za-z0-9.-]+", nome)
                or nome.startswith(".") or nome.endswith(".")
                or ".." in nome):
            raise ValueError("nome de roteador inválido")
        if nome not in hosts:
            hosts.append(nome)
    if not hosts or len(hosts) > MAX_ROTEADORES:
        raise ValueError("lista precisa ter de 1 a 20 roteadores")
    return hosts


def guardar_backup(pasta: Path, host: str, texto: str) -> Path:
    pasta.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destino = pasta / f"{host}-{carimbo}.txt"
    with destino.open("x", encoding="utf-8") as arquivo:
        arquivo.write(texto)
    destino.chmod(0o600)
    return destino


def resumir(hosts, referencia, config, pasta_backup, conectar_fn=conectar):
    """Devolve (linhas, fora_da_regra) coletando um roteador por vez."""
    linhas = []
    fora_da_regra = False
    for host in hosts:
        try:
            conexao = conectar_fn(config, host)
            try:
                coletado = coletar(conexao)
            finally:
                conexao.disconnect()
            backup = guardar_backup(pasta_backup, host, coletado)
            problemas = avaliar(coletado, referencia)
        except Exception as erro:  # SDK Docker: só o tipo, sem dado interno
            fora_da_regra = True
            linhas.append(f"{host}: FALHA {type(erro).__name__}")
            continue
        if problemas:
            fora_da_regra = True
        linhas.append(
            f"{host}: {len(problemas)} problema(s) backup {backup.name}")
    return linhas, fora_da_regra


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Resumo de conformidade de vários roteadores, só leitura.")
    parser.add_argument("lista", type=Path,
                        help="arquivo com um roteador de teste por linha")
    parser.add_argument("--referencia", type=Path, default=Path("referencia.txt"))
    parser.add_argument("--backups", type=Path, default=Path("backups"))
    args = parser.parse_args(argv)
    try:
        config = {
            "usuario": os.environ["NET_USUARIO"],
            "chave": os.environ["NET_CHAVE"],
            "known_hosts": os.environ["NET_KNOWN_HOSTS"],
        }
        if not Path(config["chave"]).is_file():
            raise ValueError("chave SSH não encontrada")
        hosts = ler_lista(args.lista)
        referencia = mascarar_config(
            args.referencia.read_text(encoding="utf-8"))
        linhas, fora_da_regra = resumir(
            hosts, referencia, config, args.backups)
    except Exception as erro:  # SDK/SSH: só o tipo, sem dado interno
        print(type(erro).__name__)
        return 1
    for linha in linhas:
        print(linha)
    return 1 if fora_da_regra else 0


if __name__ == "__main__":
    raise SystemExit(main())
