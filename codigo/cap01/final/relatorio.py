"""relatorio.py — Python para IA e Automação.

Capítulo 1 — Relatório de saúde do computador.
"""

# Traz a ferramenta que mede o disco
import shutil

# Traz a ferramenta que informa o sistema
import platform

# Lê o espaço total, usado e livre do disco
disco = shutil.disk_usage("/")

# Converte o espaço livre de bytes para GB
livre_gb = disco.free / 1024**3

# Mostra o nome do computador
print("Máquina:", platform.node())

# Mostra o espaço livre com uma casa decimal
print(f"Livre: {livre_gb:.1f} GB")
