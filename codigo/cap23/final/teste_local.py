"""teste_local.py - Cap. 23 - Painel e API interna de automações.

Prova o painel sem rede: semeia um banco temporário com três
execuções (uma falha com segredo fictício no detalhe) e chama o
aplicativo em memória com o cliente de teste do FastAPI.

Saída esperada (capitulos/cap-23.md, Etapa 6):
  Sem login: 401
  Execuções: 3
  Mais nova: inventario ok
  Detalhe da falha: erro token=[SEGREDO] no envio
  Resumo: {'ok': 2, 'falha': 1, 'total': 3}
"""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

if __package__:
    from . import banco, painel
else:
    import banco
    import painel


# Credenciais fictícias, só para este teste local
USUARIO = "tiago"
SENHA = "senha-ficticia-do-teste"
SEGREDO_FICTICIO = "segredo-ficticio"


def semear(caminho: Path) -> None:
    """Grava três execuções; a mais nova é o inventário ok."""
    con = banco.conectar(caminho)

    try:
        # Execução antiga, com sucesso
        banco.gravar(con, "backup", "ok", "cópia concluída")

        # Falha com segredo fictício: tem de sair mascarado
        banco.gravar(
            con, "envio", "falha",
            f"erro token={SEGREDO_FICTICIO} no envio")

        # Execução mais nova, com sucesso
        banco.gravar(con, "inventario", "ok", "coleta concluída")
    finally:
        con.close()


def main() -> int:
    with tempfile.TemporaryDirectory() as temporaria:
        caminho = Path(temporaria) / "historico.db"

        # Banco temporário semeado pelo módulo do capítulo
        semear(caminho)

        # Ambiente fictício: o painel nem liga sem as três variáveis
        ambiente = {
            "PAINEL_BANCO": str(caminho),
            "PAINEL_USUARIO": USUARIO,
            "PAINEL_SENHA": SENHA,
        }

        with patch.dict(os.environ, ambiente):
            # Cliente em memória: nenhuma porta é aberta
            cliente = TestClient(painel.criar_app())

            # Sem login, a API recusa
            sem_login = cliente.get("/api/execucoes")

            # Com login, a lista vem da mais nova para a mais antiga
            resposta = cliente.get(
                "/api/execucoes", auth=(USUARIO, SENHA))

            # Resumo contado pelo banco, não pelo teste
            resumo = cliente.get(
                "/api/resumo", auth=(USUARIO, SENHA))

            # A página também exige login e mostra o histórico
            pagina = cliente.get("/", auth=(USUARIO, SENHA))

    # Recusa sem login conferida de verdade
    assert sem_login.status_code == 401, sem_login.status_code

    # Lista com login conferida de verdade
    assert resposta.status_code == 200, resposta.status_code
    execucoes = resposta.json()
    assert len(execucoes) == 3, execucoes

    # A mais nova é o inventário, com sucesso
    mais_nova = execucoes[0]
    assert mais_nova["automacao"] == "inventario", mais_nova
    assert mais_nova["resultado"] == "ok", mais_nova

    # O detalhe da falha saiu mascarado, sem o segredo fictício
    falha = next(
        item for item in execucoes if item["resultado"] == "falha")
    assert falha["detalhe"] == "erro token=[SEGREDO] no envio", falha
    assert SEGREDO_FICTICIO not in resposta.text
    assert SEGREDO_FICTICIO not in pagina.text

    # Página e resumo conferidos de verdade
    assert pagina.status_code == 200, pagina.status_code
    assert "inventario" in pagina.text
    assert resumo.status_code == 200, resumo.status_code
    assert resumo.json() == {"ok": 2, "falha": 1, "total": 3}, resumo.json()

    # Saída exatamente como prometida no capítulo
    print(f"Sem login: {sem_login.status_code}")
    print(f"Execuções: {len(execucoes)}")
    print(f"Mais nova: {mais_nova['automacao']} {mais_nova['resultado']}")
    print(f"Detalhe da falha: {falha['detalhe']}")
    print(f"Resumo: {resumo.json()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
