"""teste_local.py — Capítulo 14: Robô de portal web.

Prova o desenho sem portal de verdade: uma página falsa registra cada
ação de entrar e baixar de robo.py, com a senha mascarada no registro.
O download falso grava um CSV fictício na pasta temporária.

Saída esperada (capítulo 14):
    Arquivo: relatorio-última-semana-2026-12-21.csv
    abriu https://portal.example.com
    preencheu Usuário: paula
    preencheu Senha: ***
    clicou Entrar
    viu Relatórios
    escolheu Período: Última semana
    clicou Gerar relatório
    clicou Baixar CSV
"""

import tempfile
from datetime import date
from pathlib import Path

import robo


# Configuração fictícia do portal
CONFIG = {
    "url": "https://portal.example.com",
    "usuario": "paula",
    "senha": "senha-ficticia",
}


# Download falso: nome de CSV e conteúdo gravado de verdade
class DownloadFalso:
    suggested_filename = "relatorio.csv"

    def save_as(self, destino):
        Path(destino).write_text(
            "setor,total\nsuporte,3\n", encoding="utf-8")


# Espera do download, como no Playwright
class EsperaFalsa:
    value = DownloadFalso()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


# Elemento falso da página: registra a ação, mascara a senha
class ElementoFalso:
    def __init__(self, pagina, rotulo):
        self.pagina = pagina
        self.rotulo = rotulo

    def fill(self, valor):
        mostrado = "***" if self.rotulo == "Senha" else valor
        self.pagina.acoes.append(
            f"preencheu {self.rotulo}: {mostrado}")

    def select_option(self, label=None):
        self.pagina.acoes.append(f"escolheu {self.rotulo}: {label}")

    def click(self):
        self.pagina.acoes.append(f"clicou {self.rotulo}")

    def wait_for(self):
        self.pagina.acoes.append(f"viu {self.rotulo}")


# Página falsa com os métodos que robo.py usa
class PaginaFalsa:
    def __init__(self):
        self.acoes = []

    def goto(self, url):
        self.acoes.append(f"abriu {url}")

    def get_by_label(self, rotulo):
        return ElementoFalso(self, rotulo)

    def get_by_role(self, papel, name=None):
        return ElementoFalso(self, name)

    def expect_download(self):
        return EsperaFalsa()


def main() -> None:
    pagina = PaginaFalsa()

    with tempfile.TemporaryDirectory() as pasta:

        # Destino com período e data, como no capítulo
        destino = robo.destino_livre(
            Path(pasta), "Última semana", hoje=date(2026, 12, 21))
        assert destino.name == \
            "relatorio-última-semana-2026-12-21.csv"

        # Entrar e baixar de verdade, na página falsa
        robo.entrar(pagina, CONFIG)
        digest = robo.baixar(pagina, "Última semana", destino)

        # Arquivo baixado existe, tem conteúdo e hash
        assert destino.is_file() and destino.stat().st_size > 0
        assert len(digest) == 64

    # A senha de verdade não aparece no registro
    assert CONFIG["senha"] not in "\n".join(pagina.acoes)

    print(f"Arquivo: {destino.name}")
    for acao in pagina.acoes:
        print(acao)


if __name__ == "__main__":
    main()
