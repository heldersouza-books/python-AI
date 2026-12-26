# Fonte: capitulos/cap-07.md:98, 122, 146, 185, 210
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz os caminhos de arquivo e pasta
from pathlib import Path

# Define a pasta que será organizada
ORIGEM = Path("relatorios")

# Percorre os itens em ordem de nome
for item in sorted(ORIGEM.iterdir()):

    # Mostra nome e se é arquivo
    print(item.name, item.is_file())

# Traz a leitura da data de modificação
from datetime import datetime

# Lê quando o arquivo foi modificado
instante = item.stat().st_mtime

# Converte o instante em data legível
data = datetime.fromtimestamp(instante)

# Monta o nome da pasta do mês
mes = data.strftime("%Y-%m")

# Monta o destino dentro da pasta do mês
destino = ORIGEM / mes / item.name

# Mostra origem e destino planejados
print(item, "->", destino)

# Define a função que monta o plano
def montar_plano() -> list:

    # Começa com o plano vazio
    plano = []

    # Percorre os itens em ordem de nome
    for item in sorted(ORIGEM.iterdir()):

        # Ignora o que não for arquivo
        if not item.is_file():

            # Passa para o próximo item
            continue

        # Lê quando o arquivo foi modificado
        instante = item.stat().st_mtime

        # Converte o instante em data legível
        data = datetime.fromtimestamp(instante)

        # Monta o nome da pasta do mês
        mes = data.strftime("%Y-%m")

        # Monta o destino dentro da pasta do mês
        destino = ORIGEM / mes / item.name

        # Guarda origem e destino no plano
        plano.append((item, destino))

    # Devolve o plano completo
    return plano

# Traz a criação do arquivo compactado
import zipfile

# Define o nome da cópia compactada
BACKUP = Path("relatorios-backup.zip")

# Define a função que cria a cópia
def criar_backup(plano: list) -> None:

    # Abre o ZIP para escrita compactada
    with zipfile.ZipFile(BACKUP, "w",
        zipfile.ZIP_DEFLATED) as pacote:

        # Percorre cada arquivo do plano
        for origem, destino in plano:

            # Guarda o arquivo só com o nome
            pacote.write(origem, arcname=origem.name)

# Traz o cálculo da impressão digital
import hashlib

# Define a função que calcula o hash
def calcular_hash(caminho: Path) -> str:

    # Cria o calculador SHA-256 vazio
    resumo = hashlib.sha256()

    # Abre o arquivo para leitura binária
    with caminho.open("rb") as arquivo:

        # Lê o primeiro bloco do arquivo
        bloco = arquivo.read(8192)

        # Repete enquanto houver conteúdo
        while bloco:

            # Alimenta o cálculo com o bloco
            resumo.update(bloco)

            # Lê o próximo bloco do arquivo
            bloco = arquivo.read(8192)

    # Devolve o hash em texto hexadecimal
    return resumo.hexdigest()
