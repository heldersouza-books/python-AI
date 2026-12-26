# Fonte: capitulos/cap-13.md:365, 452, 472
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



# Pedido fechado: redigir sem mudar os fatos
REGRA = "Redija o alerta em uma frase, sem mudar os fatos."



# Define a redação do texto do alerta
def redigir(modelo, servico, de, para, transporte):

    # Fato confirmado pelo código, antes da LLM
    fato = f"{servico}: {de} -> {para}"

    # Texto padrão do capítulo, sem depender da LLM
    padrao = f"[ALERTA] {fato}"

    # Pede só a redação ao modelo local
    texto = perguntar(modelo, REGRA, fato, transporte)

    # Serviço e os dois estados precisam estar no texto
    fatos_ok = all(x in texto for x in (servico, de, para))

    # Números citados pela redação do modelo
    do_texto = set(re.findall(r"\d+", texto))

    # Números que existem no fato confirmado
    do_fato = set(re.findall(r"\d+", fato))

    # Válido é fato presente e nenhum número novo
    valido = fatos_ok and do_texto <= do_fato

    # Texto curto, de uma linha e conferido, serve
    if valido and len(texto) <= 240 and "\n" not in texto:

        # Devolve a redação conferida, sem enviar nada
        return texto

    # Qualquer desvio volta ao texto determinístico
    return padrao

# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Modelo escolhido fora do código, no ambiente
    modelo = os.environ.get("MODELO_LOCAL", "")

    # Mostra o texto; enviar ao canal é passo humano
    print(redigir(modelo, "portal", "no ar",

                  # Estado novo e transporte real
                  "fora do ar", transporte_real))
