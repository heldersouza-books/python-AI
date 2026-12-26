# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: fundamentos/fund-04.md:91,107-127,166,178,205.
# Revisão semântica humana pendente.

# Converte o pedido e a resposta em JSON
import json

# Lê o nome do modelo do ambiente
import os

# Erros HTTP do pedido, para tratar depois
import urllib.error

# Faz o pedido HTTP com a biblioteca padrão
import urllib.request

# Endereço fixo do Ollama na própria máquina
ENDERECO = "http://127.0.0.1:11434/api/generate"

# Diz se a palavra tem quatro octetos IPv4 válidos
def eh_ip(palavra):

    # IP tem quatro partes separadas por ponto
    partes = palavra.split(".")

    # Sem quatro partes, não é IP
    if len(partes) != 4:

        # Devolve que não é IP
        return False

    # Confere parte por parte
    for parte in partes:

        # Parte que não é só dígito quebra o IP
        if not parte.isdigit():

            # Devolve que não é IP
            return False

        # Octeto IPv4 precisa estar entre zero e 255
        if not 0 <= int(parte) <= 255:

            # Faixa impossível não é endereço IPv4
            return False

    # Quatro partes de dígitos: é IP
    return True

# Esconde dado sensível do texto, sem regex
def mascarar(texto):

    # Guarda as palavras já tratadas
    tratadas = []

    # Examina uma palavra de cada vez
    for palavra in texto.split():

        # Tira pontuação das pontas p/ conferir
        limpa = palavra.strip(",.;:()")

        # Palavra com @ e ponto vira marca
        if "@" in limpa and "." in limpa:

            # E-mail não vai para o modelo
            tratadas.append("[EMAIL]")

        # Valor depois de senha= ou password=
        elif limpa.lower().startswith("senha=") \
                or limpa.lower().startswith("password="):

            # A senha vira marca fixa
            tratadas.append("senha=[SENHA]")

        # Endereço IPv4 vira marca fixa
        elif eh_ip(limpa):

            # O IP não vai para o modelo
            tratadas.append("[IP]")

        # Palavra comum passa como está
        else:

            # Guarda a palavra original
            tratadas.append(palavra)

    # Junta as palavras com um espaço só
    return " ".join(tratadas)

# Envia o pedido ao Ollama e lê a resposta
def transporte_real(corpo, timeout):

    # Transforma o corpo em bytes JSON
    dados = json.dumps(corpo).encode("utf-8")

    # Monta o pedido POST para o endereço fixo
    pedido = urllib.request.Request(
        ENDERECO, data=dados, method="POST",
        headers={"Content-Type": "application/json"})

    # Abre a conexão com tempo limite
    resposta_http = urllib.request.urlopen(
        pedido, timeout=timeout)

    # Lê a resposta e fecha a conexão
    with resposta_http as resp:

        # Converte o JSON recebido em dicionário
        return json.loads(resp.read().decode("utf-8"))

# Pergunta ao modelo local e devolve o texto
def chamar_llm(pergunta, modelo=None,
               transporte=None, timeout=120):

    # Sem modelo dado, usa o do ambiente
    modelo = modelo or os.environ.get("MODELO_LOCAL", "")

    # Sem modelo definido, para com aviso
    if not modelo:

        # Erro claro em vez de pedido vazio
        raise ValueError("Defina MODELO_LOCAL.")

    # Corpo do pedido, já com a máscara
    corpo = {

        # Nome do modelo baixado no Ollama
        "model": modelo,

        # Pergunta mascarada antes de enviar
        "prompt": mascarar(pergunta),

        # Resposta inteira de uma vez só
        "stream": False,

        # Temperatura zero: menos invenção
        "options": {"temperature": 0},
    }

    # Usa o transporte dado ou o de verdade
    enviar = transporte or transporte_real

    # Envia e recebe a resposta do modelo
    resposta = enviar(corpo, timeout)

    # A resposta precisa ser um dicionário
    if not isinstance(resposta, dict):

        # Formato estranho não vira texto
        raise ValueError("Resposta inesperada.")

    # Pega o texto gerado pelo modelo
    texto = resposta.get("response")

    # Texto vazio ou ausente é erro
    if not isinstance(texto, str) or not texto.strip():

        # Avisa em vez de devolver vazio
        raise ValueError("Modelo sem texto.")

    # Devolve o texto sem espaços nas pontas
    return texto.strip()
