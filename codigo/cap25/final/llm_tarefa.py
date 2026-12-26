# Fonte: capitulos/cap-25.md:593, 624, 646, 676
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Briefing da central: LLM monta, humano decide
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

# Monta briefing sem executar nada
def briefing(incidentes, propostas, transporte):
    # Risco fora do esperado para tudo
    for incidente in incidentes:
        if incidente["risco"] not in ("alto", "baixo"):
            raise ValueError("risco desconhecido")
    # Contagens e títulos altos vêm do código
    altos = [i for i in incidentes
             if i["risco"] == "alto"]
    pendentes = [p for p in propostas
                 if p["estado"] == "pendente"]
    fatos = {"incidentes": len(incidentes),
             "risco_alto": len(altos),
             "propostas_pendentes": len(pendentes),
             "titulos_altos": [mascarar(i["titulo"])
                               for i in altos]}
    permitidos = {str(fatos["incidentes"]),
                  str(fatos["risco_alto"]),
                  str(fatos["propostas_pendentes"])}

    # LLM só redige a partir dos fatos dados
    try:
        texto = transporte(
            "Monte briefing para decisão humana, "
            "sem executar nada, usando só: "
            + json.dumps(fatos,
                         ensure_ascii=False)).strip()
        # Número fora dos fatos reprova o texto
        achados = set(re.findall(r"\d+", texto))
        if not texto or len(texto) > 800:
            raise ValueError("briefing inválido")
        if not achados <= permitidos:
            raise ValueError("número inventado")
    except Exception:
        # Reserva: fatos crus, sem enfeite
        texto = ("Incidentes: "
                 + str(fatos["incidentes"])
                 + "; risco alto: "
                 + str(fatos["risco_alto"])
                 + "; propostas pendentes: "
                 + str(fatos["propostas_pendentes"])
                 + ".")
    # Nada executado: decisão é do humano
    return {"fatos": fatos,
            "briefing": mascarar(texto),
            "executado": False,
            "aguarda_decisao_humana": True}

# Exemplo executável sem rede, com dublê
if __name__ == "__main__":
    # Incidentes atuais da central, de exemplo
    incidentes = [
        {"titulo": "fila de backup parada",
         "risco": "alto"},
        {"titulo": "disco em 80 por cento",
         "risco": "baixo"}]
    # Propostas aguardando decisão humana
    propostas = [
        {"titulo": "reiniciar fila", "estado": "pendente"},
        {"titulo": "limpar temporários",
         "estado": "aprovada"}]
    # Dublê redige usando só os fatos dados
    resultado = briefing(
        incidentes, propostas,
        lambda p: "Há 2 incidentes, 1 de risco "
                  "alto, e 1 proposta pendente "
                  "aguardando decisão.")
    print(json.dumps(resultado,
                     ensure_ascii=False, indent=2))
