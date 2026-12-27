"""alertas.py — Capítulo 13: Central de alertas.

Recebe serviço e estado, compara com o último estado guardado e avisa
Telegram, e-mail e webhook só quando o estado muda. Segredos vêm só do
ambiente. O estado novo só é gravado depois que todos os canais
confirmam; falha de canal sai com código um e não marca como avisado.
"""

import argparse
import json
import os
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path

import httpx


# Arquivo com o último estado de cada serviço
ARQUIVO_ESTADO = Path("estado-alertas.json")

# Estados conhecidos do monitor
ESTADOS = ("no ar", "fora do ar")

# Teto do texto do alerta
MAX_TEXTO = 1000

# Variáveis obrigatórias do ambiente, sem os valores
OBRIGATORIAS = (
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_CHAT_ID",
    "SMTP_HOST",
    "SMTP_USER",
    "SMTP_PASSWORD",
    "ALERTA_EMAIL_DE",
    "ALERTA_EMAIL_PARA",
)


# Define a leitura do estado guardado
def ler_estado(caminho=ARQUIVO_ESTADO) -> dict:

    # Sem arquivo, ainda não há estado
    if not caminho.exists():

        # Começa com o mapa vazio
        return {}

    # Lê o texto do arquivo em UTF-8
    texto = caminho.read_text(encoding="utf-8")

    # Converte o JSON em dados Python
    dados = json.loads(texto)

    # O conteúdo precisa ser um objeto
    if not isinstance(dados, dict):

        # Avisa que o arquivo está inválido
        raise ValueError("estado inválido")

    # Cada estado guardado precisa ser conhecido
    for servico, estado in dados.items():
        if not isinstance(servico, str) or estado not in ESTADOS:
            raise ValueError("estado inválido")

    # Devolve o mapa serviço para estado
    return dados


# Define a gravação do estado, só do dono
def salvar_estado(caminho, estado: dict) -> None:

    # Texto JSON legível, com acentos
    texto = json.dumps(estado, ensure_ascii=False, indent=2) + "\n"

    # Cria ou troca o arquivo já com permissão fechada
    descritor = os.open(
        caminho, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)
    caminho.chmod(0o600)


# Define se a mudança merece alerta
def deve_alertar(antigo, novo: str) -> bool:

    # Estado igual ao anterior: silêncio
    if antigo == novo:

        # Não alerta repetição
        return False

    # Primeira vez e tudo bem: só registra
    if antigo is None and novo == "no ar":

        # Linha de base, sem alerta
        return False

    # Mudou, ou já nasceu fora: alerta
    return True


# Monta o texto curto do alerta, sem dado pessoal
def montar_texto(servico: str, antigo, novo: str) -> str:
    servico = servico.strip()
    if not servico or len(servico) > 80 or "\n" in servico:
        raise ValueError("nome de serviço inválido")
    anterior = antigo if antigo in ESTADOS else "sem registro"
    return f"[ALERTA] {servico}: {anterior} -> {novo}"[:MAX_TEXTO]


# Define o envio pelo Telegram
def enviar_telegram(cliente, token: str, chat_id: str,
                    texto: str) -> None:

    # Posta no método sendMessage do robô; o token vai no endereço
    resposta = cliente.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": texto})

    # Erro HTTP vira exceção tratável
    resposta.raise_for_status()

    # O Telegram confirma com ok verdadeiro
    dados = resposta.json()
    if not isinstance(dados, dict) or dados.get("ok") is not True:
        raise ValueError("Telegram não confirmou")


# Define o envio por webhook genérico
def enviar_webhook(cliente, url: str, dados: dict) -> None:

    # Webhook de verdade só por https
    if not url.startswith("https://"):
        raise ValueError("webhook sem https")

    # Posta só serviço, estado e texto em JSON
    resposta = cliente.post(url, json=dados)

    # Erro HTTP vira exceção tratável
    resposta.raise_for_status()


# Define o envio do e-mail por SMTP seguro
def enviar_email(config: dict, texto: str, fabrica=None) -> None:

    # Sem fábrica de teste, usa o SMTP com TLS direto
    if fabrica is None:
        fabrica = smtplib.SMTP_SSL

    # Remetente, destinatário e assunto curto, sem segredo
    mensagem = EmailMessage()
    mensagem["From"] = config["de"]
    mensagem["To"] = config["para"]
    mensagem["Subject"] = "[ALERTA] estado mudou"
    mensagem.set_content(texto + "\n")

    # Contexto que confere o certificado do servidor
    contexto = ssl.create_default_context()

    # Abre a conexão criptografada e fecha ao sair
    with fabrica(config["host"], 465, timeout=15,
                 context=contexto) as smtp:

        # Entra com usuário e senha de aplicativo do ambiente
        smtp.login(config["usuario"], config["senha"])

        # Entrega a mensagem ao servidor
        recusados = smtp.send_message(mensagem)

    # Dicionário com recusas não é sucesso
    if recusados:
        raise ValueError("e-mail recusado")


