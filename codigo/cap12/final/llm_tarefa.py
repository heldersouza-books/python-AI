# Fonte: capitulos/cap-12.md:553, 640, 666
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



# Formato fechado do agrupamento pedido
REGRA = "Resuma e agrupe: uma linha TEMA|id,id por tema."



# Define o agrupamento dos chamados de hoje
def agrupar(modelo, itens, transporte):

    # Conjunto de códigos que existem de verdade
    ids = {i for i, _, _ in itens}

    # Uma linha por chamado: código, título e status
    dado = "\n".join(f"{i}|{t}|{s}" for i, t, s in itens)

    # Pede temas e códigos ao modelo local
    resposta = perguntar(modelo, REGRA, dado, transporte)

    # Começa sem grupo e sem código aproveitado
    grupos, usados = [], set()

    # Percorre cada linha de tema da resposta
    for linha in resposta.splitlines():

        # Separa o tema da lista de códigos citados
        tema, _, lista = linha.partition("|")

        # Só códigos no formato do capítulo são lidos
        brutos = set(re.findall(r"CH-\d+", lista))

        # Código inventado ou repetido fica de fora
        bons = [x for x in brutos if x in ids - usados]

        # Tema sem código válido não vira grupo
        if tema.strip() and bons:

            # Guarda o tema com os códigos conferidos
            grupos.append((tema.strip(), sorted(bons)))

            # Marca os códigos já usados neste tema
            usados.update(bons)

    # Quem ficou sem tema aparece para conferência
    return grupos + [("sem tema", sorted(ids - usados))]

# Chamados fictícios que mudaram hoje, parte um
ITENS = [("CH-101", "Impressora", "aberto"),

         # Chamado fictício de outro tema, parte dois
         ("CH-102", "VPN lenta", "aberto"),

         # Chamado fictício do primeiro tema, parte três
         ("CH-103", "Impressora", "aberto")]



# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Modelo escolhido fora do código, no ambiente
    modelo = os.environ.get("MODELO_LOCAL", "")

    # Mostra os grupos; responder chamado é humano
    print(agrupar(modelo, ITENS, transporte_real))
