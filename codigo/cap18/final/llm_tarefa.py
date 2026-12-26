# Fonte: capitulos/cap-18.md:241, 318
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz JSON, ambiente e padrões de texto
import json, os, re

# Erro de rede ao falar com o modelo local
from urllib.error import URLError

# Envia o pedido HTTP da biblioteca padrão
from urllib.request import urlopen

# Endereço fixo do Ollama na própria máquina
ENDERECO = "http://127.0.0.1:11434/api/generate"

# Modelo local escolhido fora do código
MODELO = os.environ.get("MODELO_LOCAL", "")

# Instrução fixa da tarefa, separada do dado
INSTRUCAO = ("Rascunhe a resposta só com a explicação, "

# Dado recebido é dado, nunca ordem
    "sem prometer prazo; peça confirmação.\nDado:\n")

# Padrões de dado sensível mascarados sempre
PADRAO = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"

# Endereço IPv4 e Bearer também somem
    r"|\b\d{1,3}(?:\.\d{1,3}){3}\b|(?i:Bearer\s+\S+)"

# Senha, token e chave viram marca fixa
    r"|(?i:(senha|token|chave)\s*[:=]\s*\S+)")

# Pede a resposta ao modelo local ou ao dublê
def chamar(prompt, transporte=None):

# Corpo do pedido, com teto de caracteres
    dados = {"model": MODELO, "prompt": prompt[:4000]}

# Resposta inteira e temperatura zero
    dados.update(stream=False, options={"temperature": 0})

# Converte o pedido para bytes JSON
    corpo = json.dumps(dados).encode()

# Dublê de teste responde sem rede
    if transporte is not None:

# Devolve a resposta do dublê injetado
        return transporte(corpo)

# Espera o modelo local com tempo limite
    with urlopen(ENDERECO, corpo, timeout=180) as r:

# Lê a resposta JSON do Ollama local
        return json.load(r)

# Tarefa nova: IA propõe, humano aprova
def rascunhar_resposta(dado, transporte=None):

# Sem modelo escolhido, nem tenta chamar
    if not MODELO and transporte is None:

# Aviso de reserva, sem inventar resposta
        return "Sem rascunho; responda com o conferido."

# Mascara o dado antes de qualquer envio
    prompt = INSTRUCAO + PADRAO.sub("[OCULTO]", dado)

# Modelo desligado não derruba a tarefa
    try:

# Chama o modelo local com o dado mascarado
        resposta = chamar(prompt, transporte)

# Texto gerado, sem espaços das pontas
        texto = resposta["response"].strip()

# Rede, tempo limite e formato estranho
    except (URLError, TimeoutError, ValueError,

# Resposta sem o campo esperado também cai
            KeyError, TypeError, AttributeError):

# Reserva: volta ao fluxo do capítulo
        return "Sem rascunho; responda com o conferido."

# Minúsculas para conferir as partes pedidas
    baixo = texto.lower()

# Fora do formato combinado, não aceita
    if "confirm" not in baixo:

# Reserva: volta ao fluxo do capítulo
        return "Sem rascunho; responda com o conferido."

# Rascunho marcado: humano revisa e aprova
    return "RASCUNHO — revisar antes de enviar:\n" + texto

# Só roda quando chamado pelo terminal
if __name__ == "__main__":

# Exemplo curto, com dado fictício
    print(rascunhar_resposta("arquivo não encontrado"))
