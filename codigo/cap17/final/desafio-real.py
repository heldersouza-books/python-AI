# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-17.md:339 (CH-017-R).
# Somente leitura: percorre só os nomes autorizados e mostra estado, saúde
# e ação planejada. Não inicia nem reinicia nenhum contêiner.

import argparse

from conteineres import PERMITIDOS, decidir, resumir


def resumir_todos(cliente, nomes=PERMITIDOS):
    """Devolve (linhas, pede_atencao) sem executar ação nenhuma."""
    linhas = []
    pede_atencao = False
    for nome in nomes:
        if nome not in PERMITIDOS:
            raise ValueError("nome fora da lista autorizada")
        try:
            conteiner = cliente.containers.get(nome)
            resumo = resumir(conteiner)
            acao = decidir(resumo)
        except Exception as erro:  # contêiner ausente ou Docker fora do ar
            pede_atencao = True
            linhas.append(f"{nome}: FALHA {type(erro).__name__}")
            continue
        if acao != "nenhuma":
            pede_atencao = True
        linhas.append(
            f"{resumo['nome']}: estado {resumo['estado']} "
            f"saude {resumo['saude']} acao-planejada {acao}")
    return linhas, pede_atencao


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Resumo de saúde dos contêineres do laboratório, só leitura.")
    parser.add_argument("nomes", nargs="*", choices=PERMITIDOS,
                        help="nomes autorizados (padrão: todos)")
    args = parser.parse_args(argv)
    try:
        import docker

        cliente = docker.from_env()
        linhas, pede_atencao = resumir_todos(
            cliente, tuple(args.nomes) or PERMITIDOS)
    except Exception as erro:  # SDK Docker: só o tipo, sem dado interno
        print(type(erro).__name__)
        return 1
    for linha in linhas:
        print(linha)
    return 1 if pede_atencao else 0


if __name__ == "__main__":
    raise SystemExit(main())
