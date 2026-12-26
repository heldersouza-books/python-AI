# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-25.md:128,177,199,216,255,324 e prosa adjacente.
# Revisão semântica humana pendente.

import hashlib
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Servico = Literal["portal", "vpn", "fila"]
Acao = Literal["reiniciar", "nenhuma"]
Evidencia = Literal["estado", "saude", "logs"]
MAX_LOGS = 10
MAX_INCIDENTES = 3
MAX_RESUMO = 200
MASCARAS = (
    (r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]"),
    (r"(?i)\b(password|senha|token|secret|api[_-]?key)\s*[:=]\s*\S+",
     r"\1=[SEGREDO]"),
    (r"(?i)\bBearer\s+\S+", "Bearer [SEGREDO]"),
    (r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "[IP]"),
    (r"(?i)(/home/)[^/\s]+", r"\1[USUARIO]"),
    (r"\b[A-Za-z0-9+/=_-]{40,}\b", "[SEGREDO]"),
)


class Diagnostico(BaseModel):
    model_config = ConfigDict(extra="forbid")
    servico: Servico
    acao: Acao
    confianca: float = Field(ge=0, le=1)
    resumo: str = Field(min_length=5, max_length=MAX_RESUMO)
    evidencias: list[Evidencia] = Field(max_length=3)


def mascarar(texto: str) -> str:
    for padrao, troca in MASCARAS:
        texto = re.sub(padrao, troca, texto)
    return texto[:1000]


def carregar_lab(caminho: Path) -> dict:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if not isinstance(dados, dict) or set(dados) != {"servicos"}:
        raise ValueError("laboratório fora do formato")
    servicos = dados["servicos"]
    permitidos = {"portal", "vpn", "fila"}
    if not isinstance(servicos, dict) or set(servicos) - permitidos:
        raise ValueError("serviço fora da lista fechada")
    for nome, item in servicos.items():
        if not isinstance(item, dict):
            raise ValueError(f"serviço inválido: {nome}")
        if item.get("estado") not in ("rodando", "parado"):
            raise ValueError(f"estado inválido: {nome}")
        if item.get("saude") not in ("healthy", "unhealthy", "none"):
            raise ValueError(f"saúde inválida: {nome}")
        if not isinstance(item.get("logs", []), list):
            raise ValueError(f"logs inválidos: {nome}")
    return dados


def id_incidente(servico: str, estado: str, saude: str,
                 logs: list[str]) -> str:
    base = json.dumps(
        [servico, estado, saude, logs[-1] if logs else ""],
        ensure_ascii=False, separators=(",", ":"))
    resumo = hashlib.sha256(base.encode("utf-8")).hexdigest()
    return "INC-" + resumo[:10]


def coletar_incidentes(lab: dict) -> list[dict]:
    incidentes = []
    for servico, dados in sorted(lab["servicos"].items()):
        estado = dados["estado"]
        saude = dados["saude"]
        if estado == "rodando" and saude != "unhealthy":
            continue
        logs = [
            mascarar(str(linha))
            for linha in (dados.get("logs") or [])[-MAX_LOGS:]
        ]
        codigo = id_incidente(servico, estado, saude, logs)
        incidentes.append({
            "codigo": codigo,
            "servico": servico,
            "estado": estado,
            "saude": saude,
            "logs": logs,
            "evidencias": ["estado", "saude"] + (["logs"] if logs else []),
        })
        if len(incidentes) >= MAX_INCIDENTES:
            break
    return incidentes


def conectar(caminho: Path) -> sqlite3.Connection:
    if caminho.is_symlink():
        raise ValueError("banco não pode ser link simbólico")
    con = sqlite3.connect(caminho)
    caminho.chmod(0o600)
    con.execute(
        "CREATE TABLE IF NOT EXISTS central ("
        "id INTEGER PRIMARY KEY, codigo TEXT NOT NULL, "
        "servico TEXT NOT NULL, resultado TEXT NOT NULL "
        "CHECK (resultado IN ('pendente', 'ok', 'falha', 'recusado')), "
        "detalhe TEXT NOT NULL, quando TEXT NOT NULL)"
    )
    con.commit()
    return con


def registrar(con: sqlite3.Connection, codigo: str, servico: str,
              resultado: str, detalhe: str) -> None:
    if resultado not in ("pendente", "ok", "falha", "recusado"):
        raise ValueError("resultado inválido")
    con.execute(
        "INSERT INTO central "
        "(codigo, servico, resultado, detalhe, quando) "
        "VALUES (?, ?, ?, ?, ?)",
        (codigo, servico, resultado, mascarar(detalhe)[:MAX_RESUMO],
         datetime.now(timezone.utc).isoformat()),
    )
    con.commit()


def resumo(con: sqlite3.Connection) -> dict:
    contagem = {
        "ok": 0, "falha": 0, "pendente": 0, "recusado": 0,
    }
    for resultado, total in con.execute(
            "SELECT resultado, COUNT(*) FROM central GROUP BY resultado"):
        contagem[resultado] = total
    contagem["total"] = sum(contagem.values())
    return contagem


def carregar_json(caminho: Path, padrao):
    if not caminho.exists():
        return padrao
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    return dados


def salvar_json(caminho: Path, dados) -> None:
    temporario = caminho.with_name(caminho.name + ".tmp")
    temporario.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    temporario.chmod(0o600)
    os.replace(temporario, caminho)
