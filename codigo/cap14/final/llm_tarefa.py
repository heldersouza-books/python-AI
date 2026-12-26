# Fonte: capitulos/cap-14.md:358, 445, 471
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz JSON, ambiente e padrões de texto
import json, os, re

# Traz o pedido HTTP para o modelo local
from urllib.request import Request, urlopen

# Endereço fixo do Ollama na própria máquina
URL = "http://127.0.0.1:11434/api/generate"

# Avisa que o corpo do pedido vai em JSON
CAB = {"Content-Type": "application/json"}



# Define a máscara antes de qualquer envio
def mascarar(texto):

    # E-mail vira marca fixa, sem o endereço
    texto = re.sub(r"[\w.+-]+@[\w.-]+", "[EMAIL]", texto)

    # Senha e token viram marca fixa também
    return re.sub(r"(?i)(senha|token)=\S+", "[DADO]", texto)



# Define o envio real ao Ollama local
def transporte_real(corpo):

    # Posta no endereço fixo, com tempo limite
    with urlopen(Request(URL, corpo, CAB), timeout=30) as r:

        # Devolve os bytes da resposta do modelo
        return r.read()



# Define a pergunta ao modelo local
def perguntar(modelo, regra, dado, transporte):

    # Monta o corpo com modelo, regra e sem fluxo
    corpo = dict(model=modelo, system=regra, stream=False)

    # O dado vai mascarado, marcado como dado
    corpo["prompt"] = mascarar(dado)

    # Temperatura zero: menos invenção na resposta
    corpo["options"] = {"temperature": 0}

    # Tenta perguntar; falha vira texto vazio
    try:

        # Envia pelo transporte recebido e guarda bytes
        bruto = transporte(json.dumps(corpo).encode())

        # Lê o campo de resposta e corta as pontas
        return json.loads(bruto).get("response", "").strip()

    # Sem rede, JSON quebrado ou formato errado
    except (OSError, ValueError, AttributeError):

        # Texto vazio aciona o caminho determinístico
        return ""



# Pedido fechado: só os três campos combinados
REGRA = "Extraia JSON com periodo, total e vencimento."



# Define a extração dos campos do portal
def extrair(modelo, texto, transporte):

    # Pede os campos ao modelo, só lendo o texto
    resposta = perguntar(modelo, REGRA, texto, transporte)

    # Tenta ler a resposta como JSON
    try:

        # Converte o JSON em dados do Python
        dados = json.loads(resposta)

    # Resposta que não é JSON vira mapa vazio
    except ValueError:

        # Sem dado aproveitável, tudo fica para conferir
        dados = {}

    # JSON que não é objeto também não serve
    dados = dados if isinstance(dados, dict) else {}

    # Começa com nenhum campo aceito ainda
    campos = {}

    # Percorre só os campos combinados, um a um
    for campo in ("periodo", "total", "vencimento"):

        # Valor citado, sempre tratado como texto
        valor = str(dados.get(campo, ""))

        # Só serve valor que aparece no texto extraído
        ok = bool(valor) and valor in texto

        # Campo inventado fica vazio para preencher à mão
        campos[campo] = valor if ok else ""

    # Devolve os campos para conferência humana
    return campos

# Texto fictício já extraído da tela do portal
TEXTO = "Período: março de 2026. Total: R$ 120,00. "

# Continuação do texto fictício, com vencimento
TEXTO += "Vencimento: 10/04/2026."

# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Modelo escolhido fora do código, no ambiente
    modelo = os.environ.get("MODELO_LOCAL", "")

    # Mostra os campos; clicar e enviar é humano
    print(extrair(modelo, TEXTO, transporte_real))
