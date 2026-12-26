# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-12.md:708-716.

import os
import sys
import time

from datetime import date

import httpx


BASE_URL = "https://chamados.example.com"
MAX_PAGINAS = 20
MAX_CHAMADAS = 30


def buscar_abertos_hoje(cliente, hoje: str) -> list[dict]:
    chamados = []
    pagina = 1
    total_paginas = 1
    chamadas = 0
    while pagina <= total_paginas:
        tentativas_429 = 0
        while True:
            if chamadas >= MAX_CHAMADAS:
                raise RuntimeError("limite de chamadas atingido")
            chamadas += 1
            resposta = cliente.get(
                "/chamados",
                params={
                    "page": pagina, "per_page": 50,
                    "atualizado_desde": hoje, "status": "aberto",
                },
            )
            if resposta.status_code != 429:
                break
            if tentativas_429 >= 2:
                break
            tentativas_429 += 1
            retry = resposta.headers.get("Retry-After", "1")
            try:
                espera = min(max(int(retry), 0), 30)
            except ValueError:
                espera = 30
            time.sleep(espera)
        resposta.raise_for_status()
        dados = resposta.json()
        if not isinstance(dados, dict):
            raise ValueError("resposta sem objeto")
        itens, meta = dados.get("chamados"), dados.get("meta")
        if not isinstance(itens, list) or not isinstance(meta, dict):
            raise ValueError("formato inesperado")
        total = meta.get("total_pages")
        if type(total) is not int or not 1 <= total <= MAX_PAGINAS:
            raise RuntimeError("total_pages inválido")
        total_paginas = total
        for item in itens:
            if not isinstance(item, dict):
                raise ValueError("chamado inválido")
            if (item.get("status") == "aberto"
                    and isinstance(item.get("atualizado_em"), str)
                    and item["atualizado_em"].startswith(hoje)):
                chamados.append(item)
        pagina += 1
        if pagina <= total_paginas:
            time.sleep(0.2)
    return chamados


def main() -> int:
    token = os.environ.get("CHAMADOS_API_TOKEN", "").strip()
    if not token:
        print("Falta CHAMADOS_API_TOKEN.", file=sys.stderr)
        return 1
    try:
        with httpx.Client(
                base_url=BASE_URL, timeout=10.0,
                headers={"Authorization": f"Bearer {token}",
                         "Accept": "application/json"}) as cliente:
            chamados = buscar_abertos_hoje(cliente, date.today().isoformat())
    except (httpx.HTTPError, OSError, ValueError, RuntimeError) as erro:
        print(type(erro).__name__, file=sys.stderr)
        return 1
    if not chamados:
        print("Nenhum chamado aberto mudou hoje.")
    for chamado in chamados:
        print(
            f"{chamado.get('id', 'sem id')} [aberto] "
            f"{str(chamado.get('titulo', 'sem título')).replace(chr(10), ' ')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
