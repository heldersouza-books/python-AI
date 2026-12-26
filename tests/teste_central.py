# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-25.md:515 e 563-610, apendice-g.md:56.
# Revisão semântica humana pendente. Casos cobrem as recusas descritas;
# o manuscrito não fornece os 63 casos individuais anunciados.

import json
from pathlib import Path

import pytest

from codigo.cap25.final import avisos, central, nucleo


def preparar(pasta: Path):
    lab = {
        "servicos": {
            "portal": {
                "estado": "rodando", "saude": "unhealthy",
                "logs": ["falha senha=secreta ana@example.com"],
            },
            "vpn": {
                "estado": "rodando", "saude": "healthy", "logs": [],
            },
            "fila": {
                "estado": "parado", "saude": "none", "logs": ["parou"],
            },
        },
    }
    (pasta / "estado-lab.json").write_text(
        json.dumps(lab), encoding="utf-8")
    return lab


def diagnostico_falso(incidente):
    return nucleo.Diagnostico(
        servico=incidente["servico"],
        acao="reiniciar",
        confianca=0.92,
        resumo="serviço do laboratório precisa de revisão",
        evidencias=incidente["evidencias"],
    )


def test_lab_rejeita_servico_fora_da_lista(tmp_path):
    caminho = tmp_path / "estado-lab.json"
    caminho.write_text(json.dumps({"servicos": {"prod": {}}}))
    with pytest.raises(ValueError):
        nucleo.carregar_lab(caminho)


def test_incidente_tem_codigo_estavel_e_log_mascarado(tmp_path):
    lab = preparar(tmp_path)
    incidentes = nucleo.coletar_incidentes(lab)
    repetidos = nucleo.coletar_incidentes(lab)
    assert [item["codigo"] for item in incidentes] == [
        item["codigo"] for item in repetidos]
    portal = next(item for item in incidentes if item["servico"] == "portal")
    assert "secreta" not in json.dumps(portal)
    assert "ana@example.com" not in json.dumps(portal)


def test_pausa_e_trava_impedem_rodada(tmp_path):
    preparar(tmp_path)
    (tmp_path / central.PAUSA).touch()
    assert central.rodada(tmp_path, diagnostico_falso)["estado"] == "pausada"
    (tmp_path / central.PAUSA).unlink()
    (tmp_path / central.TRAVA).touch()
    assert central.rodada(tmp_path, diagnostico_falso)["estado"] == "ocupada"


def test_rodada_cria_propostas_sem_repetir_aviso(tmp_path):
    preparar(tmp_path)
    primeiro = central.rodada(tmp_path, diagnostico_falso)
    assert primeiro["estado"] == "pendente"
    assert primeiro["novas_propostas"] == 2
    avisos_antes = (tmp_path / "avisos-caixa.txt").read_text()
    segundo = central.rodada(tmp_path, diagnostico_falso)
    avisos_depois = (tmp_path / "avisos-caixa.txt").read_text()
    assert segundo["novas_propostas"] == 0
    assert avisos_depois == avisos_antes


def test_decisao_errada_nao_aplica_e_frase_exata_aplica(tmp_path):
    lab = preparar(tmp_path)
    central.rodada(tmp_path, diagnostico_falso)
    propostas = json.loads((tmp_path / "propostas.json").read_text())
    codigo = next(
        chave for chave, item in propostas.items()
        if item["servico"] == "portal")
    estado_antes = json.loads((tmp_path / "estado-lab.json").read_text())
    with pytest.raises(ValueError):
        central.executar_decisao(tmp_path, codigo, "sim")
    estado_erro = json.loads((tmp_path / "estado-lab.json").read_text())
    assert estado_erro == estado_antes
    frase = f"APROVAR {codigo} portal reiniciar"
    resultado = central.executar_decisao(tmp_path, codigo, frase)
    assert resultado["estado"] == "aplicada"
    estado_depois = json.loads((tmp_path / "estado-lab.json").read_text())
    assert estado_depois["servicos"]["portal"]["saude"] == "healthy"
    with pytest.raises(ValueError):
        central.executar_decisao(tmp_path, codigo, frase)


def test_aviso_falho_nao_marca_estado(tmp_path):
    arquivo = tmp_path / "avisos.json"
    def falhar(_texto):
        raise OSError("falha de transporte")
    with pytest.raises(OSError):
        avisos.notificar(arquivo, "INC-1", "aviso", falhar)
    assert not arquivo.exists()


def test_webhook_sem_https_e_recusado():
    with pytest.raises(ValueError):
        avisos.enviar_webhook("http://example.invalid", "texto")


def test_historico_mascara_dado_e_tem_contagem_estavel(tmp_path):
    con = nucleo.conectar(tmp_path / "historico.db")
    nucleo.registrar(
        con, "INC-1", "portal", "pendente",
        "segredo token=abc ana@example.com")
    resumo = nucleo.resumo(con)
    linha = con.execute("SELECT detalhe FROM central").fetchone()[0]
    con.close()
    assert resumo["pendente"] == 1 and resumo["total"] == 1
    assert "abc" not in linha
    assert "ana@example.com" not in linha


def test_evidencia_nao_pode_ser_inventada():
    with pytest.raises(ValueError):
        nucleo.Diagnostico(
            servico="portal", acao="reiniciar", confianca=0.9,
            resumo="diagnóstico válido", evidencias=["estado", "arquivo"])


def test_confianca_baixa_nao_autoriza_acao(tmp_path):
    preparar(tmp_path)

    def diagnostico_baixa(incidente):
        return nucleo.Diagnostico(
            servico=incidente["servico"],
            acao="reiniciar",
            confianca=0.2,
            resumo="confiança insuficiente para corrigir",
            evidencias=incidente["evidencias"],
        )

    central.rodada(tmp_path, diagnostico_baixa)
    propostas = json.loads((tmp_path / "propostas.json").read_text())
    assert all(item["acao"] == "nenhuma" for item in propostas.values())
