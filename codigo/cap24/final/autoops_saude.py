# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fonte: capitulos/cap-24.md:81-99 e prosa adjacente.
# Revisão semântica humana pendente.

import json
import shutil
import sys
from pathlib import Path


def classificar(livre: float, limite: int) -> str:
    if not 0 <= livre <= 100:
        raise ValueError("livre fora de 0 a 100")
    if not 1 <= limite <= 99:
        raise ValueError("limite fora de 1 a 99")
    return "ok" if livre >= limite else "falha"


def relatorio(pasta: Path, limite: int = 10,
              uso_disco=shutil.disk_usage) -> dict:
    uso = uso_disco(pasta)
    if uso.total <= 0:
        raise ValueError("tamanho total de disco inválido")
    livre = uso.free * 100.0 / uso.total
    dados = {
        "livre_percentual": round(livre, 2),
        "limite": limite,
        "resultado": classificar(livre, limite),
    }
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / "saude.json"
    destino.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    return dados


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("pasta", type=Path, help="Pasta para analisar")
    parser.add_argument("--limite", type=int, default=10, help="Limite de percentual livre (padrão 10)")
    parser.add_argument("--caminho", action="store_true", help="Usar caminho fixo /app")
    args = parser.parse_args()

    pasta = args.pasta
    if args.caminho:
        pasta = Path("/app")

    try:
        dados = relatorio(pasta, limite=args.limite)
        print(f"Espaço livre: {dados['livre_percentual']}%")
        print(f"Resultado: {dados['resultado']}")
    except (ValueError, OSError) as erro:
        print(type(erro).__name__)
        raise SystemExit(1)
