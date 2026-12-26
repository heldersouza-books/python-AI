# Fonte: capitulos/cap-21.md:322, 353, 375, 401
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Avaliar o agente: código mede, LLM explica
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

# Placar por comparação exata; LLM não julga
def avaliar(casos, respostas, transporte):
    # Cada caso tem resposta esperada conhecida
    divergencias = []
    for caso in casos:
        # Normaliza caixa e espaços dos dois lados
        esperado = caso["esperado"].strip().lower()
        obtido = respostas.get(caso["id"], "")
        obtido = obtido.strip().lower()
        # Divergência guarda esperado e obtido
        if obtido != esperado:
            divergencias.append({
                "id": caso["id"],
                "esperado": mascarar(esperado),
                "obtido": mascarar(obtido)
                          or "(sem resposta)"})
    # Acertos saem da contagem, nunca do modelo
    acertos = len(casos) - len(divergencias)
    explicacao = "Sem divergências nos casos."

    # Com divergência, o LLM só levanta hipóteses
    if divergencias:
        try:
            # Prompt proíbe julgar e mudar o placar
            explicacao = transporte(
                "Explique hipóteses para estas "
                "divergências, sem julgar: "
                + json.dumps(divergencias,
                             ensure_ascii=False))
            # Vazia ou longa demais cai no reserva
            if not explicacao.strip():
                raise ValueError("explicação vazia")
            if len(explicacao) > 800:
                raise ValueError("explicação longa")
            explicacao = mascarar(explicacao.strip())
        except Exception:
            # Reserva honesta se o modelo falhar
            explicacao = ("Modelo indisponível; "
                          "revise a lista.")
    # Medir não libera: humano aprova o placar
    return {"acertos": acertos, "total": len(casos),
            "divergencias": divergencias,
            "explicacao": explicacao, "liberado": False}

# Exemplo executável sem rede, com dublê
if __name__ == "__main__":
    # Dois problemas conhecidos do laboratório
    casos = [{"id": "portal",
              "esperado": "reiniciar portal"},
             {"id": "vpn",
              "esperado": "não propor nada"}]
    # Respostas do agente: uma certa, uma errada
    respostas = {"portal": "Reiniciar portal",
                 "vpn": "reiniciar vpn"}
    # Dublê devolve explicação fixa, sem rede
    resultado = avaliar(
        casos, respostas,
        lambda p: "A vpn saudável não pedia ação.")
    print(json.dumps(resultado,
                     ensure_ascii=False, indent=2))
