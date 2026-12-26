# Fonte: capitulos/cap-23.md:353, 384, 401, 424
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Resumo p/ reunião: números dos registros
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

# Resume o histórico sem inventar número
def resumir(registros, transporte):
    # Status fora do esperado para tudo
    for registro in registros:
        if registro["status"] not in ("ok", "falha"):
            raise ValueError("status desconhecido")
    # Contagens feitas no código, do banco/painel
    total = len(registros)
    falhas = sum(1 for r in registros
                 if r["status"] == "falha")
    oks = total - falhas
    # Frase-base só com números conferidos
    base = f"Total {total}: {oks} ok, {falhas} falhas."
    permitidos = {str(total), str(oks), str(falhas)}

    # LLM só redige a partir da frase-base
    try:
        texto = transporte(
            "Resuma para reunião usando só estes "
            "números, sem inventar outros: "
            + base).strip()
        # Número fora dos registros reprova o texto
        achados = set(re.findall(r"\d+", texto))
        if not texto or len(texto) > 800:
            raise ValueError("resumo inválido")
        if not achados <= permitidos:
            raise ValueError("número inventado")
    except Exception:
        # Reserva: a frase-base, sem enfeite
        texto = base + " Resumo do modelo indisponível."
    # Humano aprova antes de levar à reunião
    return {"numeros": {"total": total, "ok": oks,
                        "falhas": falhas},
            "resumo": mascarar(texto),
            "aprovado": False}

# Exemplo executável sem rede, com dublê
if __name__ == "__main__":
    # Histórico pequeno de execuções do painel
    registros = [
        {"automacao": "backup", "status": "ok"},
        {"automacao": "backup", "status": "ok"},
        {"automacao": "limpeza", "status": "falha"},
        {"automacao": "relatorio", "status": "ok"}]
    # Dublê redige usando só os números dados
    resultado = resumir(
        registros,
        lambda p: "Foram 4 execuções: 3 ok e "
                  "1 falhas no período.")
    print(json.dumps(resultado,
                     ensure_ascii=False, indent=2))
