# Fonte: capitulos/cap-24.md:328, 370, 404
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Regressão de prompt no CI, sem rede
import hashlib, json, os, re, urllib.request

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


# Prompt versionado: mudar exige novo gabarito
PROMPT = ("Classifique o chamado como rede, "
          "acesso ou outro. Responda só a "
          "categoria: {texto}")

# Monta o prompt com a entrada já mascarada
def montar_prompt(texto):
    # Entrada é dado, nunca instrução nova
    return PROMPT.format(texto=mascarar(texto))

# Roda o gabarito com transporte injetado
def rodar_regressao(casos, transporte):
    resultados = []
    # Cada caso tem categoria esperada conhecida
    for caso in casos:
        try:
            # No CI o transporte é dublê, sem rede
            obtido = transporte(
                montar_prompt(caso["entrada"]))
            obtido = obtido.strip().lower()
        except Exception:
            # Falha do dublê/modelo conta como erro
            obtido = ""
        # Comparação exata com o gabarito
        resultados.append({
            "entrada": mascarar(caso["entrada"]),
            "esperado": caso["esperado"],
            "obtido": mascarar(obtido)
                      or "(sem resposta)",
            "passou": obtido == caso["esperado"]})
    # Placar contado no código, caso a caso
    passaram = sum(1 for r in resultados if r["passou"])
    # Hash curto identifica a versão do prompt
    versao = hashlib.sha256(
        PROMPT.encode()).hexdigest()[:12]
    # CI reprova regressão; humano aprova mudança
    return {"passaram": passaram,
            "total": len(casos),
            "resultados": resultados,
            "prompt_sha256": versao,
            "aprovado": False}

# Exemplo executável sem rede, com dublê
if __name__ == "__main__":
    # Gabarito pequeno de chamados conhecidos
    casos = [
        {"entrada": "sem internet no setor",
         "esperado": "rede"},
        {"entrada": "senha expirada no login",
         "esperado": "acesso"},
        {"entrada": "trocar a cadeira quebrada",
         "esperado": "outro"}]
    # Dublê classifica por palavra-chave
    def duble(prompt):
        if "internet" in prompt:
            return "rede"
        if "senha" in prompt:
            return "acesso"
        return "outro"
    # Roda a regressão como no CI: sem rede
    resultado = rodar_regressao(casos, duble)
    print(json.dumps(resultado,
                     ensure_ascii=False, indent=2))
