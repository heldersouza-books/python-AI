"""teste_local.py — Capítulo 12: Consulta de chamados via API.

Prova o desenho sem rede: uma API falsa com httpx.MockTransport recusa
sem Bearer (401), devolve 429 na primeira chamada autenticada e entrega
duas páginas. Só o transporte muda; criar_cliente, buscar_chamados,
filtrar_hoje e mostrar são os do capítulo. O token vem de
CHAMADOS_API_TOKEN ou, sem a variável, é um token fictício de teste.

Saída esperada (capítulo 12):
    CH-101 [aberto] Impressora do setor
    CH-103 [em atendimento] Rede lenta no setor
"""

import os
from datetime import date, timedelta

import httpx

from chamados_api import (buscar_chamados, criar_cliente, filtrar_hoje,
                          mostrar)


# Token fictício: o do ambiente ou um de teste, nunca um de verdade
TOKEN = os.environ.get("CHAMADOS_API_TOKEN", "").strip() \
    or "token-ficticio-de-teste"

# Hoje e ontem, para o filtro do capítulo
HOJE = date.today().isoformat()
ONTEM = (date.today() - timedelta(days=1)).isoformat()

# Chamados fictícios por página: um de hoje, um de ontem, um de hoje
PAGINAS = {
    1: [
        {"id": "CH-101", "status": "aberto",
         "titulo": "Impressora do setor",
         "atualizado_em": f"{HOJE}T09:00:00"},
        {"id": "CH-102", "status": "aberto",
         "titulo": "Chamado de ontem",
         "atualizado_em": f"{ONTEM}T09:00:00"},
    ],
    2: [
        {"id": "CH-103", "status": "em atendimento",
         "titulo": "Rede lenta no setor",
         "atualizado_em": f"{HOJE}T10:00:00"},
    ],
}

# Pedidos que a API falsa recebeu, em ordem
pedidos = []


# API falsa: 401 sem Bearer, 429 uma vez, depois as páginas
def responder(pedido: httpx.Request) -> httpx.Response:
    pedidos.append(pedido)

    # Sem o Bearer combinado, recusa como a API de verdade
    if pedido.headers.get("Authorization") != f"Bearer {TOKEN}":
        return httpx.Response(401, json={"erro": "sem autorização"})

    # Primeira chamada autenticada: limite atingido, espera zero
    autenticados = [p for p in pedidos
                    if p.headers.get("Authorization")
                    == f"Bearer {TOKEN}"]
    if len(autenticados) == 1:
        return httpx.Response(429, headers={"Retry-After": "0"},
                              json={"erro": "limite atingido"})

    # Páginas combinadas, com o total informado
    pagina = int(pedido.url.params["page"])
    assert pedido.url.params["atualizado_desde"] == HOJE
    return httpx.Response(200, json={
        "chamados": PAGINAS[pagina],
        "meta": {"total_pages": len(PAGINAS)},
    })


def main() -> None:
    transporte = httpx.MockTransport(responder)

    # Sem Bearer a API falsa recusa com 401, sem rede
    with criar_cliente("", transporte) as cliente:
        try:
            buscar_chamados(cliente, HOJE)
        except httpx.HTTPStatusError as erro:
            assert erro.response.status_code == 401
        else:
            raise AssertionError("sem Bearer devia recusar com 401")

    # Com o token fictício, busca as páginas na API falsa
    with criar_cliente(TOKEN, transporte) as cliente:
        chamados = buscar_chamados(cliente, HOJE)

    # 401, 429 e as duas páginas: quatro pedidos, nenhum de rede
    assert len(pedidos) == 4, len(pedidos)
    assert [c["id"] for c in chamados] == ["CH-101", "CH-102", "CH-103"]

    # Mostra só os que mudaram hoje; o de ontem fica fora
    de_hoje = filtrar_hoje(chamados, HOJE)
    assert [c["id"] for c in de_hoje] == ["CH-101", "CH-103"]
    mostrar(de_hoje)


if __name__ == "__main__":
    main()
