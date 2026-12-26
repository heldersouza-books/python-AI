# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-24.md:81-99,105,135.
# Revisão semântica humana pendente.

from collections import namedtuple
from unittest.mock import Mock

import pytest

from codigo.cap24.final import autoops_saude as saude


Uso = namedtuple("Uso", "total used free")


@pytest.mark.parametrize(
    "livre,limite,esperado",
    [
        (9, 10, "falha"),
        (10, 10, "ok"),
        (50, 10, "ok"),
        (0, 1, "falha"),
        (100, 99, "ok"),
    ],
)
def test_classificar(livre, limite, esperado):
    assert saude.classificar(livre, limite) == esperado


@pytest.mark.parametrize(
    "livre,limite",
    [(-1, 10), (101, 10), (50, 0), (50, 100)],
)
def test_classificar_recusa_faixas_invalidas(livre, limite):
    with pytest.raises(ValueError):
        saude.classificar(livre, limite)


def test_relatorio_com_mock(tmp_path):
    medir = Mock(return_value=Uso(total=100, used=75, free=25))
    dados = saude.relatorio(tmp_path, limite=10, uso_disco=medir)
    assert dados["livre_percentual"] == 25.0
    assert dados["resultado"] == "ok"
    medir.assert_called_once_with(tmp_path)
    assert (tmp_path / "saude.json").is_file()


def test_relatorio_classifica_abaixo_do_limite(tmp_path):
    dados = saude.relatorio(
        tmp_path, limite=10,
        uso_disco=lambda _pasta: Uso(total=100, used=95, free=5))
    assert dados["livre_percentual"] == 5.0
    assert dados["resultado"] == "falha"
