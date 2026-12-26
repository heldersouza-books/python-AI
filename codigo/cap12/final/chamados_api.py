# Fonte: capitulos/cap-12.md:102, 129, 155, 180, 251, 325, 385, 422
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz ambiente, saída com código e pausa
import os, sys, time

# Traz a data de hoje
from datetime import date

# Traz o cliente HTTP do capítulo
import httpx


# Endereço fictício da API de teste
BASE_URL = "https://chamados.example.com"

# Teto de páginas por consulta
MAX_PAGINAS = 20

# Teto de chamadas, contando repetições
MAX_CHAMADAS = 30

# Define a criação do cliente HTTP
def criar_cliente(token, transporte=None):

    # Monta o cliente com endereço e tempo limite
    return httpx.Client(

        # Endereço base e tempo limite em segundos
        base_url=BASE_URL, timeout=10.0,

        # Rede de verdade ou teste local, e cabeçalhos
        transport=transporte, headers={

            # Token Bearer, sem imprimir
            "Authorization": f"Bearer {token}",

            # Pede a resposta em JSON
            "Accept": "application/json"})

# Define a espera pedida após um erro 429
def espera_retry_after(resposta) -> float:

    # Lê o cabeçalho Retry-After, se houver
    texto = resposta.headers.get("Retry-After", "1")

    # Tenta ler a espera como número inteiro
    try:

        # Converte o texto para segundos
        segundos = int(texto)

    # Texto que não é número cai aqui
    except ValueError:

        # Outra forma: espera o máximo, 30 segundos
        return 30.0

    # Devolve a espera entre zero e 30 segundos
    return float(min(max(segundos, 0), 30))

# Define a busca paginada de chamados
def buscar_chamados(cliente, hoje: str) -> list:

    # Começa com a lista vazia de chamados
    chamados = []

    # A primeira página é a número um
    pagina = 1

    # Total ainda desconhecido: assume um
    total_paginas = 1

    # Conta as chamadas já feitas
    chamadas = 0

    # Repete enquanto houver página a buscar
    while pagina <= total_paginas:

        # Conta as repetições por erro 429
        tentativas_429 = 0

        # Repete a mesma página se vier 429
        while True:

            # Para antes de passar do teto
            if chamadas >= MAX_CHAMADAS:

                # Avisa sem fazer nova chamada
                raise RuntimeError("limite atingido")

            # Conta esta chamada
            chamadas += 1

            # Pede a página atual, com os filtros
            resposta = cliente.get(

                # Caminho e filtros da consulta
                "/chamados", params={

                # Página e tamanho da página
                "page": pagina, "per_page": 50,

                # Só o que mudou a partir de hoje
                "atualizado_desde": hoje})

            # Sem 429, sai da repetição
            if resposta.status_code != 429:

                # Encerra o laço de repetição
                break

            # Depois de duas esperas, desiste
            if tentativas_429 >= 2:

                # Sai e o erro 429 é tratado abaixo
                break

            # Conta esta espera
            tentativas_429 += 1

            # Espera o tempo pedido pela API
            time.sleep(espera_retry_after(resposta))

        # Erro HTTP vira exceção tratável
        resposta.raise_for_status()

        # Converte o corpo JSON em dados Python
        dados = resposta.json()

        # A resposta precisa ser um objeto
        if not isinstance(dados, dict):

            # Avisa que o formato veio errado
            raise ValueError("resposta sem objeto")

        # Pega a lista de chamados da página
        itens = dados.get("chamados")

        # Pega os dados da paginação
        meta = dados.get("meta")

        # Lista e paginação precisam conferir
        if (not isinstance(itens, list)

                # A paginação precisa ser um objeto
                or not isinstance(meta, dict)):

            # Avisa que o formato veio errado
            raise ValueError("formato inesperado")

        # Pega o total de páginas informado
        total = meta.get("total_pages")

        # Total inteiro, positivo e dentro do teto
        if (type(total) is not int or total < 1

                # Não busca além do teto de páginas
                or total > MAX_PAGINAS):

            # Para em vez de mostrar parte como tudo
            raise RuntimeError("total_pages inválido")

        # Guarda o total para o laço saber parar
        total_paginas = total

        # Percorre os chamados desta página
        for item in itens:

            # Cada chamado precisa ser um objeto
            if not isinstance(item, dict):

                # Avisa que um item veio inválido
                raise ValueError("chamado inválido")

            # Guarda o chamado na lista geral
            chamados.append(item)

        # Avança para a próxima página
        pagina += 1

        # Se ainda há página, respira um pouco
        if pagina <= total_paginas:

            # Pausa curta para não martelar a API
            time.sleep(0.2)

    # Devolve todos os chamados encontrados
    return chamados

