# Fonte: capitulos/cap-15.md:302, 389, 415
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz JSON, ambiente e padrões de texto
import json, os, re

# Traz o pedido HTTP para o modelo local
from urllib.request import Request, urlopen

# Traz o contador das saídas repetidas
from collections import Counter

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



# Pedido fechado: explicar, sem propor comando
REGRA = "Aponte o divergente e o motivo, sem comandos."



# Define a comparação das saídas coletadas
def divergentes(modelo, mapa, transporte):

    # Mapa vazio não tem o que comparar
    if not mapa:

        # Devolve lista vazia e explicação vazia
        return [], ""

    # Saída mais comum entre os servidores da rodada
    comum = Counter(mapa.values()).most_common(1)[0][0]

    # Divergente é fato do código: saída fora do comum
    fora = sorted(h for h, s in mapa.items() if s != comum)

    # Uma linha por servidor: nome e saída coletada
    dado = "\n".join(f"{h}|{s}" for h, s in mapa.items())

    # Pede só a explicação ao modelo local
    texto = perguntar(modelo, REGRA, dado, transporte)

    # Servidores citados na explicação do modelo
    citados = set(re.findall(r'[\w.-]+', texto)) & set(mapa)

    # Explicação determinística, só com o cálculo
    padrao = ", ".join(fora) or "sem divergencia"

    # Explicação só serve citando exatamente os divergentes
    if texto and citados == set(fora):

        # Devolve divergentes do código e texto conferido
        return fora, texto[:240]

    # Qualquer desvio volta à explicação do código
    return fora, padrao

# Saídas fictícias já coletadas, parte um
MAPA = {"srv-a": "disco 40%", "srv-b": "disco 40%",

        # Servidor fictício divergente, parte dois
        "srv-c": "disco 91%"}



# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Modelo escolhido fora do código, no ambiente
    modelo = os.environ.get("MODELO_LOCAL", "")

    # Mostra a divergência; corrigir é passo humano
    print(divergentes(modelo, MAPA, transporte_real))
