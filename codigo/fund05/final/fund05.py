# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: fundamentos/fund-05.md:22,51,73,97,121,153,195,262 e prosa:145-153.
# Revisão semântica humana pendente.

import functools
import re
import time
from dataclasses import dataclass
from pathlib import Path

# Níveis aceitos, em tupla que não muda
NIVEIS = ("INFO", "AVISO", "ERRO")

# Separa nível e mensagem de uma linha
def separar_nivel(linha):

    # Corta só no primeiro separador
    nivel, mensagem = linha.split(": ", 1)

    # Devolve dois valores de uma vez
    return nivel, mensagem

# Linha de log fictícia de laboratório
linha = ("ERRO: disco cheio em 192.0.2.10 "
         "para ana@example.com")

# Desempacota os dois valores devolvidos
nivel, mensagem = separar_nivel(linha)

# Limpa e padroniza uma linha de log
def limpar_linha(texto):

    # Tira espaços e quebra das pontas
    texto = texto.strip()

    # Troca tabulação por espaço simples
    texto = texto.replace("\t", " ")

    # Junta as palavras com um espaço só
    return " ".join(texto.split())

# Chamados fictícios para ordenar e filtrar
chamados = [
    {"id": 7, "titulo": "Disco cheio", "prioridade": 1},
    {"id": 8, "titulo": "Reset senha", "prioridade": 3},
    {"id": 9, "titulo": "Rede fora", "prioridade": 1},
]

# Ordena pela prioridade e mostra os títulos
ordenados = sorted(
    chamados, key=lambda c: c["prioridade"])

# Mostra os títulos já ordenados
print([c["titulo"] for c in ordenados])

# Lista só os títulos urgentes
def titulos_urgentes(chamados):

    # Filtra e transforma em uma linha
    return [c["titulo"] for c in chamados
            if c["prioridade"] == 1]

# Monta mapa de id para título
def mapa_titulos(chamados):

    # Chave é o id, valor é o título
    return {c["id"]: c["titulo"]
            for c in chamados}

# Entrega só linhas de erro, uma a uma
def linhas_de_erro(linhas):

    # Percorre sem carregar tudo de uma vez
    for linha in linhas:

        # Só entrega quem é erro
        if limpar_linha(linha).startswith("ERRO"):

            # Pausa aqui e entrega esta linha
            yield limpar_linha(linha)

# Lê o arquivo sem carregar todas as linhas na memória
def linhas_do_arquivo(caminho):

    # O arquivo fecha quando o gerador termina
    with Path(caminho).open(encoding="utf-8") as arquivo:

        # Entrega uma linha por vez ao consumidor
        yield from arquivo

# Cria o gerador, sem ler nada ainda
erros = linhas_de_erro(
    [linha, "INFO: tudo certo", "ERRO: rede fora"])

# Pede a primeira linha de erro
print(next(erros))

# Pede o restante, até acabar
print(list(erros))

# Registra tempo e nome de cada chamada
def registrar(funcao):

    # Mantém nome e ajuda da função original
    @functools.wraps(funcao)
    def envolta(*args, **kwargs):

        # Marca o relógio antes de chamar
        inicio = time.perf_counter()

        # Chama a função de verdade
        resultado = funcao(*args, **kwargs)

        # Calcula quanto tempo levou
        tempo = time.perf_counter() - inicio

        # Mostra nome e tempo, sem o conteúdo
        print(f"[log] {funcao.__name__} em {tempo:.3f}s")

        # Devolve o resultado sem mudar
        return resultado

    # Devolve a função já envolvida
    return envolta

# Dublê de LLM: finge resposta, sem rede
@registrar
def resumir_com_llm(texto):

    # Resposta fixa de laboratório
    return f"Resumo: {texto[:40]}"

# Tarefa de automação com dados e método
@dataclass
class Tarefa:

    # Número do chamado
    id: int

    # Título curto da tarefa
    titulo: str

    # Um é urgente; padrão é normal
    prioridade: int = 3

    # Começa sempre pendente
    concluida: bool = False

    # Monta o rótulo para mostrar na tela
    def rotulo(self):

        # Junta id, título e estado em palavra
        estado = "feita" if self.concluida else "aberta"
        return f"CH-{self.id:04d} {self.titulo} ({estado})"

# Tarefa urgente: herda tudo, muda padrão
@dataclass
class TarefaUrgente(Tarefa):

    # Nasce com prioridade máxima
    prioridade: int = 1

    # Rótulo com aviso de urgência
    def rotulo(self):

        # Reaproveita o rótulo da classe mãe
        return "[URGENTE] " + super().rotulo()

# Agente simples que executa tarefa com LLM
class Agente:

    # Guarda o nome deste agente
    def __init__(self, nome):

        # Nome aparece nos registros
        self.nome = nome

    # Pede resumo à LLM e marca a tarefa
    def executar(self, tarefa, chamar_llm):

        # Chama a função recebida, dublê ou real
        resposta = chamar_llm(tarefa.titulo)

        # Marca feita só depois da resposta
        tarefa.concluida = True

        # Devolve quem fez e o que voltou
        return f"{self.nome}: {resposta}"

# Padrão de IPv4 para achar em log
PADRAO_IP = r"\b\d{1,3}(?:\.\d{1,3}){3}\b"

# Padrão simples de e-mail para log
PADRAO_EMAIL = r"[\w.+-]+@[\w-]+\.[\w.-]+"

# Acha todos os IPs de um texto
def extrair_ips(texto):

    # Devolve lista com cada IP achado
    return re.findall(PADRAO_IP, texto)

# Confere se há algum IP no texto
def tem_ip(texto):

    # Search acha o primeiro ou nada
    return re.search(PADRAO_IP, texto) is not None

# Mascara IP e e-mail antes de enviar
def mascarar(texto):

    # Troca cada IP por marca fixa
    texto = re.sub(PADRAO_IP, "[IP]", texto)

    # Troca cada e-mail por marca fixa
    return re.sub(PADRAO_EMAIL, "[EMAIL]", texto)
