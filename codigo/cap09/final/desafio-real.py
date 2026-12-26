# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-09.md:515-523.

import argparse
import csv
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font


def ler_despesas(caminho: Path) -> list[dict]:
    despesas = []
    with caminho.open(newline="", encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo)
        obrigatorias = {"categoria", "valor", "departamento"}
        if not obrigatorias.issubset(leitor.fieldnames or []):
            raise ValueError("colunas categoria, valor e departamento são obrigatórias")
        for linha in leitor:
            despesas.append({
                "categoria": (linha.get("categoria") or "").strip(),
                "departamento": (linha.get("departamento") or "").strip(),
                "valor": float(linha["valor"]),
            })
    return despesas


def gerar_excel(despesas: list[dict], destino: Path) -> None:
    totais = defaultdict(float)
    for despesa in despesas:
        totais[despesa["departamento"]] += despesa["valor"]
    livro = Workbook()
    aba = livro.active
    aba.title = "Por departamento"
    aba.append(["Departamento", "Total (R$)"])
    for celula in aba[1]:
        celula.font = Font(bold=True)
    for departamento, total in sorted(totais.items()):
        linha = aba.max_row + 1
        celula = aba.cell(row=linha, column=1)
        celula.value = str(departamento)
        celula.data_type = "s"
        aba.cell(row=linha, column=2, value=total).number_format = '#,##0.00'
    aba.freeze_panes = "A2"
    aba.column_dimensions["A"].width = 28
    aba.column_dimensions["B"].width = 16
    livro.save(destino)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--entrada", type=Path, default=Path("despesas-departamento.csv"))
    parser.add_argument(
        "--saida", type=Path, default=Path("totais-departamento.xlsx"))
    args = parser.parse_args(argv)
    try:
        despesas = ler_despesas(args.entrada)
        gerar_excel(despesas, args.saida)
    except (OSError, ValueError) as erro:
        print(type(erro).__name__)
        return 1
    total = sum(item["valor"] for item in despesas)
    print(f"Despesas: {len(despesas)}; total conferido: R$ {total:.2f}")
    print("Arquivo:", args.saida)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
