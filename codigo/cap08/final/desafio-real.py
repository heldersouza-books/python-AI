# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-08.md:523-531.

import argparse
import csv
import json
from pathlib import Path

import yaml


def ler_config(caminho: Path) -> dict:
    dados = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    if not isinstance(dados, dict):
        raise ValueError("configuração inválida")
    return dados


def validar(linha: dict, config: dict, vistos: set[str]) -> list[str]:
    problemas = []
    nome = (linha.get("nome") or "").strip()
    email = (linha.get("email") or "").strip().lower()
    departamento = (linha.get("departamento") or "").strip()
    cargo = (linha.get("cargo") or "").strip()
    if not nome:
        problemas.append("nome vazio")
    if email.count("@") != 1:
        problemas.append("e-mail sem @ válido")
    else:
        usuario, dominio = email.split("@")
        if not usuario:
            problemas.append("e-mail sem usuário")
        if dominio not in config.get("dominios", []):
            problemas.append("domínio não permitido")
    if departamento not in config.get("departamentos", []):
        problemas.append("departamento inválido")
    if email and email in vistos:
        problemas.append("e-mail duplicado")
    if email:
        vistos.add(email)
    if not cargo:
        problemas.append("cargo vazio")
    return problemas


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("config.yaml"))
    parser.add_argument("--entrada", type=Path, default=Path("usuarios-cargo.csv"))
    parser.add_argument("--saida", type=Path, default=Path("relatorio.json"))
    args = parser.parse_args(argv)
    try:
        config = ler_config(args.config)
        validos, com_problema, vistos = [], [], set()
        with args.entrada.open(newline="", encoding="utf-8") as arquivo:
            leitor = csv.DictReader(arquivo)
            if not {"nome", "email", "departamento", "cargo"}.issubset(
                    leitor.fieldnames or []):
                raise ValueError("colunas obrigatórias ausentes")
            for numero, linha in enumerate(leitor, 2):
                problemas = validar(linha, config, vistos)
                if problemas:
                    com_problema.append(
                        {"linha": numero, "problemas": problemas})
                else:
                    validos.append(linha)
        args.saida.write_text(
            json.dumps(
                {"validos": validos, "com_problema": com_problema},
                ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    except (OSError, ValueError, yaml.YAMLError) as erro:
        print(type(erro).__name__)
        return 1
    print("Válidos:", len(validos))
    print("Com problema:", len(com_problema))
    for item in com_problema:
        print("Linha", item["linha"], "-", "; ".join(item["problemas"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
