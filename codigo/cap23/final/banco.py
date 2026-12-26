# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-23.md:90,101,136,163,185 e prosa adjacente.
# Revisão semântica humana pendente.

import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal


Resultado = Literal["ok", "falha"]
MAX_LINHAS = 100
MAX_DETALHE = 200
MAX_AUTOMACAO = 80
PADROES = (
    (r"(?i)\b(password|senha|token|secret|api[_-]?key)\s*[:=]\s*\S+",
     r"\1=[SEGREDO]"),
    (r"(?i)\bBearer\s+\S+", "Bearer [SEGREDO]"),
    (r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]"),
    (r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "[IP]"),
)


def mascarar(texto: str) -> str:
    for padrao, troca in PADROES:
        texto = re.sub(padrao, troca, texto)
    return texto[:MAX_DETALHE]


def conectar(caminho: Path) -> sqlite3.Connection:
    if caminho.is_symlink():
        raise ValueError("banco não pode ser link simbólico")
    con = sqlite3.connect(caminho)
    caminho.chmod(0o600)
    criar_tabela(con)
    return con


def criar_tabela(con: sqlite3.Connection) -> None:
    con.execute(
        "CREATE TABLE IF NOT EXISTS execucoes ("
        "id INTEGER PRIMARY KEY, "
        "automacao TEXT NOT NULL, "
        "resultado TEXT NOT NULL "
        "CHECK (resultado IN ('ok', 'falha')), "
        "detalhe TEXT NOT NULL, "
        "quando TEXT NOT NULL)"
    )
    con.commit()


def gravar(con: sqlite3.Connection, automacao: str, resultado: str,
           detalhe: str, momento: datetime | None = None) -> int:
    nome = automacao.strip()
    if not nome or len(nome) > MAX_AUTOMACAO:
        raise ValueError("nome de automação inválido")
    if resultado not in ("ok", "falha"):
        raise ValueError("resultado fora da lista")
    quando = momento or datetime.now(timezone.utc)
    if quando.tzinfo is None:
        raise ValueError("momento precisa ter fuso")
    cur = con.execute(
        "INSERT INTO execucoes "
        "(automacao, resultado, detalhe, quando) VALUES (?, ?, ?, ?)",
        (nome, resultado, mascarar(detalhe), quando.isoformat()),
    )
    con.commit()
    return int(cur.lastrowid)


def listar(con: sqlite3.Connection, limite: int = 20,
           resultado: str | None = None,
           automacao: str | None = None) -> list[dict]:
    if not 1 <= limite <= MAX_LINHAS:
        raise ValueError("limite fora de 1 a 100")
    if resultado is not None and resultado not in ("ok", "falha"):
        raise ValueError("resultado fora da lista")
    condicoes = []
    valores = []
    if resultado is not None:
        condicoes.append("resultado = ?")
        valores.append(resultado)
    if automacao is not None:
        if len(automacao) > MAX_AUTOMACAO:
            raise ValueError("automação acima do teto")
        condicoes.append("automacao = ?")
        valores.append(automacao)
    where = " WHERE " + " AND ".join(condicoes) if condicoes else ""
    linhas = con.execute(
        "SELECT id, automacao, resultado, detalhe, quando "
        "FROM execucoes" + where + " ORDER BY id DESC LIMIT ?",
        (*valores, limite),
    ).fetchall()
    colunas = ("id", "automacao", "resultado", "detalhe", "quando")
    return [dict(zip(colunas, linha)) for linha in linhas]


def resumo(con: sqlite3.Connection) -> dict:
    contagem = {"ok": 0, "falha": 0}
    for resultado, total in con.execute(
            "SELECT resultado, COUNT(*) FROM execucoes GROUP BY resultado"):
        contagem[resultado] = total
    contagem["total"] = contagem["ok"] + contagem["falha"]
    return contagem


def main(argv=None) -> int:
    import argparse
    import json

    parser = argparse.ArgumentParser()
    parser.add_argument("banco", type=Path)
    parser.add_argument("--automacao", default="exemplo")
    parser.add_argument("--resultado", choices=("ok", "falha"), default="ok")
    parser.add_argument("--detalhe", default="execução de laboratório")
    args = parser.parse_args(argv)
    con = conectar(args.banco)
    try:
        gravar(con, args.automacao, args.resultado, args.detalhe)
        print(json.dumps(resumo(con), ensure_ascii=False))
    except (sqlite3.Error, ValueError) as erro:
        print(type(erro).__name__)
        return 1
    finally:
        con.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
