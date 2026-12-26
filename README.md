# Python for AI and Automation

Repositório oficial: <https://github.com/heldersouza-books/python-AI>. Em 2026-12-26, a API do GitHub informou que ele está vazio (HTTP 409).

## Estado deste pacote

Este pacote é **incompleto e não está aprovado para publicação**. `codigo/` contém os 42 arquivos montados no workspace, não um snapshot original confirmado. O snapshot reconstruído candidato foi deliberadamente excluído.

Continuam ausentes os 18 grupos multi-bloco, os seis testes completos, os 14 arquivos `desafio-real.py` e `codigo/cap20/manuais.py`. Não trate as citações no livro como prova de que esses arquivos já estão neste pacote. O autor precisa fornecer/publicar os originais e confirmar os caminhos antes da publicação.

Não foi localizado arquivo de licença na fonte original; nenhuma licença foi criada ou presumida.

## Instalação

Requer Python 3.11 ou superior. Clone e instale o runtime:

```bash
git clone https://github.com/heldersouza-books/python-AI.git
cd python-AI
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Consulte [INSTALL.md](INSTALL.md) para ferramentas de desenvolvimento e dependências de serviços externos. Os seis testes completos não estão presentes neste pacote.

`requirements-opcional.txt` não resolve atualmente: CrewAI requer `qdrant-client~=1.14.3`, enquanto o manifest fixa `qdrant-client==1.21.0`. Qdrant e pgvector permanecem opcionais e não testados em produção; não instale esse manifest como parte da instalação padrão.
