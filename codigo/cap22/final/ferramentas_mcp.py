# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fonte: capitulos/cap-22.md:82-112 e prosa adjacente.
# Revisão semântica humana pendente.

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Servico = Literal["portal", "vpn", "fila"]
PERMITIDAS = ("consultar_estado", "ler_logs")
MAX_LOGS = 20
MAX_LINHA = 500


class ArgsLogs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    servico: Servico
    limite: int = Field(default=5, ge=1, le=MAX_LOGS)


class SaidaEstado(BaseModel):
    servico: Servico
    estado: str
    saude: str


class SaidaLogs(BaseModel):
    servico: Servico
    linhas: list[str]


def mascarar(texto: str) -> str:
    substituicoes = (
        (r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]"),
        (r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "[IP]"),
        (r"(?i)\b(token|senha|password|secret)\s*[:=]\s*\S+",
         r"\1=[SEGREDO]"),
        (r"(?i)(/home/)[^/\s]+", r"\1[USUARIO]"),
    )
    for padrao, troca in substituicoes:
        texto = re.sub(padrao, troca, texto)
    return texto[:MAX_LINHA]


def carregar_lab(caminho: Path) -> dict:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    servicos = dados.get("servicos") if isinstance(dados, dict) else None
    if not isinstance(servicos, dict) or set(servicos) - {"portal", "vpn", "fila"}:
        raise ValueError("laboratório fora da lista fechada")
    return dados


def consultar_estado(lab: dict, servico: Servico) -> SaidaEstado:
    item = lab["servicos"].get(servico)
    if item is None:
        raise ValueError("serviço não encontrado")
    return SaidaEstado(
        servico=servico,
        estado=str(item.get("estado", "desconhecido")),
        saude=str(item.get("saude", "desconhecida")),
    )


def ler_logs(lab: dict, servico: Servico, limite: int = 5) -> SaidaLogs:
    pedido = ArgsLogs(servico=servico, limite=limite)
    item = lab["servicos"].get(pedido.servico)
    if item is None:
        raise ValueError("serviço não encontrado")
    linhas = item.get("logs", [])
    return SaidaLogs(
        servico=pedido.servico,
        linhas=[mascarar(str(linha)) for linha in linhas[-pedido.limite:]],
    )


def auditar(caminho: Path, ferramenta: str, parametros: dict) -> None:
    if ferramenta not in PERMITIDAS:
        raise ValueError("ferramenta não permitida")
    evento = {
        "quando": datetime.now(timezone.utc).isoformat(),
        "ferramenta": ferramenta,
        "parametros": parametros,
    }
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("a", encoding="utf-8") as arquivo:
        arquivo.write(json.dumps(evento, ensure_ascii=False) + "\n")
    caminho.chmod(0o600)
