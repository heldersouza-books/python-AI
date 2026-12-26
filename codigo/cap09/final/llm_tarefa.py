# Fonte: capitulos/cap-09.md:390, 432, 454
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

# Instrução fixa: texto só com número dado
INSTRUCAO = (
    "Escreva um resumo executivo curto do mês "
    "em português, usando somente os valores "
    "recebidos. Cite o TOTAL exatamente como "
    "recebido. Não invente número nem causa.")

# Resume o mês; quem calcula é o código
def resumir_mes(despesas, transporte=transporte_real):
    # Total calculado pelo código, não pela IA
    total = sum(valor for _, valor in despesas)
    # Linhas com categoria e valor
    linhas = [f"{c}: R$ {v}" for c, v in despesas]
    # Dado inclui o total já calculado
    dado = "\n".join(linhas + [f"TOTAL: R$ {total}"])
    # Reserva: total do código, sem enfeite
    reserva = (f"Total do mês: R$ {total}. "
               "Confira a planilha e o PDF.")
    # Tenta perguntar ao modelo local
    try:
        # Dado vai mascarado pela função comum
        texto = perguntar(INSTRUCAO, dado, transporte)
    # Modelo fora do ar ou resposta ruim
    except (OSError, ValueError):
        # Devolve a reserva combinada
        return reserva
    # Sem o total exato, o texto é descartado
    if f"R$ {total}" not in texto:
        # Devolve a reserva combinada
        return reserva
    # Devolve o resumo conferido
    return texto

# Roda só quando executado direto
if __name__ == "__main__":
    # Despesas fictícias do mês
    despesas = [("Papelaria", 320), ("Transporte", 540),
                ("Software", 380)]
    # Mostra o resumo ou a reserva
    print(resumir_mes(despesas))
