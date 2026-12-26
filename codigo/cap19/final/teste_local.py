"""teste_local.py - Cap. 19 - Triagem de logs e chamados.

Prova o desenho sem rede: modelo falso com httpx.MockTransport
classifica quatro itens fictícios e o resultado é medido contra
o gabarito, usando triagem.py de verdade.

Saída esperada (capitulos/cap-19.md):
    urgente disco alta (0.92)
    normal acesso media (0.88)
    normal rede baixa (0.81)
    revisar outro baixa (0.40)
    acertos 4 de 4
"""

import json

import httpx

import triagem


# Itens fictícios, um por fila esperada
ITENS = [
    "Disco do servidor de arquivos cheio, serviço parado.",
    "Usuária não consegue entrar no portal com a senha nova.",
    "Rede do escritório lenta no fim da tarde.",
    "Uma coisa estranha aconteceu ontem, sem detalhes.",
]

# Gabarito classificado à mão, como a Helena faria
GABARITO = [
    {"categoria": "disco", "urgencia": "alta"},
    {"categoria": "acesso", "urgencia": "media"},
    {"categoria": "rede", "urgencia": "baixa"},
    {"categoria": "outro", "urgencia": "baixa"},
]

# Resposta do modelo falso para cada item, pela palavra-chave
RESPOSTAS = [
    ("disco", {"categoria": "disco", "urgencia": "alta",
               "resumo": "Disco cheio com serviço parado.",
               "confianca": 0.92}),
    ("senha", {"categoria": "acesso", "urgencia": "media",
               "resumo": "Acesso ao portal recusado.",
               "confianca": 0.88}),
    ("Rede", {"categoria": "rede", "urgencia": "baixa",
              "resumo": "Rede lenta no fim da tarde.",
              "confianca": 0.81}),
    ("estranha", {"categoria": "outro", "urgencia": "baixa",
                  "resumo": "Item vago, sem detalhes.",
                  "confianca": 0.40}),
]


def modelo_falso(pedido: httpx.Request) -> httpx.Response:
    """Dublê do Ollama: responde sem rede, só pelo conteúdo."""
    # Só o endereço local fixo do capítulo é aceito
    assert pedido.url.host == "127.0.0.1"
    assert pedido.url.path == "/api/generate"

    corpo = json.loads(pedido.content)

    # Pedido real do triagem.py: formato fechado e temperatura zero
    assert corpo["model"] == "modelo-falso"
    assert corpo["stream"] is False
    assert corpo["options"]["temperature"] == 0
    assert "categoria" in corpo["format"]["properties"]

    for palavra, classificacao in RESPOSTAS:
        if palavra.lower() in corpo["prompt"].lower():
            return httpx.Response(
                200, json={"response": json.dumps(classificacao)})

    raise AssertionError(f"item sem resposta falsa: {corpo['prompt']}")


def main() -> None:
    cliente = httpx.Client(transport=httpx.MockTransport(modelo_falso))

    with cliente:
        resultados = triagem.classificar_lote(
            ITENS, modelo="modelo-falso", cliente=cliente)

    # Nenhum item caiu em formato inválido
    assert all(resultado is not None for resultado, _fila in resultados)

    # Filas na ordem prometida: urgente, normal, normal, revisar
    filas = [destino for _resultado, destino in resultados]
    assert filas == ["urgente", "normal", "normal", "revisar"], filas

    # Confiança baixa manda para revisão, mesmo sem urgência alta
    assert resultados[3][0].confianca < triagem.CONFIANCA_MINIMA

    # Medição real contra o gabarito
    placar = triagem.medir(
        [resultado for resultado, _fila in resultados], GABARITO)
    assert placar["acertos"] == 4, placar
    assert placar["total"] == 4, placar
    assert placar["ambos"] == 1.0, placar

    for resultado, destino in resultados:
        print(f"{destino} {resultado.categoria} {resultado.urgencia} "
              f"({resultado.confianca:.2f})")

    print(f"acertos {placar['acertos']} de {placar['total']}")


if __name__ == "__main__":
    main()
