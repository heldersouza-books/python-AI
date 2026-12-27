"""ler_prompt.py — Python para IA e Automação.

Fundamento 3 — Funções, arquivos, módulos e erros.
"""

# Traz a ferramenta de caminhos de arquivo
from pathlib import Path

# Tenta ler o prompt do arquivo
try:

    # Lê o texto inteiro do arquivo
    prompt = Path("prompt.txt").read_text(
        encoding="utf-8")

# Arquivo ausente não derruba o programa
except FileNotFoundError:

    # Avisa e usa um prompt reserva simples
    print("prompt.txt não existe; usando reserva.")

    # Prompt reserva, sem arquivo
    prompt = "Resuma o alerta em uma frase."

# Roda só quando a leitura deu certo
else:

    # Confirma de onde o prompt veio
    print("Prompt lido do arquivo.")

# Roda sempre, dando certo ou errado
finally:

    # Mostra o tamanho do prompt final
    print(f"Prompt com {len(prompt)} caracteres.")
