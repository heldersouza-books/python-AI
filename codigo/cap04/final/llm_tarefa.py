# Fonte: capitulos/cap-04.md:425, 502, 513
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz ferramentas da biblioteca padrão
import json, os, re, urllib.request

# Endereço fixo do Ollama na própria máquina
ENDERECO = "http://127.0.0.1:11434/api/generate"

# Mascara e-mail antes de enviar ao modelo
def mascarar(texto):

    # Troca e-mail por uma marca fixa
    return re.sub(r"[\w.]+@[\w.]+", "[email]", texto)

# Envia o pedido ao Ollama local
def transporte_real(corpo):

    # Monta o pedido para o endereço fixo
    pedido = urllib.request.Request(ENDERECO, corpo)

    # Avisa que o corpo vai em JSON
    pedido.add_header("Content-Type", "application/json")

    # Abre a conexão com tempo limite de 30s
    with urllib.request.urlopen(pedido, timeout=30) as r:

        # Devolve os bytes da resposta
        return r.read()

# Tarefa do capítulo com o modelo local
def explicar_diferencas(texto, transporte=transporte_real):

    # Lê o nome do modelo do ambiente
    modelo = os.environ.get("MODELO_LOCAL", "").strip()

    # Sem modelo escolhido, não chama nada
    if not modelo:

        # Recusa clara, sem inventar resposta
        return "Sem LLM: use as três listas originais."

    # Instrução fixa para o modelo local
    prompt = "Explique à Marina, sem inventar:\n"

    # Acrescenta o texto já mascarado
    prompt += mascarar(texto)

    # Corpo do pedido: modelo e resposta inteira
    dados = {"model": modelo, "stream": False}

    # Acrescenta a instrução com o texto
    dados["prompt"] = prompt

    # Temperatura zero: resposta mais repetível
    dados["options"] = {"temperature": 0}

    # Tenta chamar o modelo local
    try:

        # Envia o JSON pelo transporte escolhido
        bruto = transporte(json.dumps(dados).encode())

        # Lê o JSON devolvido pelo modelo
        resposta = json.loads(bruto.decode())

        # Pega o texto da resposta, se houver
        texto_resp = resposta.get("response", "")

    # Modelo desligado ou resposta ilegível
    except (OSError, ValueError, AttributeError):

        # Volta ao dado original, sem chute
        return "Sem LLM: use as três listas originais."

    # Limpa as pontas do texto recebido
    texto_resp = str(texto_resp).strip()

    # Confere: texto presente e dentro do teto
    if not texto_resp or len(texto_resp) > 700:

        # Fora do combinado: recusa a resposta
        return "Sem LLM: use as três listas originais."

    # Devolve a explicação conferida
    return texto_resp

# Diferenças de exemplo, como as do capítulo
amostra = "Sumiram: orbital-pc01, orbital-srv02"

# Acrescenta quem apareceu na segunda lista
amostra += "\nApareceram: orbital-srv03, portal-teste"

# Acrescenta quem está nas duas listas
amostra += "\nNas duas: orbital-rt01, orbital-srv01"

# Só roda quando o arquivo é executado
if __name__ == "__main__":

    # Mostra a explicação para a Marina
    print(explicar_diferencas(amostra))