# Define o processamento de uma observação
def processar(servico: str, novo: str, estado: dict,
              canais: list) -> bool:

    # Estado precisa ser um dos conhecidos
    if novo not in ESTADOS:
        raise ValueError("estado desconhecido")

    # Pega o estado anterior, se houver
    antigo = estado.get(servico)

    # Sem mudança que mereça alerta, silêncio
    if not deve_alertar(antigo, novo):

        # Registra a linha de base mesmo assim
        estado[servico] = novo
        return False

    # Monta o texto uma vez para todos os canais
    texto = montar_texto(servico, antigo, novo)

    # Um canal quebrado não cala os outros
    falhas = 0
    for canal in canais:
        try:
            canal(texto)
        except (ValueError, OSError, httpx.HTTPError,
                smtplib.SMTPException):
            falhas += 1

    # Se algum canal falhou, não marca como avisado
    if falhas:
        raise RuntimeError("canal de alerta falhou")

    # Só depois do sucesso guarda o novo estado
    estado[servico] = novo
    return True


# Monta os canais a partir dos segredos do ambiente
def montar_canais(cliente, ambiente, servico: str, novo: str,
                  fabrica_email=None) -> list:

    # Faltando alguma, avisa só os nomes
    faltando = [nome for nome in OBRIGATORIAS
                if not ambiente.get(nome)]
    if faltando:
        raise ValueError(
            "faltam variáveis: " + ", ".join(faltando))

    # Configuração do e-mail, montada do ambiente
    config_email = {
        "host": ambiente["SMTP_HOST"],
        "usuario": ambiente["SMTP_USER"],
        "senha": ambiente["SMTP_PASSWORD"],
        "de": ambiente["ALERTA_EMAIL_DE"],
        "para": ambiente["ALERTA_EMAIL_PARA"],
    }

    # Telegram e e-mail sempre; webhook é opcional
    canais = [
        lambda texto: enviar_telegram(
            cliente, ambiente["TELEGRAM_BOT_TOKEN"],
            ambiente["TELEGRAM_CHAT_ID"], texto),
        lambda texto: enviar_email(
            config_email, texto, fabrica=fabrica_email),
    ]
    url_webhook = ambiente.get("ALERTA_WEBHOOK_URL", "")
    if url_webhook:
        canais.append(lambda texto: enviar_webhook(
            cliente, url_webhook,
            {"servico": servico, "estado": novo, "texto": texto}))

    return canais


# Programa principal: serviço e estado como argumentos
def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Alerta só quando o estado do serviço muda.")
    parser.add_argument("servico", help="nome do serviço monitorado")
    parser.add_argument("estado", choices=ESTADOS,
                        help="estado observado agora")
    parser.add_argument("--arquivo-estado", type=Path,
                        default=ARQUIVO_ESTADO,
                        help="arquivo JSON com o último estado")
    args = parser.parse_args(argv)

    try:
        estado = ler_estado(args.arquivo_estado)
        antigo = estado.get(args.servico)

        # Sem mudança, silêncio e nem pede segredo
        if not deve_alertar(antigo, args.estado):
            estado[args.servico] = args.estado
            salvar_estado(args.arquivo_estado, estado)
            return 0

        # Mudou: sem segredo no ambiente, avisa só os nomes
        faltando = [nome for nome in OBRIGATORIAS
                    if not os.environ.get(nome)]
        if faltando:
            print("faltam variáveis: " + ", ".join(faltando),
                  file=sys.stderr)
            return 1

        # Monta os canais e avisa todos, sem proxy do ambiente
        with httpx.Client(timeout=15, trust_env=False) as cliente:
            canais = montar_canais(
                cliente, os.environ, args.servico, args.estado)
            processar(args.servico, args.estado, estado, canais)

        # Grava só após o sucesso de todos os canais
        salvar_estado(args.arquivo_estado, estado)
        return 0

    except ValueError as erro:

        # Nome de variável que falta pode ser mostrado
        if str(erro).startswith("faltam variáveis:"):
            print(str(erro), file=sys.stderr)
        else:
            print(type(erro).__name__, file=sys.stderr)
        return 1

    except (OSError, RuntimeError, httpx.HTTPError) as erro:

        # Só o tipo: a mensagem pode conter o token
        print(type(erro).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
