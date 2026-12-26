# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-14.md:74,105,140,178,205,233,268 e prosa adjacente.
# Revisão semântica humana pendente.

import argparse
import hashlib
import os
from datetime import date
from pathlib import Path
from urllib.parse import urlparse


OBRIGATORIAS = ("PORTAL_URL", "PORTAL_USUARIO", "PORTAL_SENHA")
PERIODOS = ("Última semana", "Último mês")


def validar_url(url: str) -> str:
    partes = urlparse(url)
    if partes.scheme != "https" or not partes.hostname:
        raise ValueError("portal precisa de https e servidor")
    if partes.username or partes.password:
        raise ValueError("segredo no endereço")
    return url


def ler_config(ambiente) -> dict:
    faltando = [nome for nome in OBRIGATORIAS if not ambiente.get(nome)]
    if faltando:
        raise ValueError("faltam variáveis: " + ", ".join(faltando))
    return {
        "url": validar_url(ambiente["PORTAL_URL"]),
        "usuario": ambiente["PORTAL_USUARIO"],
        "senha": ambiente["PORTAL_SENHA"],
    }


def destino_livre(pasta: Path, periodo: str, hoje=None) -> Path:
    if periodo not in PERIODOS:
        raise ValueError("período desconhecido")
    if not pasta.is_dir():
        raise ValueError("pasta de destino não existe")
    dia = (hoje or date.today()).isoformat()
    rotulo = periodo.lower().replace(" ", "-")
    destino = pasta / f"relatorio-{rotulo}-{dia}.csv"
    if destino.exists():
        raise ValueError("relatório já existe")
    return destino


def entrar(pagina, config: dict) -> None:
    pagina.goto(config["url"])
    pagina.get_by_label("Usuário").fill(config["usuario"])
    pagina.get_by_label("Senha").fill(config["senha"])
    pagina.get_by_role("button", name="Entrar").click()
    pagina.get_by_role("heading", name="Relatórios").wait_for()


def baixar(pagina, periodo: str, destino: Path) -> str:
    if periodo not in PERIODOS:
        raise ValueError("período desconhecido")
    pagina.get_by_label("Período").select_option(label=periodo)
    pagina.get_by_role("button", name="Gerar relatório").click()
    with pagina.expect_download() as espera:
        pagina.get_by_role("link", name="Baixar CSV").click()
    download = espera.value
    if not download.suggested_filename.lower().endswith(".csv"):
        raise ValueError("download não é CSV")
    download.save_as(str(destino))
    if not destino.is_file() or destino.stat().st_size == 0:
        raise OSError("CSV baixado vazio ou ausente")
    digest = hashlib.sha256(destino.read_bytes()).hexdigest()
    return digest


def rodar(config: dict, periodo: str, pasta: Path,
          visivel: bool = True) -> tuple[Path, str]:
    destino = destino_livre(pasta, periodo)
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        navegador = playwright.chromium.launch(headless=not visivel)
        try:
            pagina = navegador.new_page()
            entrar(pagina, config)
            digest = baixar(pagina, periodo, destino)
            return destino, digest
        finally:
            navegador.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("periodo", choices=PERIODOS)
    parser.add_argument("--pasta", type=Path, default=Path("relatorios"))
    parser.add_argument("--sem-janela", action="store_true")
    args = parser.parse_args(argv)
    try:
        destino, digest = rodar(
            ler_config(os.environ), args.periodo, args.pasta,
            visivel=not args.sem_janela)
    except ValueError as erro:
        print(str(erro))
        return 2
    except OSError as erro:
        print(type(erro).__name__)
        return 1
    print(f"{destino.name} SHA-256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
