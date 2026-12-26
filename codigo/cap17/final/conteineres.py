# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-17.md:71,106,151,171 e prosa adjacente.
# Revisão semântica humana pendente.

import argparse
import json
import os
import time
from pathlib import Path


PERMITIDOS = ("orbital-web-lab", "orbital-jobs-lab")
ETIQUETA = "orbital.lab"
PARADA_SEGUNDOS = 10


def parte(dados, chave):
    valor = dados.get(chave, {})
    return valor if isinstance(valor, dict) else {}


def resumir(conteiner) -> dict:
    conteiner.reload()
    dados = conteiner.attrs
    estado = parte(dados, "State")
    config = parte(dados, "Config")
    labels = config.get("Labels") or {}
    health = parte(estado, "Health")
    return {
        "nome": conteiner.name,
        "estado": estado.get("Status", "desconhecido"),
        "saude": health.get("Status", "none"),
        "codigo_saida": estado.get("ExitCode"),
        "reinicios": dados.get("RestartCount", 0),
        "laboratorio": labels.get(ETIQUETA) == "true",
    }


def decidir(resumo: dict) -> str:
    if resumo["nome"] not in PERMITIDOS or not resumo["laboratorio"]:
        return "recusar"
    if resumo["estado"] == "exited":
        return "iniciar"
    if resumo["estado"] == "running" and resumo["saude"] == "unhealthy":
        return "reiniciar"
    if resumo["estado"] == "running" and resumo["saude"] == "starting":
        return "aguardar"
    if resumo["estado"] == "running" and resumo["saude"] in ("healthy", "none"):
        return "nenhuma"
    return "chamar"


def registrar(arquivo: Path, evento: dict) -> None:
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    with arquivo.open("a", encoding="utf-8") as destino:
        destino.write(json.dumps(evento, ensure_ascii=False) + "\n")
    arquivo.chmod(0o600)


def executar(conteiner, acao: str, confirmar: str,
             arquivo: Path, espera: int = 60) -> dict:
    antes = resumir(conteiner)
    if acao not in ("iniciar", "reiniciar") or decidir(antes) != acao:
        raise ValueError("ação não permitida para este contêiner")
    if confirmar != antes["nome"]:
        raise ValueError("confirmação precisa repetir o nome")
    registrar(arquivo, {"evento": "antes", **antes, "acao": acao})
    if acao == "iniciar":
        conteiner.start()
    else:
        conteiner.restart(timeout=PARADA_SEGUNDOS)
    limite = time.monotonic() + espera
    depois = resumir(conteiner)
    while time.monotonic() < limite:
        if depois["estado"] == "running" and depois["saude"] in ("healthy", "none"):
            break
        time.sleep(5)
        depois = resumir(conteiner)
    registrar(arquivo, {"evento": "depois", **depois})
    if depois["estado"] != "running" or depois["saude"] == "unhealthy":
        raise RuntimeError("contêiner não ficou saudável no prazo")
    return depois


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("nome", choices=PERMITIDOS)
    parser.add_argument("--executar", action="store_true")
    parser.add_argument("--confirmar")
    parser.add_argument("--registro", type=Path, default=Path("eventos.jsonl"))
    args = parser.parse_args(argv)
    try:
        import docker

        cliente = docker.from_env()
        conteiner = cliente.containers.get(args.nome)
        antes = resumir(conteiner)
        acao = decidir(antes)
        print({"antes": antes, "plano": acao})
        if args.executar:
            depois = executar(conteiner, acao, args.confirmar or "",
                              args.registro)
            print({"depois": depois})
    except (OSError, ValueError, RuntimeError) as erro:
        print(type(erro).__name__)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
