# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: fundamentos/fund-06.md:33, 78, 118, 154, 186, 221, 282, 322 e prosa adjacente.
# Revisão semântica humana pendente.

# Traz o ambiente, os fios, os processos e o laço assíncrono
import asyncio
import os
import time
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool

# Divide um total em lotes completos e resto
def lotes(total, tamanho):

    # Quantos lotes completos cabem no total
    completos = total // tamanho

    # Quantos itens sobram fora dos lotes
    resto = total % tamanho

    # Devolve os dois números juntos
    return completos, resto

# Calcula a espera entre tentativas de novo
def espera_backoff(tentativa):

    # Dobra a espera a cada tentativa: 1, 2, 4
    return 2 ** tentativa

# Diz se CPU ou memória passou do limite
def precisa_alertar(cpu, memoria, limite=90):

    # Basta um dos dois passar do limite
    return cpu >= limite or memoria >= limite

# Diz se pode enviar o lote agora
def pode_enviar(online, pausado, pendentes):

    # Precisa estar online, livre e com itens
    return online and not pausado and pendentes > 0

# Finge uma chamada lenta a uma API ou LLM
def consultar_falso(nome):

    # Espera como quem aguarda a rede responder
    time.sleep(0.05)

    # Devolve um resultado identificável
    return f"{nome}: ok"

# Consulta vários nomes ao mesmo tempo
def consultar_varios(nomes, funcao=consultar_falso):

    # Abre no máximo quatro fios de trabalho
    with ThreadPoolExecutor(max_workers=4) as pool:

        # Roda a função para cada nome da lista
        resultados = list(pool.map(funcao, nomes))

    # Devolve na mesma ordem da lista original
    return resultados

# Conta palavras: trabalho pesado de CPU
def contar_palavras(texto):

    # Separa o texto e conta os pedaços
    return len(texto.split())

# Conta palavras de vários textos em paralelo
def contar_em_paralelo(textos, processos=2):

    # Abre processos separados de verdade
    with Pool(processes=processos) as pool:

        # Distribui os textos entre os processos
        return pool.map(contar_palavras, textos)

# Finge uma chamada assíncrona a um modelo
async def chamar_modelo_falso(nome, atraso=0.05):

    # Espera sem travar as outras tarefas
    await asyncio.sleep(atraso)

    # Devolve um resumo identificável
    return f"resumo de {nome}"

# Chama vários modelos ao mesmo tempo
async def chamar_varios(nomes):

    # Monta uma tarefa para cada nome
    tarefas = [chamar_modelo_falso(n) for n in nomes]

    # Espera todas e junta os resultados
    return await asyncio.gather(*tarefas)

# Chama um modelo com tempo limite
async def chamar_com_timeout(nome, atraso, limite):

    # Tenta chamar respeitando o limite
    try:

        # Cancela a chamada se passar do limite
        return await asyncio.wait_for(
            chamar_modelo_falso(nome, atraso), limite)

    # Tempo esgotado vira aviso, não trava
    except TimeoutError:

        # Devolve o aviso de tempo esgotado
        return f"{nome}: tempo esgotado"

# Lê CPU, memória, disco e processos
def ler_saude(modulo=None):

    # Sem módulo dado, importa o psutil real
    if modulo is None:

        # Importa só aqui: é dependência opcional
        import psutil as modulo

    # Raiz do disco do sistema atual
    raiz = os.path.abspath(os.sep)

    # Junta as quatro medidas num dicionário
    return {

        # Percentual de uso da CPU agora
        "cpu": modulo.cpu_percent(interval=None),

        # Percentual de memória em uso
        "memoria": modulo.virtual_memory().percent,

        # Percentual do disco ocupado
        "disco": modulo.disk_usage(raiz).percent,

        # Quantos processos estão rodando
        "processos": sum(1 for _ in modulo.process_iter()),
    }

# Põe numa lista os recursos acima do limite
def avaliar_saude(saude, limite=90):

    # Lista vazia é máquina saudável
    alertas = []

    # CPU, memória e disco acima do limite viram alerta
    for recurso in ("cpu", "memoria", "disco"):
        if saude.get(recurso, 0) >= limite:
            alertas.append(f"{recurso} acima de {limite}%")

    # Devolve a lista de alertas
    return alertas

# Conecta no PostgreSQL usando o ambiente
def conectar_postgres(modulo=None, ambiente=None):

    # Sem ambiente dado, usa o do sistema
    ambiente = os.environ if ambiente is None else ambiente

    # Endereço e senha vêm da variável, não do código
    url = ambiente.get("DATABASE_URL", "")

    # Sem a variável, para com aviso claro
    if not url:

        # Erro claro em vez de tentar sem destino
        raise ValueError("Defina DATABASE_URL.")

    # Sem módulo dado, importa o psycopg real
    if modulo is None:

        # Importa só aqui: é dependência opcional
        import psycopg as modulo

    # Conecta sem mostrar a URL em lugar nenhum
    return modulo.connect(url)

# Busca o histórico de uma automação
def buscar_historico(conexao, automacao, limite=20):

    # Abre o cursor e fecha ao sair do bloco
    with conexao.cursor() as cursor:

        # Valor vai separado, nunca colado no SQL
        cursor.execute(SQL_HISTORICO, (automacao, limite))

        # Devolve as linhas encontradas
        return cursor.fetchall()

# Consulta do histórico, com espaços %s
SQL_HISTORICO = (

    # Colunas mostradas na consulta
    "SELECT automacao, resultado "

    # Tabela e filtro com espaço %s
    "FROM historico WHERE automacao = %s "

    # Mais recentes primeiro, com teto %s
    "ORDER BY id DESC LIMIT %s"
)

# Demonstração principal, sem rede e sem banco real
def main():

    # Confere as regras curtas de lote, espera e alerta
    print("lotes(23, 5):", lotes(23, 5))
    print("esperas:", [espera_backoff(i) for i in range(4)])
    print("alertar:", precisa_alertar(95, 40))
    print("enviar:", pode_enviar(True, False, 3))

    # Consulta três servidores em fios, na ordem da lista
    nomes = ["servidor-a", "servidor-b", "servidor-c"]
    print("threads:", consultar_varios(nomes))

    # Conta palavras de dois textos em processos separados
    print("processos:", contar_em_paralelo(
        ["um dois três", "quatro cinco"]))

    # Chama três modelos falsos e um com tempo esgotado
    print("asyncio:", asyncio.run(chamar_varios(nomes)))
    print("timeout:", asyncio.run(
        chamar_com_timeout("lento", 1, 0.1)))

    # Lê a máquina real quando o psutil está instalado
    try:
        saude = ler_saude()
    except ImportError:

        # Sem psutil, a leitura fica indisponível sem derrubar o resto
        print("saúde: indisponível (psutil não instalado)")
        return

    # Mostra as medidas e a lista de alertas
    print("saúde:", saude)
    print("alertas:", avaliar_saude(saude))


# Só roda a demo quando o arquivo é executado
if __name__ == "__main__":

    # Chama a demonstração principal
    main()
