# Instalação

> **Pacote com arquivos reconstruídos:** além dos 42 arquivos montados,
> `codigo/` inclui 18 grupos multi-bloco, 6 testes e 14 `desafio-real.py`
> reconstruídos do manuscrito (não são originais confirmados) e o stub
> `codigo/cap20/final/manuais.py`. Veja `README.md` e
> `RECONSTRUCAO_CODIGO.md`.

Pré-requisitos:
- Python 3.11 ou superior.
- pip disponível no mesmo ambiente que executará o Python.

Criar e ativar o ambiente virtual:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Instalar as dependências de runtime:

```bash
python -m pip install -r requirements.txt
```

Instalar as ferramentas de desenvolvimento:

```bash
python -m pip install -r requirements-dev.txt
```

O Playwright exige a instalação separada do navegador Chromium:

```bash
python -m playwright install chromium
```

Os exemplos com `docker` exigem Docker Engine disponível. Os exemplos com Ollama, SSH, MCP, APIs externas e credenciais podem exigir configuração ou serviços externos descritos no livro.

O capítulo 24 cita a auditoria de dependências (runtime e desenvolvimento):

```bash
python -m pip_audit -r requirements.txt -r requirements-dev.txt
```

Os testes reconstruídos podem ser executados com:

```bash
python -m pytest test_fund05.py teste_llm_local.py teste_local.py tests/test_autoops_saude.py tests/test_cap26.py tests/teste_central.py -q
```

Este documento descreve o ambiente necessário. Não execute os comandos como parte desta etapa.
