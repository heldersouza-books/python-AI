# Fonte: capitulos/cap-22.md:263, 298, 328, 346
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# LLM cliente MCP: só leitura, com auditoria
import json, os, re, urllib.request

# Endereço local fixo do Ollama, sem opção
URL = "http://127.0.0.1:11434/api/generate"

# Máscara simples antes de qualquer texto sair
def mascarar(texto):
    # E-mail, IP e segredo nome=valor somem
    texto = re.sub(r"[\w.]+@[\w.]+", "[EMAIL]", texto)
    texto = re.sub(r"\d+\.\d+\.\d+\.\d+", "[IP]", texto)
    padrao = r"(?i)(token|senha)=\S+"
    return re.sub(padrao, r"\1=[...]", texto)

# Transporte real: POST para o Ollama local
def transporte_ollama(prompt):
    # Modelo do ambiente; temperatura zero
    corpo = {"model": os.environ["MODELO_LOCAL"],
             "prompt": prompt, "stream": False,
             "options": {"temperature": 0}}
    # Pedido só p/ a máquina, com timeout curto
    req = urllib.request.Request(
        URL, method="POST",
        data=json.dumps(corpo).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        # Só o campo de texto interessa
        return json.load(r)["response"]


# Ferramentas de leitura permitidas, lista fechada
PERMITIDAS = {"consultar_estado", "ler_logs"}

# Pergunta de estado usando só leitura MCP
def responder(pergunta, consentimento,
              ferramentas, transporte, auditoria):
    # Sem consentimento, nada é lido nem chamado
    if not consentimento:
        auditoria.append("recusa: sem consentimento")
        return {"resposta": None,
                "motivo": "sem consentimento"}
    # LLM propõe uma ferramenta da lista fechada
    escolha = transporte(
        "Escolha uma ferramenta de leitura "
        + str(sorted(PERMITIDAS)) + " para: "
        + mascarar(pergunta)
        + " Responda só o nome.").strip()
    # Código confere: fora da lista, não executa
    if escolha not in PERMITIDAS:
        auditoria.append(
            "recusa: ferramenta " + mascarar(escolha))
        return {"resposta": None,
                "motivo": "ferramenta recusada"}
    if escolha not in ferramentas:
        auditoria.append("recusa: sem ferramenta")
        return {"resposta": None,
                "motivo": "ferramenta ausente"}
    # Leitura roda uma vez e fica auditada
    dado = mascarar(str(ferramentas[escolha]()))
    auditoria.append("leitura: " + escolha)

    # LLM redige só a partir do dado lido
    try:
        texto = transporte(
            "Responda usando só este dado: "
            + dado).strip()
        # Vazia ou longa demais cai no reserva
        if not texto or len(texto) > 800:
            raise ValueError("resposta inválida")
    except Exception:
        # Reserva: mostra o dado, sem inventar
        texto = "Dado lido: " + dado
    # Entrega registrada; agir é decisão humana
    auditoria.append("resposta entregue")
    return {"ferramenta": escolha,
            "resposta": mascarar(texto)}

# Exemplo executável sem rede, com dublê
if __name__ == "__main__":
    # Ferramentas de leitura de mentira
    ferramentas = {
        "consultar_estado":
            lambda: "portal rodando, fila parada",
        "ler_logs": lambda: "sem erros recentes"}
    # Dublê: primeiro escolhe, depois redige
    respostas = iter([
        "consultar_estado",
        "O portal está rodando; a fila, parada."])
    auditoria = []
    # Roda com consentimento explícito
    resultado = responder(
        "Como está o portal?", True, ferramentas,
        lambda p: next(respostas), auditoria)
    print(json.dumps(
        {"resultado": resultado,
         "auditoria": auditoria},
        ensure_ascii=False, indent=2))
