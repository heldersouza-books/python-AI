"""teste_local.py — Capítulo 20: Pergunte aos seus manuais.

Prova o desenho sem rede: embeddings falsos determinísticos e modelo
falso com httpx.MockTransport, três manuais fictícios e um gabarito de
quatro perguntas, incluindo uma sem resposta. Indexação, busca com
limiar, geração e conferência de citação são as de indice.py e
consulta.py.

Saída esperada (capítulo 20):
    Abra o portal e escolha Trocar senha.
    Fontes: [F1] acesso.md · Troca de senha
    Confira a rede e reabra o cliente VPN.
    Fontes: [F2] rede.md · VPN não conecta
    Desligue, abra a tampa e retire o papel.
    Fontes: [F3] impressora.md · Papel atolado
    não sei
    acertos 4 de 4
"""

import json
import tempfile
from pathlib import Path

import httpx

import consulta
import indice


# Três manuais fictícios: arquivo -> (seção, texto)
MANUAIS = {
    "acesso.md": ("Troca de senha",
                  "Abra o portal e escolha Trocar senha."),
    "rede.md": ("VPN não conecta",
                "Confira a rede e reabra o cliente VPN."),
    "impressora.md": ("Papel atolado",
                      "Desligue, abra a tampa e retire o papel."),
}

# Gabarito: pergunta -> arquivo da fonte certa, ou None (sem resposta)
GABARITO = [
    ("Como troco a minha senha?", "acesso.md"),
    ("A VPN não conecta, o que eu faço?", "rede.md"),
    ("Papel atolado na impressora, e agora?", "impressora.md"),
    ("Qual é o cardápio do refeitório hoje?", None),
]

# Resposta do modelo falso por código de fonte citado no pedido
RESPOSTAS = {
    "F1": "Abra o portal e escolha Trocar senha.",
    "F2": "Confira a rede e reabra o cliente VPN.",
    "F3": "Desligue, abra a tampa e retire o papel.",
}

# Quantas vezes a geração falsa foi chamada (não sei não chama)
chamadas_geracao = 0


def vetor_falso(texto: str) -> list:
    """Embedding falso determinístico: uma direção por assunto."""
    texto = texto.lower()
    if "senha" in texto or "portal" in texto:
        return [1.0, 0.0, 0.0, 0.0]
    if "vpn" in texto or "rede" in texto:
        return [0.0, 1.0, 0.0, 0.0]
    if "papel" in texto or "impressora" in texto:
        return [0.0, 0.0, 1.0, 0.0]
    # Assunto fora dos manuais: direção ortogonal a todos
    return [0.0, 0.0, 0.0, 1.0]


def modelo_falso(pedido: httpx.Request) -> httpx.Response:
    """Dublê do Ollama: embeddings e geração, sem rede."""
    global chamadas_geracao

    # Só o endereço local fixo do capítulo é aceito
    assert pedido.url.host == "127.0.0.1"
    corpo = json.loads(pedido.content)

    if pedido.url.path == "/api/embed":
        assert corpo["model"] == "embeddings-falso"
        assert corpo["truncate"] is False
        return httpx.Response(200, json={
            "embeddings": [vetor_falso(t) for t in corpo["input"]]})

    assert pedido.url.path == "/api/generate"
    assert corpo["options"]["temperature"] == 0
    chamadas_geracao += 1

    # O modelo falso só responde com o trecho entregue, citando o código
    for codigo, resposta in RESPOSTAS.items():
        if f"[{codigo}]" in corpo["prompt"]:
            return httpx.Response(200, json={"response": json.dumps(
                {"texto": resposta, "fontes": [codigo]})})

    raise AssertionError("geração sem trecho conhecido")


def main() -> None:
    cliente = httpx.Client(transport=httpx.MockTransport(modelo_falso))

    with tempfile.TemporaryDirectory() as pasta, cliente:
        for arquivo, (secao, texto) in MANUAIS.items():
            Path(pasta, arquivo).write_text(
                f"# {secao}\n{texto}\n", encoding="utf-8")

        # Indexação real: ler, mascarar, fragmentar e embutir.
        # A ordem dos manuais é a do gabarito do capítulo, e o código
        # curto de citação segue essa ordem: F1, F2 e F3.
        lidos = indice.ler_manuais(Path(pasta))
        por_arquivo = {f["arquivo"]: f for f in lidos}
        fragmentos = [por_arquivo[arquivo] for arquivo in MANUAIS]
        for numero, fragmento in enumerate(fragmentos, 1):
            fragmento["id"] = f"F{numero}"
        vetores = indice.embeddings(
            [f["texto"] for f in fragmentos],
            "embeddings-falso", cliente)
        assert [f["id"] for f in fragmentos] == ["F1", "F2", "F3"]
        assert {f["arquivo"] for f in fragmentos} == set(MANUAIS)

        acertos = 0
        for pergunta, fonte_esperada in GABARITO:
            antes = chamadas_geracao
            texto, fontes = consulta.responder(
                pergunta, fragmentos, vetores,
                "embeddings-falso", "modelo-falso", cliente)

            if fonte_esperada is None:
                # Não sei certo, sem chamar a geração e sem fonte
                assert texto == "não sei", texto
                assert fontes == []
                assert chamadas_geracao == antes
                acertos += 1
                print(texto)
                continue

            # Fonte certa citada, com arquivo e seção do manual
            assert len(fontes) == 1, fontes
            fonte = fontes[0]
            assert fonte["arquivo"] == fonte_esperada, fontes
            assert fonte["secao"] == MANUAIS[fonte_esperada][0]
            assert texto == RESPOSTAS[fonte["id"]]
            assert texto == MANUAIS[fonte_esperada][1]
            acertos += 1
            print(texto)
            print(f"Fontes: [{fonte['id']}] {fonte['arquivo']} · "
                  f"{fonte['secao']}")

    # Só as três perguntas com manual chamaram a geração
    assert chamadas_geracao == 3, chamadas_geracao
    assert acertos == 4, acertos
    print(f"acertos {acertos} de {len(GABARITO)}")


if __name__ == "__main__":
    main()
