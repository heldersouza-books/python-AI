"""erros.py — Python para IA e Automação.

Fundamento 3 — Funções, arquivos, módulos e erros.
"""

# Traz a ferramenta de caminhos de arquivo
from pathlib import Path

# Texto que deveria ser um número
texto = "abc"

# Tenta converter o texto em número
try:

    # A conversão falha: "abc" não é número
    numero = int(texto)

# Trata só o erro esperado, sem esconder
except ValueError:

    # Avisa o problema em linguagem simples
    print(f"Não é número: {texto!r}")

# Tenta ler um arquivo que não existe
try:

    # A leitura falha: arquivo ausente
    Path("nao-existe.txt").read_text(encoding="utf-8")

# Trata a ausência do arquivo
except FileNotFoundError:

    # Avisa e segue sem travar
    print("Arquivo não encontrado.")
