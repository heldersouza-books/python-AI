# Fonte: capitulos/cap-10.md:381, 423, 445
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz a conversão para JSON
import json
# Traz a leitura do ambiente
import os
# Traz os padrões de máscara
import re
# Traz o pedido HTTP local
import urllib.request

# Endereço fixo do modelo local
ENDERECO = "http://127.0.0.1:11434/api/generate"

# Máscaras: e-mail, IP e segredo
MASCARAS = [(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL]"),
            (r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "[IP]"),
            (r"(?i)(senha|token)\s*[:=]\S+",
             r"\1=[SEGREDO]")]

# Mascara e limita o texto enviado
def mascarar(texto):
    # Aplica cada padrão, um por vez
    for padrao, marca in MASCARAS:
        # Troca o achado pela marca fixa
        texto = re.sub(padrao, marca, texto)
    # Devolve no máximo 4000 caracteres
    return texto[:4000]

# Transporte real: POST no Ollama local
def transporte_real(pedido):
    # Serializa o pedido em JSON
    dados = json.dumps(pedido).encode()
    # Monta o pedido p/ o endereço fixo
    req = urllib.request.Request(
        ENDERECO, data=dados, method="POST",
        headers={"Content-Type": "application/json"})
    # Chama com espera máxima de 60 s
    with urllib.request.urlopen(req, timeout=60) as r:
        # Lê a resposta e converte o JSON
        return json.loads(r.read())

# Pergunta ao modelo e confere a resposta
def perguntar(instrucao, dado, transporte):
    # Modelo escolhido fica no ambiente
    modelo = os.environ.get("MODELO_LOCAL", "")
    # Sem modelo definido, não chama nada
    if not modelo:
        # Devolve vazio: quem chama usa reserva
        return ""
    # Instrução fixa, dado mascarado, temp. 0
    pedido = {"model": modelo, "stream": False,
              "system": instrucao, "prompt": mascarar(dado),
              "options": {"temperature": 0}}
    # Chama o transporte real ou o dublê
    resposta = transporte(pedido)
    # Só aceita texto no campo response
    texto = resposta.get("response", "") \
        if isinstance(resposta, dict) else ""
    # Devolve texto limpo ou vazio
    return texto.strip() if isinstance(texto, str) else ""

# Instrução fixa: ordenar sem inventar achado
INSTRUCAO = (
    "Ordene os achados da auditoria do mais urgente ao "
    "menos urgente. Repita cada achado exatamente como "
    "recebido, com justificativa curta após ' - '.")

# Prioriza achados; quem decide é o humano
def priorizar(achados, transporte=transporte_real):
    # Reserva: ordem original, humano decide
    reserva = ("Sem priorização do modelo. "
               "Ordem original:\n"
               + "\n".join(achados))
    # Achados numerados viram o dado
    dado = "\n".join(achados)
    # Tenta perguntar ao modelo local
    try:
        # Dado vai mascarado pela função comum
        texto = perguntar(INSTRUCAO, dado, transporte)
    # Modelo fora do ar ou resposta ruim
    except (OSError, ValueError):
        # Devolve a reserva combinada
        return reserva
    # Confere se nenhum achado sumiu
    for achado in achados:
        # Achado faltando invalida a ordem
        if achado not in texto:
            # Devolve a reserva combinada
            return reserva
    # Devolve a ordem proposta e conferida
    return texto

# Roda só quando executado direto
if __name__ == "__main__":
    # Achados fictícios da auditoria
    achados = ["disco da raiz com pouco espaço",
        "serviço de backup parado", "muitos processos"]
    # Mostra a proposta ou a reserva
    print(priorizar(achados))
