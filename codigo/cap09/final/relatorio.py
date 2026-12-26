# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-09.md:98,142,166,188,229,275,293.
# Revisão semântica humana pendente.

# Traz a leitura de planilha em texto
import csv

# Traz os caminhos de arquivo e pasta
from pathlib import Path

# Define o arquivo de entrada
ENTRADA = Path("despesas.csv")


# Define a função que lê as despesas
def ler_despesas() -> list:

    # Começa com a lista vazia
    despesas = []

    # Abre a planilha do jeito do CSV
    with ENTRADA.open(newline="",
                      encoding="utf-8") as arq:

        # Lê cada linha como dicionário
        for linha in csv.DictReader(arq):

            # Guarda categoria e valor numérico
            despesas.append({

                # Categoria como texto limpo
                "categoria": linha["categoria"].strip(),

                # Valor convertido de texto p/ número
                "valor": float(linha["valor"]),
            })

    # Devolve a lista de despesas
    return despesas

# Traz a criação de planilha Excel
from openpyxl import Workbook

# Traz o negrito para o cabeçalho
from openpyxl.styles import Font

# Define a planilha de saída
EXCEL = Path("relatorio-mensal.xlsx")


# Define a função que gera o Excel
def gerar_excel(despesas: list) -> None:

    # Cria uma planilha nova, vazia
    livro = Workbook()

    # Pega a primeira aba da planilha
    aba = livro.active

    # Dá nome à aba
    aba.title = "Resumo"

    # Escreve o cabeçalho na primeira linha
    aba.append(["Categoria", "Valor (R$)"])

    # Percorre as células do cabeçalho
    for celula in aba[1]:

        # Deixa o cabeçalho em negrito
        celula.font = Font(bold=True)

    # Percorre as despesas lidas
    for despesa in despesas:

        # Categoria do CSV é texto, nunca fórmula Excel
        linha = aba.max_row + 1
        celula_categoria = aba.cell(row=linha, column=1)
        celula_categoria.value = str(despesa["categoria"])
        celula_categoria.data_type = "s"

        # Valor continua numérico para soma e formatação
        aba.cell(row=linha, column=2, value=despesa["valor"])

    # Calcula a linha do total
    linha_total = len(despesas) + 2

    # Escreve o rótulo do total
    aba.cell(row=linha_total, column=1,
             value="Total")

    # Escreve a fórmula que soma os valores
    aba.cell(row=linha_total, column=2,
             value=f"=SUM(B2:B{linha_total - 1})")

    # Percorre os valores e o total
    for linha in aba.iter_rows(min_row=2,
                               min_col=2, max_col=2):

        # Formata como dinheiro, 2 casas
        linha[0].number_format = '#,##0.00'

    # Alarga a coluna das categorias
    aba.column_dimensions["A"].width = 28

    # Alarga a coluna dos valores
    aba.column_dimensions["B"].width = 16

    # Congela o cabeçalho ao rolar
    aba.freeze_panes = "A2"

    # Liga o filtro no cabeçalho
    aba.auto_filter.ref = f"A1:B{linha_total - 1}"

    # Grava a planilha no arquivo
    livro.save(EXCEL)

# Traz a geração de PDF
from fpdf import FPDF

# Define o PDF de saída
PDF = Path("relatorio-mensal.pdf")


# Define a função que gera o PDF
def gerar_pdf(despesas: list,
              total: float) -> None:

    # Cria o documento PDF, A4 em pé
    pdf = FPDF()

    # Adiciona a primeira página
    pdf.add_page()

    # Escolhe fonte e tamanho do título
    pdf.set_font("helvetica", "B", 16)

    # Escreve o título e desce a linha
    pdf.cell(0, 10, "Relatório mensal",
             new_x="LMARGIN", new_y="NEXT")

    # Volta à fonte comum do corpo
    pdf.set_font("helvetica", "", 12)

    # Percorre as despesas lidas
    for despesa in despesas:

        # Monta a linha categoria e valor
        texto = (f"{despesa['categoria']}: "
                 f"R$ {despesa['valor']:.2f}")

        # Escreve a linha e desce
        pdf.cell(0, 8, texto,
                 new_x="LMARGIN", new_y="NEXT")

    # Escolhe negrito para o total
    pdf.set_font("helvetica", "B", 12)

    # Escreve o total e desce a linha
    pdf.cell(0, 10, f"Total: R$ {total:.2f}",
             new_x="LMARGIN", new_y="NEXT")

    # Grava o PDF no arquivo
    pdf.output(str(PDF))

# Traz a leitura de PDF para conferir
from pypdf import PdfReader


# Define a função que confere o PDF
def conferir_pdf(total: float) -> bool:

    # Abre o PDF gerado para leitura
    leitor = PdfReader(str(PDF))

    # Extrai o texto da primeira página
    texto = leitor.pages[0].extract_text()

    # Confere se o total está no texto
    return f"{total:.2f}" in texto


# Define a função principal
def main() -> None:

    # Lê as despesas do CSV
    despesas = ler_despesas()

    # Soma os valores em Python
    total = sum(d["valor"] for d in despesas)

    # Gera a planilha Excel
    gerar_excel(despesas)

    # Gera o PDF com o mesmo total
    gerar_pdf(despesas, total)

    # Mostra quantas despesas entraram
    print("Despesas:", len(despesas))

    # Mostra o total calculado
    print(f"Total: R$ {total:.2f}")

    # Mostra o resultado da conferência
    print("Total no PDF:", conferir_pdf(total))


# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Chama a função principal
    main()
