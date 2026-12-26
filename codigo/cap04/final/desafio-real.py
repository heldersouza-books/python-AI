# RECONSTRUÍDO do enunciado em 2026-12-26; solução oficial do autor não estava disponível.
# Fonte: capitulos/cap-04.md:546-554.

inventario_a = [
    {"nome": "orbital-srv01", "tipo": "servidor"},
    {"nome": "orbital-srv02", "tipo": "servidor"},
    {"nome": "orbital-rt01", "tipo": "roteador"},
    {"nome": "orbital-pc01", "tipo": "computador"},
]
inventario_b = [
    {"nome": "orbital-srv01", "tipo": "servidor"},
    {"nome": "orbital-srv03", "tipo": "servidor"},
    {"nome": "orbital-srv04", "tipo": "servidor"},
    {"nome": "orbital-rt01", "tipo": "roteador"},
    {"nome": "portal-teste", "tipo": "servico"},
]


def comparar(lista_a, lista_b) -> tuple[list[str], list[str], list[str]]:
    nomes_a = {ativo["nome"] for ativo in lista_a}
    nomes_b = {ativo["nome"] for ativo in lista_b}
    return (
        sorted(nomes_a - nomes_b),
        sorted(nomes_b - nomes_a),
        sorted(nomes_a & nomes_b),
    )


def main() -> None:
    so_a, so_b, comuns = comparar(inventario_a, inventario_b)
    print("Só na primeira:", so_a)
    print("Só na segunda:", so_b)
    print("Nas duas:", comuns)


if __name__ == "__main__":
    main()
