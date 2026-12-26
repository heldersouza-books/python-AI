# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-07.md:420-428.

import argparse
import hashlib
import zipfile
from datetime import datetime
from pathlib import Path


def hash_arquivo(caminho: Path) -> str:
    resumo = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(8192), b""):
            resumo.update(bloco)
    return resumo.hexdigest()


def planejar(origem: Path) -> list[tuple[Path, Path]]:
    plano = []
    for item in sorted(origem.iterdir()):
        if not item.is_file() or item.suffix.lower() != ".pdf":
            continue
        mes = datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m")
        plano.append((item, origem / mes / item.name))
    return plano


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pasta", type=Path, default=Path("relatorios"))
    parser.add_argument("--executar", action="store_true")
    parser.add_argument("--backup", type=Path, default=Path("relatorios-backup.zip"))
    args = parser.parse_args(argv)
    if not args.pasta.is_dir():
        parser.error("pasta de origem não existe")
    plano = planejar(args.pasta)
    for origem, destino in plano:
        print(f"{origem} -> {destino} sha256={hash_arquivo(origem)}")
        if destino.exists():
            print(f"Recusado: destino já existe: {destino}")
            return 1
    if not args.executar:
        print("Simulação; use --executar para aplicar.")
        return 0
    if args.backup.exists():
        print("Recusado: arquivo de backup já existe.")
        return 1
    with zipfile.ZipFile(args.backup, "x", zipfile.ZIP_DEFLATED) as pacote:
        for origem, _destino in plano:
            pacote.write(origem, arcname=origem.name)
    for origem, destino in plano:
        destino.parent.mkdir(parents=True, exist_ok=True)
        origem.replace(destino)
    print(f"Backup criado: {args.backup}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
