# Fonte: capitulos/cap-20.md:122, 151, 180
# Reconstruído por montagem de blocos na remediação — verificar antes de publicar.

# Similaridade cosseno entre dois vetores
def cosseno(a: list, b: list) -> float:

    # Vetores de tamanhos diferentes não comparam
    if len(a) != len(b):

        # Modelo trocado sem reindexar dá isto
        raise ValueError("vetores de tamanhos diferentes")

    # Produto das posições correspondentes
    soma = sum(x * y for x, y in zip(a, b))

    # Comprimento dos dois vetores
    normas = math.sqrt(sum(x * x for x in a))

    # Comprimento do segundo vetor
    normas *= math.sqrt(sum(y * y for y in b))

    # Um é idêntico, zero é sem relação
    return soma / normas if normas else 0.0

    # Pergunta mascarada antes de qualquer uso
    pergunta = mascarar(pergunta.strip())

    # Pergunta vazia ou gigante é erro de uso
    if not pergunta or len(pergunta) > MAX_PERG:

        # Avisa em vez de buscar sem pergunta
        raise ValueError("pergunta fora do teto")

    # Vetor da pergunta, do mesmo modelo do índice
    vetor = embeddings(emb, [pergunta], cliente)[0]

    # Trechos parecidos acima do limiar mínimo
    trechos = buscar(fragmentos, vetores, vetor,

                     # Top-k e limiar combinados
                     top_k, limiar)

    # Sem trecho bom, nem chama a geração
    if not trechos: return "não sei"

    # Códigos dos trechos realmente recuperados
    ids = {f["id"] for _nota, f in trechos}

    # Citação vazia ou fora da lista é recusada
    if not set(resp.fontes) <= ids or not resp.fontes:

        # Citação inventada não vai para a Paula
        raise ValueError("citação fora dos trechos")
