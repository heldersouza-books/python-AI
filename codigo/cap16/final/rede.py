# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-16.md:70,103,123,149,211 e prosa adjacente.
# Revisão semântica humana pendente.

import argparse
import difflib
import os
import re
from datetime import datetime, timezone
from pathlib import Path


OBRIGATORIAS = (
    "hostname orbital-rtr01",
    "ntp server ntp.example.com",
    "logging host log.example.com",
)
PROIBIDAS = ("ip http server",)
SEGREDOS = ("password", "secret", "community", "key")
MAX_TEXTO = 50000


def mascarar_config(texto: str) -> str:
    if len(texto) > MAX_TEXTO:
        raise ValueError("configuração acima do teto")
    saida = []
    for linha in texto.splitlines():
        minuscula = linha.lower()
        partes = linha.strip().split()
        if any(marca in minuscula for marca in SEGREDOS) and partes:
            recuo = linha[:len(linha) - len(linha.lstrip())]
            linha = recuo + partes[0] + " <mascarado>"
        saida.append(linha)
    return "\n".join(saida) + ("\n" if texto.endswith("\n") else "")


def avaliar(texto: str, referencia: str) -> list[str]:
    linhas = set(texto.splitlines())
    hostname = [linha for linha in linhas if linha.startswith("hostname ")]
    problemas = []
    if hostname != ["hostname orbital-rtr01"]:
        problemas.append("hostname divergente")
    problemas.extend(linha for linha in OBRIGATORIAS[1:]
                     if linha not in linhas)
    problemas.extend(linha for linha in PROIBIDAS if linha in linhas)
    return problemas


def plano(problemas: list[str]) -> tuple[list[str], list[str]]:
    comandos = []
    volta = []
    for linha in problemas:
        if linha == "hostname divergente":
            continue
        if linha in OBRIGATORIAS:
            comandos.append(linha)
            volta.append("no " + linha)
        elif linha == "ip http server":
            comandos.append("no ip http server")
            volta.append("ip http server")
    return comandos, list(reversed(volta))


def diferenca(referencia: str, coletado: str) -> str:
    return "".join(difflib.unified_diff(
        referencia.splitlines(keepends=True),
        coletado.splitlines(keepends=True),
        fromfile="referencia", tofile="coletado", n=2))


def coletar(conexao) -> str:
    texto = conexao.send_command("show running-config", read_timeout=15)
    return mascarar_config(texto)


def executar_plano(conexao, antes: str, referencia: str) -> dict:
    problemas = avaliar(antes, referencia)
    comandos, volta = plano(problemas)
    if not comandos:
        return {"estado": "sem-correção", "problemas": problemas}
    try:
        conexao.send_config_set(comandos, read_timeout=15)
        depois = coletar(conexao)
        restantes = avaliar(depois, referencia)
        if restantes:
            raise RuntimeError("correção não conferiu")
        return {"estado": "corrigido", "restantes": []}
    except (OSError, RuntimeError):
        if volta:
            conexao.send_config_set(volta, read_timeout=15)
        return {"estado": "voltou-atrás",
                "restantes": avaliar(coletar(conexao), referencia)}


def conectar(config: dict, host: str):
    from netmiko import ConnectHandler

    return ConnectHandler(
        device_type="cisco_ios", host=host, username=config["usuario"],
        use_keys=True, key_file=config["chave"], allow_agent=False,
        ssh_strict=True, alt_host_keys=True,
        alt_key_file=config["known_hosts"],
        conn_timeout=5, auth_timeout=5, banner_timeout=5,
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("host")
    parser.add_argument("--referencia", type=Path, required=True)
    parser.add_argument("--executar", action="store_true")
    parser.add_argument("--confirmar")
    args = parser.parse_args(argv)
    if args.executar and args.confirmar != args.host:
        parser.error("--confirmar precisa repetir o host")
    try:
        config = {
            "usuario": os.environ["NET_USUARIO"],
            "chave": os.environ["NET_CHAVE"],
            "known_hosts": os.environ["NET_KNOWN_HOSTS"],
        }
        if not Path(config["chave"]).is_file():
            raise ValueError("chave SSH não encontrada")
        referencia = mascarar_config(args.referencia.read_text(encoding="utf-8"))
        conexao = conectar(config, args.host)
        try:
            antes = coletar(conexao)
            problemas = avaliar(antes, referencia)
            print(diferenca(referencia, antes), end="")
            print("problemas:", problemas)
            if args.executar:
                resultado = executar_plano(conexao, antes, referencia)
                print(resultado)
        finally:
            conexao.disconnect()
    except (KeyError, OSError, ValueError) as erro:
        print(type(erro).__name__)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
