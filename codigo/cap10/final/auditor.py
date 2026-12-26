# Fonte: capitulos/cap-10.md:79, 119, 143, 175, 197, 235, 266
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz a execução segura de comandos
import subprocess


# Define a função que roda um comando fixo
def rodar(comando: list) -> str:

    # Tenta executar sem passar pelo shell
    try:

        # Roda a lista, capturando a saída
        resultado = subprocess.run(

            # Comando e opções, um item por vez
            comando,

            # Guarda a saída em vez de mostrar
            capture_output=True,

            # Devolve a saída como texto
            text=True,

            # Espera no máximo cinco segundos
            timeout=5,

            # Sem shell: nada é reinterpretado
            shell=False,

            # Código de erro não vira exceção
            check=False,
        )

    # Comando ausente ou demorado demais
    except (FileNotFoundError,
            subprocess.TimeoutExpired):

        # Avisa sem derrubar a auditoria
        return "indisponível neste servidor"

    # Comando terminou com erro
    if resultado.returncode != 0:

        # Resume o erro, sem despejar tudo
        return f"retornou {resultado.returncode}"

    # Devolve a saída limpa nas pontas
    return resultado.stdout.strip()

# Traz o espaço em disco
import shutil


# Define a função do espaço em disco
def disco() -> str:

    # Mede total, usado e livre da raiz
    uso = shutil.disk_usage("/")

    # Converte o total para gigabytes
    total = uso.total / 1024 ** 3

    # Converte o livre para gigabytes
    livre = uso.free / 1024 ** 3

    # Calcula quanto está ocupado, em %
    ocupado = uso.used / uso.total * 100

    # Monta a linha do relatório
    return (f"Disco /: {livre:.1f} GB livres "
            f"de {total:.1f} GB "
            f"({ocupado:.0f}% ocupado)")

# Define a função dos processos
def processos() -> str:

    # Pede nome e uso, sem a linha inteira
    texto = rodar(["ps", "-eo",
                   "pid,comm,%cpu,%mem",
                   "--sort=-%cpu"])

    # Separa a saída em linhas
    linhas = texto.splitlines()

    # Guarda o cabeçalho e os cinco primeiros
    return "\n".join(linhas[:6])

# Define a função dos serviços
def servicos() -> str:

    # Lista só os serviços em execução
    texto = rodar(["systemctl", "list-units",
                   "--type=service",
                   "--state=running",
                   "--no-pager", "--no-legend",
                   "--plain"])

    # Separa a saída em linhas
    linhas = texto.splitlines()

    # Guarda o primeiro nome da lista
    primeiro = linhas[0].split()[0] if linhas else ""

    # Sem serviço na lista, devolve o aviso
    if not primeiro.endswith(".service"):

        # Devolve o texto como veio
        return texto

    # Guarda só o nome de cada serviço
    nomes = [linha.split()[0]
             for linha in linhas]

    # Monta contagem e os dez primeiros
    return (f"{len(nomes)} em execução: "
            + ", ".join(nomes[:10]))

# Traz a identificação do usuário atual
import os

# Traz o nome da máquina
import platform

# Traz a data e a hora da coleta
from datetime import datetime

# Traz os caminhos de arquivo e pasta
from pathlib import Path

# Define o relatório de saída
SAIDA = Path("auditoria.txt")


# Define a função principal
def main() -> None:

    # Root é o usuário de número zero
    if os.geteuid() == 0:

        # Avisa e para: auditoria sem root
        print("Rode como usuário comum, "
              "sem sudo.")

        # Encerra sem coletar nada
        return

    # Monta o relatório, parte por parte
    partes = [

        # Título do relatório
        "Auditoria do servidor",

        # Nome da máquina auditada
        f"Máquina: {platform.node()}",

        # Momento da coleta
        "Coletado em: "
        + datetime.now().strftime(
            "%Y-%m-%d %H:%M"),

        # Espaço em disco da raiz
        disco(),

        # Rótulo da parte de processos
        "Processos que mais usam CPU:",

        # Cinco primeiros processos
        processos(),

        # Rótulo da parte de serviços
        "Serviços: " + servicos(),
    ]

    # Junta as partes com linha em branco
    relatorio = "\n\n".join(partes)

    # Grava o relatório no arquivo
    SAIDA.write_text(relatorio + "\n",
                     encoding="utf-8")

    # Mostra o relatório no terminal
    print(relatorio)

    # Mostra onde o arquivo ficou
    print("Gravado em:", SAIDA)


# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Chama a função principal
    main()
