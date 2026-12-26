# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-13.md:505-513.

import argparse
import json
import os
import time
from pathlib import Path


def processar(estado: dict, servico: str, novo: str, agora: float,
              enviar) -> tuple[dict, bool]:
    anterior = estado.get(servico)
    if anterior is None:
        registro = {
            "estado": novo, "desde": agora, "lembrete_enviado": False,
        }
        if novo != "no ar":
            enviar(f"{servico}: fora")
            return {**estado, servico: registro}, True
        return {**estado, servico: registro}, False
    if anterior["estado"] != novo:
        registro = {
            "estado": novo, "desde": agora, "lembrete_enviado": False,
        }
        enviar(f"{servico}: {anterior['estado']} -> {novo}")
        return {**estado, servico: registro}, True
    fora_ha_hora = (
        novo != "no ar"
        and agora - anterior["desde"] >= 3600
        and not anterior["lembrete_enviado"]
    )
    if fora_ha_hora:
        enviar(f"{servico}: continua fora há pelo menos uma hora")
        anterior = {**anterior, "lembrete_enviado": True}
        return {**estado, servico: anterior}, True
    return estado, False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("servico")
    parser.add_argument("estado", choices=("no ar", "fora"))
    parser.add_argument("--arquivo", type=Path, default=Path("estado-alertas.json"))
    args = parser.parse_args(argv)
    try:
        dados = json.loads(args.arquivo.read_text(encoding="utf-8")) \
            if args.arquivo.exists() else {}
        if not isinstance(dados, dict):
            raise ValueError("estado inválido")
        novos, avisou = processar(
            dados, args.servico, args.estado, time.time(), print)
        args.arquivo.parent.mkdir(parents=True, exist_ok=True)
        temporario = args.arquivo.with_name(args.arquivo.name + ".tmp")
        temporario.write_text(
            json.dumps(novos, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        temporario.chmod(0o600)
        os.replace(temporario, args.arquivo)
    except (OSError, ValueError) as erro:
        print(type(erro).__name__)
        return 1
    if not avisou:
        print("Sem novo aviso.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
