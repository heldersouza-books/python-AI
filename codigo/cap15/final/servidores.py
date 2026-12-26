# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-15.md:68,91,120,164,202,225 e prosa adjacente.
# Revisão semântica humana pendente.

import argparse
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


COMANDOS = {
    "tempo-ligado": "uptime -p",
    "disco": "df -h /",
    "memoria": "free -m",
}
MAX_HOSTS = 20
MAX_PARALELO = 4
MAX_SAIDA = 4096


def validar_host(host: str) -> str:
    if (not re.fullmatch(r"[A-Za-z0-9.-]+", host)
            or host.startswith(".") or host.endswith(".")
            or ".." in host):
        raise ValueError("nome de servidor inválido")
    return host


def ler_hosts(caminho: Path) -> list[str]:
    hosts = []
    vistos = set()
    with caminho.open(encoding="utf-8") as arquivo:
        for linha in arquivo:
            nome = linha.split("#", 1)[0].strip()
            if not nome:
                continue
            validar_host(nome)
            if nome not in vistos:
                vistos.add(nome)
                hosts.append(nome)
    if not hosts or len(hosts) > MAX_HOSTS:
        raise ValueError("lista precisa ter de 1 a 20 servidores")
    return hosts


def ler_config(ambiente) -> dict:
    usuario = ambiente.get("SSH_USUARIO", "")
    chave = ambiente.get("SSH_CHAVE", "")
    conhecidos = Path(ambiente.get(
        "SSH_KNOWN_HOSTS", Path.home() / ".ssh" / "known_hosts"))
    if not usuario or not chave:
        raise ValueError("faltam variáveis: SSH_USUARIO, SSH_CHAVE")
    if not Path(chave).is_file():
        raise ValueError("chave SSH não encontrada")
    if not conhecidos.is_file():
        raise ValueError("known_hosts não encontrado")
    return {
        "usuario": usuario,
        "chave": chave,
        "known_hosts": str(conhecidos),
    }


def criar_cliente(config: dict):
    import paramiko

    cliente = paramiko.SSHClient()
    cliente.load_host_keys(config["known_hosts"])
    cliente.set_missing_host_key_policy(paramiko.RejectPolicy())
    return cliente


def verificar_destino(cliente, host: str) -> None:
    if cliente.get_host_keys().lookup(host) is None:
        raise ValueError("host sem identidade conhecida")


def executar_um(host: str, comando: str, config: dict,
                fabrica=criar_cliente) -> dict:
    if comando not in COMANDOS:
        raise ValueError("comando não permitido")
    cliente = fabrica(config)
    try:
        verificar_destino(cliente, host)
        cliente.connect(
            hostname=host, username=config["usuario"],
            key_filename=config["chave"], timeout=5,
            banner_timeout=5, auth_timeout=5,
            allow_agent=False, look_for_keys=False)
        _entrada, saida, erro = cliente.exec_command(
            COMANDOS[comando], timeout=10)
        texto = saida.read(MAX_SAIDA).decode("utf-8", errors="replace")
        texto_erro = erro.read(MAX_SAIDA).decode("utf-8", errors="replace")
        codigo = saida.channel.recv_exit_status()
        return {
            "host": host, "codigo": codigo,
            "saida": texto, "erro": texto_erro,
        }
    except (OSError, TimeoutError, ValueError) as erro:
        return {"host": host, "erro": type(erro).__name__}
    finally:
        cliente.close()


def executar(hosts: list[str], comando: str, config: dict,
             paralelo: int = 1, fabrica=criar_cliente) -> list[dict]:
    if comando not in COMANDOS:
        raise ValueError("comando não permitido")
    if not 1 <= len(hosts) <= MAX_HOSTS:
        raise ValueError("lista precisa ter de 1 a 20 servidores")
    if not 1 <= paralelo <= MAX_PARALELO:
        raise ValueError("paralelismo fora do teto")
    resultados = {}
    with ThreadPoolExecutor(max_workers=paralelo) as grupo:
        tarefas = {
            grupo.submit(executar_um, host, comando, config, fabrica): host
            for host in hosts
        }
        for tarefa in as_completed(tarefas):
            resultado = tarefa.result()
            resultados[resultado["host"]] = resultado
    return [resultados[host] for host in hosts]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("arquivo", type=Path)
    parser.add_argument("--comando", choices=tuple(COMANDOS),
                        default="tempo-ligado")
    parser.add_argument("--paralelo", type=int, default=1)
    args = parser.parse_args(argv)
    try:
        hosts = ler_hosts(args.arquivo)
        config = ler_config(os.environ)
        resultados = executar(hosts, args.comando, config, args.paralelo)
    except (OSError, ValueError) as erro:
        print(type(erro).__name__)
        return 2
    print(json.dumps(resultados, ensure_ascii=False))
    return int(any("erro" in item or item.get("codigo", 0) for item in resultados))


if __name__ == "__main__":
    raise SystemExit(main())
