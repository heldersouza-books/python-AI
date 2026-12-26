# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-25.md:363,388,407 e prosa adjacente.
# Revisão semântica humana pendente.

import json
import os
import shutil
from pathlib import Path

if __package__:
    from . import nucleo
else:
    import nucleo


def frases(codigo: str, proposta: dict) -> tuple[str, str]:
    aprovar = (
        f"APROVAR {codigo} {proposta['servico']} {proposta['acao']}")
    recusar = f"RECUSAR {codigo} {proposta['servico']}"
    return aprovar, recusar


def decidir(pasta: Path, codigo: str, frase: str) -> dict:
    arquivo = pasta / "propostas.json"
    propostas = nucleo.carregar_json(arquivo, {})
    proposta = propostas.get(codigo)
    if not proposta or proposta.get("estado") != "pendente":
        raise ValueError("proposta inexistente ou já decidida")
    aprovar, recusar = frases(codigo, proposta)
    if frase.strip() == recusar:
        proposta["estado"] = "recusada"
        nucleo.salvar_json(arquivo, propostas)
        return {"estado": "recusada", "codigo": codigo}
    if frase.strip() != aprovar:
        raise ValueError("frase de decisão não confere")
    if proposta.get("acao") != "reiniciar":
        raise ValueError("proposta sem ação aprovável")

    lab_path = pasta / "estado-lab.json"
    lab = nucleo.carregar_lab(lab_path)
    servico = proposta["servico"]
    if servico not in lab["servicos"]:
        raise ValueError("serviço não encontrado no laboratório")
    copia = pasta / f"estado-lab-{codigo}.bak"
    if copia.exists():
        raise FileExistsError("cópia anterior já existe")
    shutil.copyfile(lab_path, copia)
    copia.chmod(0o600)

    lab["servicos"][servico]["estado"] = "rodando"
    lab["servicos"][servico]["saude"] = "healthy"
    temporario = lab_path.with_name(lab_path.name + ".tmp")
    temporario.write_text(
        json.dumps(lab, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    temporario.chmod(0o600)
    os.replace(temporario, lab_path)

    conferido = nucleo.carregar_lab(lab_path)["servicos"][servico]
    if (conferido["estado"] != "rodando"
            or conferido["saude"] != "healthy"):
        shutil.copyfile(copia, lab_path)
        lab_path.chmod(0o600)
        raise RuntimeError("não conferiu, voltou atrás")

    proposta["estado"] = "aplicada"
    nucleo.salvar_json(arquivo, propostas)
    return {"estado": "aplicada", "codigo": codigo}
