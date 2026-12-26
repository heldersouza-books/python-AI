# Fonte: capitulos/cap-08.md:114, 144, 173, 230, 260, 311
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Traz os caminhos de arquivo e pasta
from pathlib import Path

# Traz a leitura segura da configuração
import yaml

# Define o arquivo de configuração
CONFIG = Path("config.yaml")


# Define a função que lê a configuração
def ler_config() -> dict:

    # Abre a configuração em texto UTF-8
    with CONFIG.open(encoding="utf-8") as arq:

        # Converte o YAML em dicionário
        dados = yaml.safe_load(arq)

    # Devolve dicionário, mesmo se vazio
    return dados or {}

# Traz a leitura de planilha em texto
import csv

# Abre a planilha do jeito do CSV
with Path("usuarios.csv").open(newline="",
        encoding="utf-8") as arq:

    # Lê cada linha como dicionário
    leitor = csv.DictReader(arq)

    # Percorre os registros da planilha
    for linha in leitor:

        # Mostra o registro inteiro
        print(linha)

# Define a função que valida uma linha
def validar(linha: dict, config: dict,
            vistos: set) -> list:

    # Começa sem nenhum problema
    problemas = []

    # Lê o nome sem espaços das pontas
    nome = (linha.get("nome") or "").strip()

    # Lê o e-mail em letras minúsculas
    email = (linha.get("email") or "").strip()

    # Padroniza o e-mail para comparar
    email = email.lower()

    # Nome vazio é problema
    if not nome:

        # Registra o nome que falta
        problemas.append("nome vazio")

    # E-mail precisa de um único arroba
    if email.count("@") != 1:

        # Registra o formato errado
        problemas.append("e-mail sem @ válido")

    # Com arroba, confere o domínio
    else:

        # Separa usuário e domínio
        usuario, dominio = email.split("@")

        # Usuário vazio também é problema
        if not usuario:

            # Registra o usuário que falta
            problemas.append("e-mail sem usuário")

        # Domínio fora da lista é problema
        if dominio not in config["dominios"]:

            # Registra o domínio não aceito
            problemas.append("domínio não permitido")

    # Devolve a lista de problemas
    return problemas

    # Lê o departamento sem espaços
    depto = (linha.get("departamento")
             or "").strip()

    # Departamento fora da lista é problema
    if depto not in config["departamentos"]:

        # Registra o departamento errado
        problemas.append("departamento inválido")

    # E-mail repetido é problema
    if email and email in vistos:

        # Registra a duplicidade
        problemas.append("e-mail duplicado")

    # Guarda o e-mail para a próxima linha
    if email:

        # Marca como já visto
        vistos.add(email)

# Define a função principal do validador
def main() -> None:

    # Lê a configuração separada do código
    config = ler_config()

    # Define o arquivo de entrada da lista
    entrada = Path(config["entrada"])

    # Começa com listas e conjunto vazios
    validos, com_problema, vistos = [], [], set()

    # Abre a planilha do jeito do CSV
    with entrada.open(newline="",
                      encoding="utf-8") as arq:

        # Lê cada linha como dicionário
        leitor = csv.DictReader(arq)

        # Percorre numerando a partir da linha 2
        for numero, linha in enumerate(leitor, 2):

            # Valida a linha contra a configuração
            problemas = validar(linha, config,
                                vistos)

            # Linha sem problema entra nos válidos
            if not problemas:

                # Guarda a linha aprovada
                validos.append(linha)

            # Linha com problema vai ao relatório
            else:

                # Guarda número e motivos
                com_problema.append({

                    # Número da linha na planilha
                    "linha": numero,

                    # Motivos encontrados na linha
                    "problemas": problemas,
                })

    # Define o arquivo do relatório final
    saida = Path(config["saida"])

    # Monta o relatório completo
    relatorio = {"validos": validos,
                 "com_problema": com_problema}

    # Abre a saída para escrita em UTF-8
    with saida.open("w", encoding="utf-8") as arq:

        # Grava o JSON legível, com acentos
        json.dump(relatorio, arq, indent=2,
                  ensure_ascii=False)

    # Mostra o resumo no terminal
    print("Válidos:", len(validos))

    # Mostra quantas linhas têm problema
    print("Com problema:", len(com_problema))

    # Percorre as linhas com problema
    for item in com_problema:

        # Mostra linha e motivos juntos
        print("Linha", item["linha"], "-",
              "; ".join(item["problemas"]))


# Roda só quando o arquivo é executado
if __name__ == "__main__":

    # Chama a função principal
    main()