# Define o filtro dos chamados de hoje
def filtrar_hoje(chamados: list, hoje: str) -> list:

    # Começa com a lista de hoje vazia
    de_hoje = []

    # Percorre todos os chamados buscados
    for chamado in chamados:

        # Pega a data da última mudança
        atualizado = chamado.get("atualizado_em", "")

        # Só entra quem mudou hoje
        if (isinstance(atualizado, str)

                # E a data começa com o dia de hoje
                and atualizado.startswith(hoje)):

            # Guarda o chamado de hoje
            de_hoje.append(chamado)

    # Devolve só os que mudaram hoje
    return de_hoje


# Define a mostra dos chamados no terminal
def mostrar(chamados: list) -> None:

    # Sem chamado de hoje, avisa e termina
    if not chamados:

        # Mensagem clara de lista vazia
        print("Nenhum chamado mudou hoje.")

        # Encerra a função aqui
        return

    # Percorre os chamados de hoje
    for chamado in chamados:

        # Monta a linha com código, status e título
        linha = (f"{chamado.get('id', 'sem id')} "

                 # Status entre colchetes
                 f"[{chamado.get('status', 'sem')}] "

                 # Título, ou texto padrão
             f"{chamado.get('titulo', 'sem título')}")

        # Mostra sem quebra de linha escondida
        print(linha.replace("\n", " "))

# Define a função principal do programa
def main() -> int:

    # Lê o token da variável de ambiente
    token = os.environ.get(

        # Nome da variável, ou vazio se faltar
        "CHAMADOS_API_TOKEN", "").strip()

    # Sem token, nem tenta chamar a API
    if not token:

        # Avisa o que falta, sem mostrar segredo
        print("Falta CHAMADOS_API_TOKEN.",

              # Aviso vai para o canal de erro
              file=sys.stderr)

        # Código um: a tarefa não deu certo
        return 1

    # Data de hoje no formato ano-mês-dia
    hoje = date.today().isoformat()

    # Tenta buscar os chamados na API
    try:

        # Abre o cliente e fecha ao sair
        with criar_cliente(token) as cliente:

            # Busca página por página
            chamados = buscar_chamados(cliente, hoje)

    # A API respondeu com erro HTTP
    except httpx.HTTPStatusError as erro:

        # Mostra só o código, sem corpo nem token
        print("Erro HTTP", erro.response.status_code,

              # Aviso vai para o canal de erro
              file=sys.stderr)

        # Código um: a tarefa não deu certo
        return 1

    # Não deu para falar com a API
    except httpx.RequestError:

        # Avisa sem expor endereço nem token
        print("Sem contato com a API.",

              # Aviso vai para o canal de erro
              file=sys.stderr)

        # Código um: a tarefa não deu certo
        return 1

    # A resposta veio em formato inesperado
    except ValueError:

        # Avisa sem mostrar o corpo da resposta
        print("Resposta inesperada da API.",

              # Aviso vai para o canal de erro
              file=sys.stderr)

        # Código um: a tarefa não deu certo
        return 1

    # Um limite de segurança foi atingido
    except RuntimeError as erro:

        # Mostra o motivo da parada
        print(str(erro), file=sys.stderr)

        # Código um: a tarefa não deu certo
        return 1

    # Mostra só os que mudaram hoje
    mostrar(filtrar_hoje(chamados, hoje))

    # Código zero: deu tudo certo
    return 0


# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Sai devolvendo o código ao sistema
    sys.exit(main())
