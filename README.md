# Python for AI and Automation

Repositório oficial: <https://github.com/heldersouza-books/python-AI>.

## Estado deste pacote

Este pacote acompanha o livro **Python para IA e Automação** e reúne:

- 42 arquivos montados em `codigo/` (não confirmados como originais);
- 18 grupos multi-bloco reconstruídos do manuscrito;
- 6 testes reconstruídos (`test_fund05.py`, `teste_llm_local.py`,
  `teste_local.py`, `tests/test_autoops_saude.py`, `tests/test_cap26.py` e
  `tests/teste_central.py`);
- 14 soluções `desafio-real.py` (capítulos 1 a 14), reconstruídas dos
  enunciados; + CH-015-R a CH-025-R enunciados em cap-15 a cap-25;
- `codigo/cap20/final/manuais.py` como **stub** deliberado, com `TODO`;
- auxiliares reconstruídos (`codigo/cap22/final/ferramentas_mcp.py`,
  `codigo/cap24/final/autoops_saude.py`, `codigo/cap25/final/avisos.py`).

**Proveniência:** os arquivos reconstruídos trazem o cabeçalho
`# RECONSTRUÍDO do manuscrito; NÃO é original do autor` e foram
reconstruídos por autorização do autor a partir da prosa e dos blocos do
manuscrito. Eles compilam e os testes passam, mas **não** são originais
confirmados nem substituem a revisão semântica humana. Consulte
[RECONSTRUCAO_CODIGO.md](RECONSTRUCAO_CODIGO.md).

Não foi localizado arquivo de licença na fonte original; nenhuma licença
foi criada ou presumida.

## Instalação

Requer Python 3.11 ou superior. Clone e instale o runtime:

```bash
git clone https://github.com/heldersouza-books/python-AI.git
cd python-AI
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Consulte [INSTALL.md](INSTALL.md) para ferramentas de desenvolvimento e
dependências de serviços externos.

`requirements-opcional.txt` foi resolvido em `pip install --dry-run` para
Python 3.11 após a remoção de CrewAI por decisão do autor (conflito com
`qdrant-client==1.21.0`). Qdrant, PostgreSQL/pgvector e demais itens
opcionais tiveram smoke tests locais, não certificação de produção; não
instale esse manifest como parte da instalação padrão.
