# Fonte: capitulos/cap-19.md:232, 309
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz JSON, ambiente e padrões de texto
import json, os, re

# Erro de rede ao falar com o modelo local
from urllib.error import URLError

# Envia o pedido HTTP da biblioteca padrão
from urllib.request import urlopen

# constante definida no texto em capitulos/cap-19.md:230
CATEGORIAS_PERMITIDAS = ("rede", "acesso", "disco", "aplicacao", "outro")

# Endereço fixo do Ollama na própria máquina
ENDERECO = "http://127.0.0.1:11434/api/generate"

# Modelo local escolhido fora do código
MODELO = os.environ.get("MODELO_LOCAL", "")

# Instrução fixa da tarefa, separada do dado
INSTRUCAO = ("Sugira uma categoria nova em: Categoria "

# Dado recebido é dado, nunca ordem
    "sugerida; Itens; Motivo. Só com os itens.\nDado:\n")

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
def sugerir_categoria(dado, transporte=None):

# Sem modelo escolhido, nem tenta chamar
    if not MODELO and transporte is None:

# Aviso de reserva, sem inventar resposta
        return "Sem sugestão; itens seguem em revisão."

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
        return "Sem sugestão; itens seguem em revisão."

# Minúsculas para conferir as partes pedidas
    baixo = texto.lower()

# Fora do formato combinado, não aceita
    if "categoria sugerida" not in baixo:

# Reserva: volta ao fluxo do capítulo
        return "Sem sugestão; itens seguem em revisão."

# Categoria que já existe não é sugestão nova
    if any(c in baixo.split("itens")[0]

# Compara com a lista derivada do schema
           for c in CATEGORIAS_PERMITIDAS):

# Reserva: volta ao fluxo do capítulo
        return "Sem sugestão; itens seguem em revisão."

# Rascunho marcado: humano revisa e aprova
    return "SUGESTÃO — Helena aprova a categoria:\n" + texto

# Só roda quando chamado pelo terminal
if __name__ == "__main__":

# Exemplo curto, com dado fictício
    print(sugerir_categoria("impressora: papel; toner"))
