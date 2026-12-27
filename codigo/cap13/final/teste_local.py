"""teste_local.py — Capítulo 13: Central de alertas.

Prova o desenho sem acordar ninguém: MockTransport no lugar do
Telegram e do webhook, servidor de e-mail falso no lugar do SMTP e
segredos fictícios. Roda a sequência bem, fora, fora, bem usando
processar, montar_canais, ler_estado e salvar_estado de alertas.py.

Saída esperada (capítulo 13):
    no ar -> silêncio
    fora do ar -> alerta
    fora do ar -> silêncio
    no ar -> alerta
    Pedidos HTTP falsos: 4
    Assunto do e-mail: [ALERTA] estado mudou
"""

import json
import tempfile
from pathlib import Path

import httpx

import alertas


# Segredos fictícios, só para o teste local
AMBIENTE = {
    "TELEGRAM_BOT_TOKEN": "token-ficticio",
    "TELEGRAM_CHAT_ID": "conversa-ficticia",
    "SMTP_HOST": "smtp.example.com",
    "SMTP_USER": "alertas@example.com",
    "SMTP_PASSWORD": "senha-ficticia",
    "ALERTA_EMAIL_DE": "alertas@example.com",
    "ALERTA_EMAIL_PARA": "equipe@example.com",
    "ALERTA_WEBHOOK_URL": "https://example.com/alerta",
}

# Pedidos HTTP e e-mails que os dublês receberam
pedidos = []
emails = []


# Telegram e webhook falsos, sem rede
def responder(pedido: httpx.Request) -> httpx.Response:
    pedidos.append(pedido)
    corpo = json.loads(pedido.content)

    # Telegram confirma com ok verdadeiro
    if pedido.url.host == "api.telegram.org":
        assert corpo["chat_id"] == "conversa-ficticia"
        assert "[ALERTA] portal:" in corpo["text"]
        return httpx.Response(200, json={"ok": True})

    # Webhook recebe só serviço, estado e texto
    assert pedido.url.host == "example.com"
    assert set(corpo) == {"servico", "estado", "texto"}
    assert corpo["servico"] == "portal"
    return httpx.Response(200, json={"ok": True})


# Servidor de e-mail falso, com a mesma cara do SMTP_SSL
class SmtpFalso:
    def __init__(self, host, porta, timeout=None, context=None):
        assert host == "smtp.example.com"
        assert porta == 465
        assert context is not None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def login(self, usuario, senha):
        assert usuario == "alertas@example.com"
        assert senha == "senha-ficticia"

    def send_message(self, mensagem):
        emails.append(mensagem)
        return {}


def main() -> None:
    cliente = httpx.Client(
        transport=httpx.MockTransport(responder), timeout=15)

    with tempfile.TemporaryDirectory() as pasta, cliente:
        arquivo = Path(pasta) / "estado-alertas.json"
        estado = alertas.ler_estado(arquivo)
        assert estado == {}

        # Bem, fora, fora, bem: alerta só nas mudanças
        for novo in ("no ar", "fora do ar", "fora do ar", "no ar"):
            canais = alertas.montar_canais(
                cliente, AMBIENTE, "portal", novo,
                fabrica_email=SmtpFalso)
            alertou = alertas.processar(
                "portal", novo, estado, canais)
            alertas.salvar_estado(arquivo, estado)
            print(f"{novo} -> {'alerta' if alertou else 'silêncio'}")

        # Estado final gravado e relido do arquivo
        assert alertas.ler_estado(arquivo) == {"portal": "no ar"}

    # Telegram e webhook nas duas mudanças: quatro pedidos
    assert len(pedidos) == 4, len(pedidos)
    print(f"Pedidos HTTP falsos: {len(pedidos)}")

    # Um e-mail por mudança, com o assunto combinado
    assert len(emails) == 2, len(emails)
    assunto = emails[0]["Subject"]
    assert assunto == "[ALERTA] estado mudou"
    print(f"Assunto do e-mail: {assunto}")


if __name__ == "__main__":
    main()
