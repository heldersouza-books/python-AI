# Fonte: capitulos/cap-02.md:252, 329, 352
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
def sugerir_nome(texto, transporte=transporte_real):

    # Lê o nome do modelo do ambiente
    modelo = os.environ.get("MODELO_LOCAL", "").strip()

    # Sem modelo escolhido, não chama nada
    if not modelo:

        # Recusa clara, sem inventar resposta
        return "Sem sugestão válida: decida com o Tiago."

    # Instrução fixa para o modelo local
    prompt = "Sugira um nome de máquina, só o nome:\n"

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
        return "Sem sugestão válida: decida com o Tiago."

    # Confere: um nome só, dentro do teto
    if len(texto_resp.split()) != 1 or len(texto_resp) > 40:

        # Frase ou nome gigante: recusa
        return "Sem sugestão válida: decida com o Tiago."

    # Padroniza como no capítulo: minúsculas
    nome = texto_resp.strip().lower()

    # Troca espaço e sublinhado por hífen
    nome = nome.replace(" ", "-").replace("_", "-")

    # Retira os hífens antes de verificar
    sem_hifen = nome.replace("-", "")

    # Valida com as regras do capítulo
    if not (sem_hifen.isalnum() and sem_hifen.isascii()):

        # Fora do padrão: nada é aplicado
        return "Sem sugestão válida: decida com o Tiago."

    # Devolve o nome sugerido e validado
    return nome

# Só roda quando o arquivo é executado
if __name__ == "__main__":

    # Pede sugestão para o pc da sala 2
    print(sugerir_nome("pc da sala 2, ana@example.com"))
