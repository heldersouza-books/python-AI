# Instalação

> **Pacote provisório incompleto:** inclui 42 arquivos montados, não confirmados como originais. Os 18 grupos multi-bloco, seis testes completos e 14 desafios continuam ausentes; veja `README.md` e não use este pacote como entrega final do livro.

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

O capítulo 24 cita a auditoria de dependências:

```bash
python -m pip_audit -r requirements-dev.txt
```

Este documento descreve o ambiente necessário. Não execute os comandos como parte desta etapa.
