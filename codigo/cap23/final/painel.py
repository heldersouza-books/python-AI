# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-23.md:204,229,253 e prosa adjacente.
# Revisão semântica humana pendente.

import html
import os
import secrets
from typing import Annotated, Literal
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials

if __package__:
    from . import banco
else:
    import banco


seguranca = HTTPBasic(auto_error=False)


def criar_app() -> FastAPI:
    caminho = os.environ.get("PAINEL_BANCO", "")
    usuario = os.environ.get("PAINEL_USUARIO", "")
    senha = os.environ.get("PAINEL_SENHA", "")
    if not caminho or not usuario or not senha:
        raise RuntimeError(
            "PAINEL_BANCO, PAINEL_USUARIO e PAINEL_SENHA são obrigatórios")
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    def autenticar(
        cred: Annotated[HTTPBasicCredentials | None, Depends(seguranca)]
    ) -> str:
        user_ok = bool(cred) and secrets.compare_digest(
            cred.username, usuario)
        senha_ok = bool(cred) and secrets.compare_digest(
            cred.password, senha)
        if not (user_ok and senha_ok):
            raise HTTPException(
                status_code=401, detail="credenciais inválidas",
                headers={"WWW-Authenticate": "Basic"})
        return cred.username

    Usuario = Annotated[str, Depends(autenticar)]

    @app.get("/api/execucoes")
    def api_execucoes(
        _usuario: Usuario,
        limite: Annotated[int, Query(ge=1, le=banco.MAX_LINHAS)] = 20,
        resultado: Literal["ok", "falha"] | None = None,
        automacao: Annotated[str | None, Query(max_length=80)] = None,
    ):
        con = banco.conectar(Path(caminho))
        try:
            return banco.listar(con, limite, resultado, automacao)
        finally:
            con.close()

    @app.get("/api/resumo")
    def api_resumo(_usuario: Usuario):
        con = banco.conectar(Path(caminho))
        try:
            return banco.resumo(con)
        finally:
            con.close()

    @app.get("/", response_class=HTMLResponse)
    def pagina(_usuario: Usuario):
        con = banco.conectar(Path(caminho))
        try:
            linhas = banco.listar(con, 20)
        finally:
            con.close()
        itens = "".join(
            "<li>{} · {} · {} · {}</li>".format(
                *(html.escape(str(linha[campo])) for campo in (
                    "quando", "automacao", "resultado", "detalhe"))
            )
            for linha in linhas
        )
        return "<!doctype html><meta charset='utf-8'><ul>" + itens + "</ul>"

    return app


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(criar_app(), host="127.0.0.1", port=8000)
