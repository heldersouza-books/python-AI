"""teste_local.py — Capítulo 17: Automação de contêineres.

Prova o desenho sem contêiner nenhum: contêineres falsos — um parado,
um doente e um com nome certo mas sem etiqueta. Resumo, decisão e
execução com confirmação são os de conteineres.py, com o registro em
pasta temporária.

Saída esperada (capítulo 17):
    plano: iniciar
    depois: running healthy
    doente: reiniciar healthy
    sem etiqueta: recusar []
"""

import tempfile
from pathlib import Path

import conteineres


# Contêiner falso com estado, saúde e etiqueta de laboratório
class ConteinerFalso:
    def __init__(self, nome, estado, saude, laboratorio=True):
        self.name = nome
        self.estado = estado
        self.saude = saude
        self.laboratorio = laboratorio
        self.acoes = []

    @property
    def attrs(self):
        labels = {"orbital.lab": "true"} if self.laboratorio else {}
        return {
            "State": {
                "Status": self.estado,
                "Health": {"Status": self.saude},
                "ExitCode": 0,
            },
            "Config": {"Labels": labels},
            "RestartCount": 0,
        }

    def reload(self):
        pass

    def start(self):
        self.acoes.append("start")
        self.estado = "running"
        self.saude = "healthy"

    def restart(self, timeout=None):
        assert timeout == conteineres.PARADA_SEGUNDOS
        self.acoes.append("restart")
        self.estado = "running"
        self.saude = "healthy"


def main() -> None:
    with tempfile.TemporaryDirectory() as pasta:
        registro = Path(pasta) / "eventos.jsonl"

        # Parado: plano de iniciar e estado final saudável
        parado = ConteinerFalso(
            "orbital-web-lab", "exited", "none")
        plano = conteineres.decidir(conteineres.resumir(parado))
        print("plano:", plano)
        depois = conteineres.executar(
            parado, plano, "orbital-web-lab", registro, espera=0)
        assert parado.acoes == ["start"]
        print("depois:", depois["estado"], depois["saude"])

        # Doente: reinício com calma e saúde de volta
        doente = ConteinerFalso(
            "orbital-jobs-lab", "running", "unhealthy")
        acao = conteineres.decidir(conteineres.resumir(doente))
        depois_doente = conteineres.executar(
            doente, acao, "orbital-jobs-lab", registro, espera=0)
        assert doente.acoes == ["restart"]
        print("doente:", acao, depois_doente["saude"])

        # Nome certo sem etiqueta: recusa, sem tocar em nada
        sem_etiqueta = ConteinerFalso(
            "orbital-web-lab", "exited", "none", laboratorio=False)
        decisao = conteineres.decidir(
            conteineres.resumir(sem_etiqueta))
        try:
            conteineres.executar(
                sem_etiqueta, "iniciar", "orbital-web-lab",
                registro, espera=0)
        except ValueError:
            pass
        else:
            raise AssertionError("sem etiqueta devia recusar")
        assert sem_etiqueta.acoes == []
        print("sem etiqueta:", decisao, sem_etiqueta.acoes)

        # Registro do antes e do depois, só do dono
        linhas = registro.read_text(encoding="utf-8").splitlines()
        assert len(linhas) == 4, linhas
        assert registro.stat().st_mode & 0o777 == 0o600


if __name__ == "__main__":
    main()
