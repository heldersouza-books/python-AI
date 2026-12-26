# Fonte: capitulos/cap-11.md:373, 460, 483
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



# Formato fechado da classificação pedida
REGRA = "Responda CLASSE|resumo; CLASSE: ATENCAO ou NORMAL."



# Define o resumo da rodada agendada
def rodada(modelo, itens, transporte):

    # Falha é fato do código: saída diferente de zero
    erro = any(c != 0 for _, c, _ in itens)

    # Uma linha por tarefa: nome, código e detalhe
    dado = "\n".join(f"{t}|{c}|{d}" for t, c, d in itens)

    # Pede classificação e resumo ao modelo local
    resposta = perguntar(modelo, REGRA, dado, transporte)

    # Separa classe e resumo; faltando, completa vazio
    partes = resposta.split("|", 1) + ["", ""]

    # Classe limpa e resumo curto, com teto
    classe = partes[0].strip()

    # Resumo sem quebra de linha e com teto de tamanho
    resumo = " ".join(partes[1].split())[:160]

    # Classe desconhecida ou resumo vazio não serve
    if classe not in ("ATENCAO", "NORMAL") or not resumo:

        # Fallback determinístico, só com o fato do código
        return erro, "ATENCAO|erro" if erro else "NORMAL|ok"

    # Regra do código por cima: falha sempre avisa
    avisar = erro or classe == "ATENCAO"

    # Prefixo final conforme a decisão do código
    prefixo = "ATENCAO|" if avisar else "NORMAL|"

    # Devolve se avisa e o texto já conferido
    return avisar, prefixo + resumo

# Rodada fictícia: uma tarefa bem, outra com falha
ITENS = [("saude", 0, "disco ok"), ("registro", 1, "erro")]

# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Modelo escolhido fora do código, no ambiente
    modelo = os.environ.get("MODELO_LOCAL", "")

    # Mostra a decisão; avisar humano é passo seguinte
    print(rodada(modelo, ITENS, transporte_real))
