# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-25.md:297,441 e prosa adjacente.
# Revisão semântica humana pendente.

import argparse
import json
import os
import sys
from pathlib import Path

import httpx

if __package__:
    from . import avisos, decisao, diagnostico, nucleo
else:
    import avisos
    import decisao
    import diagnostico
    import nucleo


PAUSA = "PAUSAR"
TRAVA = ".central.lock"


def rodada(pasta: Path, diagnosticar=diagnostico.diagnosticar,
           enviar=None) -> dict:
    if (pasta / PAUSA).exists():
        return {"estado": "pausada", "incidentes": 0}
    try:
        fd = os.open(
            pasta / TRAVA, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        return {"estado": "ocupada", "incidentes": 0}
    os.close(fd)
    banco_path = pasta / "historico.db"
    con = None
    try:
        lab = nucleo.carregar_lab(pasta / "estado-lab.json")
        propostas_path = pasta / "propostas.json"
        propostas = nucleo.carregar_json(propostas_path, {})
        avisos_path = pasta / "avisos.json"
        incidentes = nucleo.coletar_incidentes(lab)
        novos = 0
        for incidente in incidentes:
            codigo = incidente["codigo"]
            if codigo in propostas and propostas[codigo]["estado"] == "pendente":
                continue
            diag = diagnosticar(incidente)
            if diag.servico != incidente["servico"]:
                raise ValueError("serviço do diagnóstico difere")
            if not set(diag.evidencias).issubset(incidente["evidencias"]):
                raise ValueError("evidência não coletada")
            resumo = nucleo.mascarar(diag.resumo)
            acao = diag.acao if diag.confianca >= 0.70 else "nenhuma"
            proposta = {
                "servico": diag.servico,
                "acao": acao,
                "confianca": diag.confianca,
                "resumo": resumo,
                "evidencias": diag.evidencias,
                "estado": "pendente",
            }
            propostas[codigo] = proposta
            nucleo.salvar_json(propostas_path, propostas)
            con = con or nucleo.conectar(banco_path)
            nucleo.registrar(
                con, codigo, diag.servico, "pendente", resumo)
            texto = f"{codigo} {diag.servico}: {acao} — {resumo}"
            destino = enviar or (
                lambda conteudo: avisos.enviar_local(
                    pasta / "avisos-caixa.txt", conteudo))
            avisos.notificar(
                avisos_path, codigo, texto, destino)
            novos += 1
        return {
            "estado": "pendente" if incidentes else "ok",
            "incidentes": len(incidentes),
            "novas_propostas": novos,
        }
    finally:
        if con is not None:
            con.close()
        (pasta / TRAVA).unlink(missing_ok=True)


def executar_decisao(pasta: Path, codigo: str, frase: str) -> dict:
    resultado = decisao.decidir(pasta, codigo, frase)
    con = nucleo.conectar(pasta / "historico.db")
    try:
        proposta = nucleo.carregar_json(
            pasta / "propostas.json", {})[codigo]
        status = "ok" if resultado["estado"] == "aplicada" else "recusado"
        nucleo.registrar(
            con, codigo, proposta["servico"], status, resultado["estado"])
    finally:
        con.close()
    return resultado


def resumo(pasta: Path) -> dict:
    con = nucleo.conectar(pasta / "historico.db")
    try:
        return nucleo.resumo(con)
    finally:
        con.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pasta", type=Path, default=Path("."))
    sub = parser.add_subparsers(dest="comando", required=True)
    sub.add_parser("rodada")
    decisao_parser = sub.add_parser("decidir")
    decisao_parser.add_argument("codigo")
    decisao_parser.add_argument("frase")
    sub.add_parser("resumo")
    args = parser.parse_args(argv)
    try:
        if args.comando == "rodada":
            resultado = rodada(args.pasta)
            print(resultado)
            return 1 if resultado["estado"] in ("pendente", "ocupada") else 0
        if args.comando == "decidir":
            print(executar_decisao(args.pasta, args.codigo, args.frase))
            return 0
        print(resumo(args.pasta))
        return 0
    except (OSError, ValueError, RuntimeError, httpx.HTTPError) as erro:
        print(type(erro).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
