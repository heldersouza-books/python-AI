# Fonte: capitulos/cap-05.md:313, 390, 401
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
def explicar_rede(texto, transporte=transporte_real):

    # Lê o nome do modelo do ambiente
    modelo = os.environ.get("MODELO_LOCAL", "").strip()

    # Sem modelo escolhido, não chama nada
    if not modelo:

        # Recusa clara, sem inventar resposta
        return "Sem LLM: confira o cálculo original."

    # Instrução fixa para o modelo local
    prompt = "Explique rede e broadcast a um leigo:\n"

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
        return "Sem LLM: confira o cálculo original."

    # Limpa as pontas do texto recebido
    texto_resp = str(texto_resp).strip()

    # Confere: texto presente e dentro do teto
    if not texto_resp or len(texto_resp) > 600:

        # Fora do combinado: recusa a resposta
        return "Sem LLM: confira o cálculo original."

    # Devolve a explicação conferida
    return texto_resp

# Resultado de exemplo da caixa de ferramentas
amostra = "Rede: 192.0.2.0/24\nBroadcast: 192.0.2.255"

# Acrescenta o total de endereços da rede
amostra += "\nTotal: 256 endereços"

# Só roda quando o arquivo é executado
if __name__ == "__main__":

    # Mostra a explicação em linguagem simples
    print(explicar_rede(amostra))
