"""validar_usuarios.py — Capítulo 8: Validar a lista de usuários.

Lê a configuração em config.yaml, valida cada linha de usuarios.csv
(nome, e-mail, departamento e duplicidade) e grava o relatório em
JSON, com os válidos e as linhas com problema numeradas como na
planilha.
"""

# Traz a leitura de planilha em texto
import csv

# Traz a gravação do relatório em JSON
import json

# Traz os caminhos de arquivo e pasta
from pathlib import Path

# Traz a leitura segura da configuração
import yaml


# Define o arquivo de configuração
CONFIG = Path("config.yaml")


# Define a função que lê a configuração
def ler_config(caminho=CONFIG) -> dict:

    # Abre a configuração em texto UTF-8
    with caminho.open(encoding="utf-8") as arq:

        # Converte o YAML em dicionário, sem executar nada
        dados = yaml.safe_load(arq)

    # Arquivo vazio vira dicionário vazio
    dados = dados or {}

    # As quatro regras precisam estar na configuração
    for chave in ("entrada", "saida", "dominios", "departamentos"):
        if chave not in dados:
            raise ValueError(f"configuração sem {chave}")

    # Devolve a configuração conferida
    return dados


# Define a função que valida uma linha
def validar(linha: dict, config: dict, vistos: set) -> list:

    # Começa sem nenhum problema
    problemas = []

    # Lê o nome sem espaços das pontas
    nome = (linha.get("nome") or "").strip()

    # Lê o e-mail e padroniza para comparar
    email = (linha.get("email") or "").strip().lower()

    # Nome vazio é problema
    if not nome:
        problemas.append("nome vazio")

    # E-mail precisa de um único arroba
    if email.count("@") != 1:
        problemas.append("e-mail sem @ válido")

    # Com arroba, confere usuário e domínio
    else:
        usuario, dominio = email.split("@")

        # Usuário vazio também é problema
        if not usuario:
            problemas.append("e-mail sem usuário")

        # Domínio fora da lista é problema
        if dominio not in config["dominios"]:
            problemas.append("domínio não permitido")

    # Lê o departamento sem espaços
    depto = (linha.get("departamento") or "").strip()

    # Departamento fora da lista é problema
    if depto not in config["departamentos"]:
        problemas.append("departamento inválido")

    # E-mail repetido é problema, conferido antes de marcar
    if email and email in vistos:
        problemas.append("e-mail duplicado")

    # Guarda o e-mail para a próxima linha
    if email:
        vistos.add(email)

    # Devolve todos os motivos encontrados
    return problemas


# Define a função principal do validador
def main() -> int:

    # Lê a configuração separada do código
    config = ler_config()

    # Define o arquivo de entrada da lista
    entrada = Path(config["entrada"])

    # Começa com listas e conjunto vazios
    validos, com_problema, vistos = [], [], set()

    # Abre a planilha do jeito do CSV
    with entrada.open(newline="", encoding="utf-8") as arq:

        # Lê cada linha como dicionário
        leitor = csv.DictReader(arq)

        # Percorre numerando a partir da linha 2
        for numero, linha in enumerate(leitor, 2):

            # Valida a linha contra a configuração
            problemas = validar(linha, config, vistos)

            # Linha sem problema entra nos válidos
            if not problemas:
                validos.append(linha)

            # Linha com problema vai ao relatório
            else:
                com_problema.append({
                    "linha": numero,
                    "problemas": problemas,
                })

    # Monta o relatório completo
    relatorio = {"validos": validos, "com_problema": com_problema}

    # Grava o JSON legível, com acentos
    saida = Path(config["saida"])
    with saida.open("w", encoding="utf-8") as arq:
        json.dump(relatorio, arq, indent=2, ensure_ascii=False)
        arq.write("\n")

    # Mostra o resumo no terminal
    print("Válidos:", len(validos))
    print("Com problema:", len(com_problema))
    for item in com_problema:
        print("Linha", item["linha"], "-",
              "; ".join(item["problemas"]))

    return 0


# Roda só quando o arquivo é executado
if __name__ == "__main__":
    raise SystemExit(main())
