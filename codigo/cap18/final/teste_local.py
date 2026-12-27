"""teste_local.py — Capítulo 18: Assistente que explica erros.

Prova o desenho sem modelo nenhum: um transporte falso no lugar do
Ollama recebe só o texto mascarado de explicador.py e devolve a
explicação com as contagens de tokens.

Saída esperada (capítulo 18):
    Traceback (most recent call last):
      File "/home/[USUARIO]/relatorio.py", line 9
        abrir()
    ConnectionError: [IP] [EMAIL] token=[SEGREDO]
    O que aconteceu: a conexão não foi feita.
    tokens 120 40
    limite 400
"""

import explicador


# Erro fictício com usuário, endereço, e-mail e token
ERRO = (
    "Traceback (most recent call last):\n"
    '  File "/home/ana/relatorio.py", line 9\n'
    "    abrir()\n"
    "ConnectionError: 192.0.2.10 ana@example.com "
    "token=segredo-ficticio"
)


# Modelo falso: confere a máscara e devolve tokens fictícios
def transporte_falso(corpo, timeout=120):
    assert corpo["model"] == "modelo-ficticio"
    assert corpo["options"]["temperature"] == 0
    assert corpo["options"]["num_predict"] == \
        explicador.MAX_TOKENS_SAIDA

    # Nada sensível chega ao modelo
    for segredo in ("ana/relatorio", "192.0.2.10",
                    "ana@example.com", "segredo-ficticio"):
        assert segredo not in corpo["prompt"], segredo
    assert "[USUARIO]" in corpo["prompt"]
    assert "[IP]" in corpo["prompt"]
    assert "[EMAIL]" in corpo["prompt"]
    assert "token=[SEGREDO]" in corpo["prompt"]

    return {
        "response": "O que aconteceu: a conexão não foi feita.",
        "prompt_eval_count": 120,
        "eval_count": 40,
    }


def main() -> None:

    # Texto mascarado, como no modo de revisão
    mascarado = explicador.limitar(explicador.mascarar(ERRO))
    print(mascarado)

    # Explicação do modelo falso, com os tokens da rodada
    resultado = explicador.explicar(
        ERRO, modelo="modelo-ficticio", transporte=transporte_falso)
    print(resultado["texto"])
    print("tokens", resultado["tokens_entrada"],
          resultado["tokens_saida"])
    print("limite", explicador.MAX_TOKENS_SAIDA)


if __name__ == "__main__":
    main()
