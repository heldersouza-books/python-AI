"""indice.py — Capítulo 20 — Pergunte aos seus manuais.

Python para IA e Automação.
"""

import json
import os
import re
from pathlib import Path

import httpx


EMBED = "http://127.0.0.1:11434/api/embed"
MAX_ARQUIVOS = 50
MAX_FRAGMENTOS = 500
MAX_FRAGMENTO = 800
LOTE = 16
PADROES = (
    (r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]"),
    (r"(://[^:/@\s]+:)[^@\s]+@", r"\1[SENHA]@"),
    (r"(?i)\b(password|senha|token|secret)\s*[:=]\s*\S+",
     r"\1=[SEGREDO]"),
    (r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "[IP]"),
)


def mascarar(texto: str) -> str:
    for padrao, troca in PADROES:
        texto = re.sub(padrao, troca, texto)
    return texto


def fragmentar(texto: str, codigo: str, arquivo: str,
               teto: int = MAX_FRAGMENTO) -> list[dict]:
    if not 1 <= teto <= MAX_FRAGMENTO:
        raise ValueError("teto de fragmento inválido")
    fragmentos = []
    secao = "início"
    atual = []
    tamanho = 0

    def fechar():
        nonlocal atual, tamanho
        conteudo = "\n".join(atual).strip()
        if conteudo:
            fragmentos.append({
                "id": f"{codigo}-{len(fragmentos) + 1:03d}",
                "arquivo": arquivo,
                "secao": secao,
                "texto": conteudo,
            })
        atual = []
        tamanho = 0

    for linha in texto.splitlines():
        limpa = linha.strip()
        if limpa.startswith("#"):
            fechar()
            secao = limpa.lstrip("# ").strip() or "início"
            continue
        restante = limpa
        while restante:
            espaco = max(0, teto - tamanho - (1 if atual else 0))
            if espaco == 0:
                fechar()
                espaco = teto
            parte = restante[:espaco]
            atual.append(parte)
            tamanho += len(parte) + (1 if len(parte) < len(restante) else 0)
            restante = restante[len(parte):].lstrip()
            if tamanho >= teto:
                fechar()
    fechar()
    return fragmentos


def ler_manuais(pasta: Path) -> list[dict]:
    if pasta.is_symlink() or not pasta.is_dir():
        raise ValueError("pasta de manuais inválida")
    arquivos = []
    for caminho in sorted(pasta.iterdir()):
        if caminho.is_symlink():
            raise ValueError("atalho simbólico não permitido")
        if caminho.is_dir():
            continue
        if caminho.is_file() and caminho.suffix.lower() in (".md", ".txt"):
            arquivos.append(caminho)
    if len(arquivos) > MAX_ARQUIVOS:
        raise ValueError("mais de 50 arquivos")
    fragmentos = []
    for caminho in arquivos:
        texto = caminho.read_text(encoding="utf-8")
        fragmentos.extend(fragmentar(
            mascarar(texto), caminho.stem, caminho.name))
        if len(fragmentos) > MAX_FRAGMENTOS:
            raise ValueError("mais de 500 fragmentos")
    # Código curto de citação, em ordem de leitura: F1, F2, ...
    for numero, fragmento in enumerate(fragmentos, 1):
        fragmento["id"] = f"F{numero}"
    return fragmentos


def embeddings(textos: list[str], modelo: str,
               cliente: httpx.Client) -> list[list[float]]:
    if not textos:
        return []
    vetores = []
    for inicio in range(0, len(textos), LOTE):
        lote = textos[inicio:inicio + LOTE]
        resposta = cliente.post(
            EMBED,
            json={"model": modelo, "input": lote, "truncate": False})
        resposta.raise_for_status()
        dados = resposta.json()
        novos = dados.get("embeddings") if isinstance(dados, dict) else None
        if not isinstance(novos, list) or len(novos) != len(lote):
            raise ValueError("quantidade de embeddings inesperada")
        for vetor in novos:
            if (not isinstance(vetor, list) or not vetor
                    or any(not isinstance(numero, (int, float))
                           for numero in vetor)):
                raise ValueError("embedding inválido")
            vetores.append([float(numero) for numero in vetor])
    return vetores


def indexar(pasta: Path, modelo: str,
            cliente: httpx.Client) -> tuple[list[dict], list[list[float]]]:
    if not modelo.strip():
        raise ValueError("nome do modelo de embeddings vazio")
    fragmentos = ler_manuais(pasta)
    vetores = embeddings(
        [item["texto"] for item in fragmentos], modelo, cliente)
    return fragmentos, vetores


def salvar_indice(caminho: Path, modelo: str, fragmentos: list[dict],
                  vetores: list[list[float]]) -> None:
    if caminho.is_symlink():
        raise ValueError("índice não pode ser link simbólico")
    if len(fragmentos) != len(vetores):
        raise ValueError("fragmentos e vetores divergentes")
    corpo = {
        "modelo": modelo,
        "fragmentos": fragmentos,
        "vetores": vetores,
    }
    descritor = os.open(
        caminho, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
        json.dump(corpo, arquivo, ensure_ascii=False)
        arquivo.write("\n")
    caminho.chmod(0o600)


def carregar_indice(caminho: Path, modelo: str) -> tuple[list[dict], list[list[float]]]:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if not isinstance(dados, dict) or dados.get("modelo") != modelo:
        raise ValueError("modelo do índice diferente do atual")
    fragmentos = dados.get("fragmentos")
    vetores = dados.get("vetores")
    if (not isinstance(fragmentos, list) or not isinstance(vetores, list)
            or len(fragmentos) != len(vetores)):
        raise ValueError("índice inválido")
    return fragmentos, vetores


def main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("pasta", type=Path)
    parser.add_argument("--indice", type=Path, required=True)
    parser.add_argument("--modelo", default=os.environ.get(
        "MODELO_EMBEDDINGS_LOCAL", ""))
    args = parser.parse_args(argv)
    if not args.modelo:
        parser.error("defina --modelo ou MODELO_EMBEDDINGS_LOCAL")
    try:
        with httpx.Client(timeout=120, trust_env=False) as cliente:
            fragmentos, vetores = indexar(args.pasta, args.modelo, cliente)
        salvar_indice(args.indice, args.modelo, fragmentos, vetores)
    except (OSError, ValueError, httpx.HTTPError) as erro:
        print(type(erro).__name__)
        return 1
    print(f"{len(fragmentos)} fragmentos indexados")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
