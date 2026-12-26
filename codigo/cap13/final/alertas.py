# Fonte: capitulos/cap-13.md:71, 124, 166, 192, 245
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# import explícito em capitulos/cap-13.md:67
import json
# import explícito em capitulos/cap-13.md:67
import smtplib
# import explícito em capitulos/cap-13.md:67
import ssl
# import explícito em capitulos/cap-13.md:67
from email.message import EmailMessage

# import explícito em capitulos/cap-13.md:67
import httpx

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

    # Devolve o mapa serviço para estado
    return dados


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

# Define o envio pelo Telegram
def enviar_telegram(cliente, token: str,

                    # Conversa e texto do alerta
                    chat_id: str, texto: str) -> None:

    # Posta no método sendMessage do robô
    resposta = cliente.post(

        # O token vai no endereço, sem imprimir
        f"https://api.telegram.org/bot{token}"

        # Nome do método de envio
        "/sendMessage",

        # Corpo JSON com conversa e texto
        json={"chat_id": chat_id,

              # Texto curto do alerta
              "text": texto})

    # Erro HTTP vira exceção tratável
    resposta.raise_for_status()

    # Converte a resposta JSON
    dados = resposta.json()

    # O Telegram confirma com ok verdadeiro
    if not isinstance(dados, dict) \
            or dados.get("ok") is not True:

        # Sem confirmação, trata como falha
        raise ValueError("Telegram não confirmou")

# Define o envio por webhook genérico
def enviar_webhook(cliente, url: str,

                   # Dados do alerta em JSON
                   dados: dict) -> None:

    # Webhook de verdade só por https
    if not url.startswith("https://"):

        # Recusa endereço sem criptografia
        raise ValueError("webhook sem https")

    # Posta o JSON no endereço combinado
    resposta = cliente.post(url, json=dados)

    # Erro HTTP vira exceção tratável
    resposta.raise_for_status()

# Define o envio do e-mail por SMTP seguro
def enviar_email(config: dict, texto: str,

                 # Fábrica trocável para o teste local
                 fabrica=None) -> None:

    # Cria a mensagem vazia
    mensagem = EmailMessage()

    # Remetente, destinatário e assunto
    mensagem["From"] = config["de"]

    # Quem recebe o alerta
    mensagem["To"] = config["para"]

    # Assunto curto, sem segredo
    mensagem["Subject"] = "[ALERTA] estado mudou"

    # Corpo em texto simples
    mensagem.set_content(texto + "\n")

    # Contexto que confere o certificado
    contexto = ssl.create_default_context()

    # Abre a conexão e fecha ao sair
    with fabrica(config["host"], 465,

                 # Tempo limite e certificado conferido
                 timeout=15, context=contexto) as smtp:

        # Entra com usuário e senha do ambiente
        smtp.login(config["usuario"],

                   # Senha de aplicativo, sem imprimir
                   config["senha"])

        # Entrega a mensagem ao servidor
        recusados = smtp.send_message(mensagem)

    # Dicionário com recusas não é sucesso
    if recusados:

        # Avisa sem mostrar endereço nenhum
        raise ValueError("e-mail recusado")

# Define o processamento de uma observação
def processar(servico: str, novo: str,

              # Estado guardado e canais de envio
              estado: dict, canais: list) -> bool:

    # Estado precisa ser um dos conhecidos
    if novo not in ESTADOS:

        # Recusa estado inventado ou com erro
        raise ValueError("estado desconhecido")

    # Pega o estado anterior, se houver
    antigo = estado.get(servico)

    # Sem mudança que mereça alerta, silêncio
    if not deve_alertar(antigo, novo):

        # Registra a linha de base mesmo assim
        estado[servico] = novo

        # Nenhum alerta foi enviado
        return False

    # Monta o texto uma vez para todos
    texto = montar_texto(servico, antigo, novo)

    # Tenta cada canal, guardando as falhas
    falhas = 0

    # Percorre os canais configurados
    for canal in canais:

        # Tenta enviar por este canal
        try:

            # Chama a função do canal
            canal(texto)

        # Falha de um canal não cala os outros
        except (ValueError, OSError,

                # Falha HTTP ou do e-mail
                httpx.HTTPError,

                # Erro do servidor de e-mail
                smtplib.SMTPException):

            # Conta a falha, sem mostrar segredo
            falhas += 1

    # Se algum canal falhou, não marca como avisado
    if falhas:

        # Próxima rodada tenta de novo
        raise RuntimeError("canal de alerta falhou")

    # Só depois do sucesso guarda o novo estado
    estado[servico] = novo

    # Alerta enviado e registrado
    return True
