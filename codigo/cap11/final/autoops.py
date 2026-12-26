# Fonte: capitulos/cap-11.md:79, 99, 131, 140, 166, 190, 213
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz a leitura de opções da linha de comando
import argparse

# Traz o nome da máquina
import platform

# Traz o espaço em disco
import shutil

# Traz a saída com código para o sistema
import sys

# Traz a data e a hora da execução
from datetime import datetime

# Traz os caminhos de arquivo e pasta
from pathlib import Path

# Define a tarefa de saúde da máquina
def saude() -> str:

    # Mede o disco da pasta atual
    uso = shutil.disk_usage(Path.cwd())

    # Converte o espaço livre para gigabytes
    livres = uso.free / 1_000_000_000

    # Monta o resumo em uma linha
    return (f"{platform.node()}: "
            f"{livres:.1f} GB livres")


# Define a tarefa de registro do momento
def registro() -> str:

    # Pega o momento atual
    agora = datetime.now()

    # Formata data e hora de forma curta
    texto = agora.strftime("%Y-%m-%d %H:%M")

    # Devolve a linha de registro
    return f"Registro de {texto}"

# Define o mapa de tarefas disponíveis
TAREFAS = {"saude": saude, "registro": registro}

# Define a montagem das opções do comando
def montar_parser() -> argparse.ArgumentParser:

    # Cria o leitor de opções com descrição
    parser = argparse.ArgumentParser(

        # Nome mostrado na ajuda
        prog="autoops",

        # Resumo do que o comando faz
        description="Automações do dia a dia")

    # Acrescenta a escolha da tarefa
    parser.add_argument(

        # Nome da opção posicional
        "tarefa",

        # Só aceita tarefas conhecidas
        choices=sorted(TAREFAS),

        # Ajuda curta da opção
        help="tarefa a executar")

    # Acrescenta a opção de arquivo de saída
    parser.add_argument(

        # Nome longo e curto da opção
        "--saida", "-s",

        # Guarda o caminho como texto
        type=str,

        # Sem opção, nada é gravado
        default="",

        # Ajuda curta da opção
        help="arquivo para gravar o resultado")

    # Devolve o leitor pronto
    return parser

# Define a função principal do comando
def main() -> int:

    # Lê e valida as opções digitadas
    opcoes = montar_parser().parse_args()

    # Tenta executar a tarefa escolhida
    try:

        # Chama a função da tarefa pelo nome
        resultado = TAREFAS[opcoes.tarefa]()

    # Tarefa que falhou não derruba o comando
    except OSError as erro:

        # Avisa o problema no canal de erro
        print(f"Falhou: {erro}", file=sys.stderr)

        # Código um: a tarefa não deu certo
        return 1

    # Mostra o resultado no terminal
    print(resultado)

    # Grava também, se pediram arquivo
    if opcoes.saida:

        # Escreve o resultado com quebra final
        Path(opcoes.saida).write_text(

            # Texto do resultado
            resultado + "\n",

            # Codificação padrão do livro
            encoding="utf-8")

    # Código zero: deu tudo certo
    return 0


# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Sai devolvendo o código ao sistema
    sys.exit(main())
