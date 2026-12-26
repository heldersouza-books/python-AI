# Fonte: capitulos/cap-07.md:98, 122, 146, 185, 210
# RECONSTRUÍDO por montagem de blocos do manuscrito — não é original confirmado.
# Correção editorial 2026-12-26: --dry-run e --executar implementados.

from datetime import datetime
import hashlib
from pathlib import Path
import shutil
import sys
import zipfile

ORIGEM = Path("relatorios")
BACKUP = Path("relatorios-backup.zip")


def montar_plano() -> list[tuple[Path, Path]]:
    plano = []
    for item in sorted(ORIGEM.iterdir()):
        if not item.is_file():
            continue
        data = datetime.fromtimestamp(item.stat().st_mtime)
        destino = ORIGEM / data.strftime("%Y-%m") / item.name
        plano.append((item, destino))
    return plano


def criar_backup(plano: list[tuple[Path, Path]]) -> None:
    with zipfile.ZipFile(BACKUP, "w", zipfile.ZIP_DEFLATED) as pacote:
        for origem, _ in plano:
            pacote.write(origem, arcname=origem.name)


def calcular_hash(caminho: Path) -> str:
    resumo = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        bloco = arquivo.read(8192)
        while bloco:
            resumo.update(bloco)
            bloco = arquivo.read(8192)
    return resumo.hexdigest()


def main() -> None:
    argumentos = sys.argv[1:]
    if argumentos not in ([], ["--dry-run"], ["--executar"]):
        raise SystemExit("Uso: python organizador.py [--dry-run|--executar]")

    executar = argumentos == ["--executar"]
    plano = montar_plano()

    for origem, destino in plano:
        print(f"{origem} -> {destino}")

    if not executar:
        print("Simulação: nada foi movido.")
        return

    if not plano:
        print("Nada para executar.")
        return

    criar_backup(plano)
    print("Backup criado:", BACKUP)
    print("SHA-256:", calcular_hash(BACKUP))

    for origem, destino in plano:
        if destino.exists():
            print("Destino já existe; mantido:", destino)
            continue
        destino.parent.mkdir(exist_ok=True)
        shutil.move(str(origem), str(destino))
        print("Movido:", origem, "->", destino)


if __name__ == "__main__":
    main()
