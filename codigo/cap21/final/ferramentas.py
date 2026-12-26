# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-21.md:70,93,125 e prosa adjacente.
# Revisão semântica humana pendente.

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Servico = Literal["portal", "vpn", "fila"]
PERMITIDAS = ("consultar_estado", "ler_logs", "propor_correcao")
MAX_LOGS = 20
MAX_MOTIVO = 200
PADROES = (
    (r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]"),
    (r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "[IP]"),
    (r"(?i)\b(token|senha|password|secret)\s*[:=]\s*\S+",
     r"\1=[SEGREDO]"),
    (r"(?i)(/home/)[^/\s]+", r"\1[USUARIO]"),
)


class ArgsEstado(BaseModel):
    model_config = ConfigDict(extra="forbid")
    servico: Servico


class ArgsLogs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    servico: Servico
    limite: int = Field(default=5, ge=1, le=MAX_LOGS)


class ArgsProposta(BaseModel):
    model_config = ConfigDict(extra="forbid")
    servico: Servico
    acao: Literal["reiniciar"]
    motivo: str = Field(min_length=5, max_length=MAX_MOTIVO)


def mascarar(texto: str) -> str:
    for padrao, troca in PADROES:
        texto = re.sub(padrao, troca, texto)
    return texto[:1000]


def carregar_lab(caminho: Path) -> dict:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if not isinstance(dados, dict) or set(dados) != {"servicos"}:
        raise ValueError("laboratório fora do formato")
    servicos = dados["servicos"]
    if not isinstance(servicos, dict) or set(servicos) - {"portal", "vpn", "fila"}:
        raise ValueError("serviço fora da lista fechada")
    for nome, item in servicos.items():
        if (not isinstance(item, dict)
                or not isinstance(item.get("logs", []), list)):
            raise ValueError(f"serviço inválido: {nome}")
    return dados


def auditar(caminho: Path, evento: str, dados: dict) -> None:
    registro = {
        "quando": datetime.now(timezone.utc).isoformat(),
        "evento": evento,
        "dados": dados,
    }
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("a", encoding="utf-8") as arquivo:
        arquivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
    caminho.chmod(0o600)


def executar_ferramenta(nome: str, argumentos: dict, lab: dict,
                        propostas: dict) -> str:
    if nome not in PERMITIDAS or not isinstance(argumentos, dict):
        raise ValueError("ferramenta não permitida")
    if nome == "consultar_estado":
        pedido = ArgsEstado.model_validate(argumentos)
        item = lab["servicos"].get(pedido.servico)
        if item is None:
            raise ValueError("serviço não encontrado")
        retorno = {
            "servico": pedido.servico,
            "estado": item.get("estado", "desconhecido"),
            "saude": item.get("saude", "desconhecida"),
        }
    elif nome == "ler_logs":
        pedido = ArgsLogs.model_validate(argumentos)
        item = lab["servicos"].get(pedido.servico)
        if item is None:
            raise ValueError("serviço não encontrado")
        logs = item.get("logs", [])
        retorno = {
            "servico": pedido.servico,
            "logs": [mascarar(str(linha)) for linha in logs[-pedido.limite:]],
        }
    else:
        pedido = ArgsProposta.model_validate(argumentos)
        if pedido.servico not in lab["servicos"]:
            raise ValueError("serviço não encontrado")
        codigo = f"P{len(propostas) + 1}"
        propostas[codigo] = {
            "servico": pedido.servico,
            "acao": pedido.acao,
            "motivo": mascarar(pedido.motivo),
            "estado": "pendente",
        }
        retorno = {"proposta": codigo, "estado": "pendente"}
    return json.dumps(retorno, ensure_ascii=False)


def aprovar(codigo: str, texto: str, propostas: dict,
            lab_path: Path, auditoria: Path) -> dict:
    proposta = propostas.get(codigo)
    if not proposta or proposta["estado"] != "pendente":
        raise ValueError("proposta inexistente ou já encerrada")
    esperada = (
        f"APROVAR {codigo} {proposta['servico']} {proposta['acao']}")
    if texto.strip() != esperada:
        auditar(auditoria, "aprovacao_negada", {"proposta": codigo})
        raise ValueError("aprovação não confere")
    lab = carregar_lab(lab_path)
    alvo = lab["servicos"].get(proposta["servico"])
    if alvo is None:
        raise ValueError("serviço não encontrado")
    antes = {"estado": alvo.get("estado"), "saude": alvo.get("saude")}
    alvo["estado"] = "running"
    alvo["saude"] = "healthy"
    lab_path.write_text(json.dumps(lab, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    lab_path.chmod(0o600)
    proposta["estado"] = "aplicada"
    auditar(auditoria, "aprovacao", {
        "proposta": codigo, "antes": antes,
        "depois": {"estado": "running", "saude": "healthy"},
    })
    return proposta
