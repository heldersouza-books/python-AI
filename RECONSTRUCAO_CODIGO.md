# Relatório de reconstrução do código

## Escopo e proveniência

Executado conforme autorização do autor, a partir dos blocos e da prosa do
manuscrito. Nenhum snapshot candidato foi tratado como código original.
Todos os arquivos novos têm cabeçalho que os identifica como reconstruídos em
2026-12-26 e informa que a revisão semântica humana está pendente.

Os arquivos compilam, mas isso não confirma equivalência com uma solução do
autor, fidelidade integral aos exemplos, compatibilidade com todo serviço
externo ou prontidão para publicação. Nenhum dos serviços externos da Fase D
foi instalado ou testado nesta etapa.

## 18 grupos multi-bloco solicitados

| Arquivo | Fontes Markdown | Blocos | Complementos de fechamento | `py_compile` / `ast.parse` | Observação |
|---|---|---:|---|---|---|
| `codigo/cap14/final/robo.py` | `cap-14.md:74,105,140,178,205,233,268` | 7 | Imports, configuração, validação de destino, fluxo Playwright e CLI | OK | Requer portal e credenciais para execução integrada |
| `codigo/cap15/final/servidores.py` | `cap-15.md:68,91,120,164,202,225` | 6 | Validação de hosts, lista limitada, execução SSH concorrente e CLI | OK | SSH não testado |
| `codigo/cap16/final/rede.py` | `cap-16.md:70,103,123,149,211` | 5 | Máscara, avaliação, plano, execução condicionada e CLI | OK | Netmiko/roteador não testados |
| `codigo/cap17/final/conteineres.py` | `cap-17.md:71,106,151,171` | 4 | Resumo, decisão, confirmação explícita, auditoria e CLI | OK | Docker/Podman não testados |
| `codigo/cap18/final/explicador.py` | `cap-18.md:71,88,113,136,163` | 5 | Máscara, teto, transporte local e CLI | OK | Ollama não testado |
| `codigo/cap19/final/triagem.py` | `cap-19.md:69,100,129,149` | 4 | Modelo Pydantic, limites, transporte e fila | OK | Ollama não testado |
| `codigo/cap20/final/indice.py` | `cap-20.md:70,99` | 2 | Fragmentação, leitura confinada, embeddings e persistência | OK | A integração RAG permanece incompleta |
| `codigo/cap21/final/agente.py` | `cap-21.md:157,183,206,232` | 4 | Laço limitado, transporte local, conferência e aprovação | OK | Ollama não testado |
| `codigo/cap21/final/ferramentas.py` | `cap-21.md:70,93,125` | 3 | Modelos fechados, leitura mascarada, proposta e auditoria | OK | Dados de laboratório necessários |
| `codigo/cap22/final/servidor_mcp.py` | `cap-22.md:113,142,170,186` | 4 | Casca MCP, transporte stdio e funções expostas | OK | SDK importado; transporte/cliente MCP não executados |
| `codigo/cap23/final/banco.py` | `cap-23.md:90,101,136,163,185` | 5 | Schema, validação, gravação, consulta, resumo e CLI | OK | SQLite local, sem painel |
| `codigo/cap23/final/painel.py` | `cap-23.md:204,229,253` | 3 | Fábrica FastAPI, autenticação, três rotas e HTML escapado | OK | Servidor não iniciado |
| `codigo/cap24/tests/test_autoops_saude.py` | `cap-24.md:105,135` | 2 | Imports, casos inválidos, `Mock`, `tmp_path` e testes do relatório | OK | Cópia executável também em `tests/` da raiz |
| `codigo/cap25/final/nucleo.py` | `cap-25.md:128,177,199,216,255,324` | 6 | Contratos, coleta, hash, máscara e histórico SQLite | OK | Projeto reconstruído, revisão semântica pendente |
| `codigo/cap25/final/diagnostico.py` | `cap-25.md:236,274` | 2 | Pedido Ollama, validação, vínculo de serviço e confiança | OK | Ollama não testado |
| `codigo/cap25/final/decisao.py` | `cap-25.md:363,388,407` | 3 | Frase exata, cópia prévia, alteração apenas no laboratório e conferência | OK | Correção é simulação em arquivo local |
| `codigo/cap25/final/central.py` | `cap-25.md:297,441` | 2 | Rodada, pausa, trava, propostas, avisos, decisão e CLI | OK | Integração somente com dublê nos testes |
| `codigo/cap26/final/agente_prod.py` | `cap-26.md:77,133,197,254` | 4 | Prompt, validação fechada, memória SQLite e orquestração simulada | OK | Biblioteca padrão; ações não executam operações externas |

### Arquivos auxiliares reconstruídos

| Arquivo | Fonte | Motivo |
|---|---|---|
| `codigo/cap22/final/ferramentas_mcp.py` | `cap-22.md:82-112` | O servidor solicitado depende do núcleo MCP de leitura descrito como primeiro arquivo do capítulo |
| `codigo/cap24/final/autoops_saude.py` | `cap-24.md:81-99` | Implementação necessária para os testes pedidos |
| `codigo/cap25/final/avisos.py` | `cap-25.md:343` e prosa adjacente | O fluxo da central depende da caixa local/webhook e da regra enviar-antes-de-marcar |
| `codigo/fund05/final/fund05.py` | `fund-05.md:145-153` | Acrescentados imports ausentes e `linhas_do_arquivo`, que a prosa afirma fazer parte do arquivo |

O `ToolAnnotations` disponível na venv local recebe `readOnlyHint` e
`openWorldHint` em camelCase. A reconstrução usa esses nomes de API em vez dos
nomes snake_case exibidos no fragmento. A assinatura foi inspecionada na venv;
deve ser conferida novamente contra a versão fixada `mcp==2.4.0` antes da
publicação. Nenhum servidor MCP foi iniciado.

## `cap20/manuais.py`

O arquivo existe como stub deliberado, compilável e com `TODO` que aponta para
`cap-20.md:60-180`. A prosa descreve a interface, mas não contém a integração
completa de busca, geração e validação de citações. O `consulta.py` já presente
na árvore montada também é fragmentário; não foi completado por suposição.
Portanto `manuais.py` não executa uma consulta RAG e não deve ser apresentado
como implementação funcional.

## 25 soluções `desafio-real.py`

| Arquivo | Enunciado | Compilação / AST | Smoke test |
|---|---|---|---|
| `codigo/cap01/final/desafio-real.py` | `cap-01.md:377-385` | OK | Executado; saída livre/total/usado |
| `codigo/cap02/final/desafio-real.py` | `cap-02.md:374-382` | OK | Executado com `pc.sala.2`; válido |
| `codigo/cap03/final/desafio-real.py` | `cap-03.md:406-414` | OK | Tentativa de conexão aos três IPs de documentação terminou com falha; nenhum serviço de teste ativo |
| `codigo/cap04/final/desafio-real.py` | `cap-04.md:546-554` | OK | Executado; três grupos de inventário |
| `codigo/cap05/final/desafio-real.py` | `cap-05.md:432-440` | OK | Executado; rede `/25`, broadcast, tamanho e pertencimento |
| `codigo/cap06/final/desafio-real.py` | `cap-06.md:451-459` | OK | Apenas `--help`; conexão não executada |
| `codigo/cap07/final/desafio-real.py` | `cap-07.md:420-428` | OK | Simulação em pasta temporária; nenhum arquivo movido |
| `codigo/cap08/final/desafio-real.py` | `cap-08.md:523-531` | OK | Executado com CSV/configuração temporários; linha válida |
| `codigo/cap09/final/desafio-real.py` | `cap-09.md:515-523` | OK | Executado com CSV temporário; total agrupado correto |
| `codigo/cap10/final/desafio-real.py` | `cap-10.md:510-518` | OK | Executado em modo somente leitura |
| `codigo/cap11/final/desafio-real.py` | `cap-11.md:516-524` | OK | Executado em modo silencioso com arquivo temporário |
| `codigo/cap12/final/desafio-real.py` | `cap-12.md:708-716` | OK | Sem token, encerrou antes da rede com código 1 esperado |
| `codigo/cap13/final/desafio-real.py` | `cap-13.md:505-513` | OK | Primeiro alerta local testado; arquivo de estado com modo `0600` |
| `codigo/cap14/final/desafio-real.py` | `cap-14.md:508-516` | OK | Apenas `--help`; portal e credenciais não testados |

| `codigo/cap15/final/desafio-real.py` | `cap-15.md:450` CH-015-R | OK | Dublê disco+memória; CLI sem SSH sai 1 |
| `codigo/cap16/final/desafio-real.py` | `cap-16.md:390` CH-016-R | OK | Dublê conforme/fora; backups mascarados 600 |
| `codigo/cap17/final/desafio-real.py` | `cap-17.md:339` CH-017-R | OK | Dublê healthy/exited; nome fora recusado |
| `codigo/cap18/final/desafio-real.py` | `cap-18.md:361` CH-018-R | OK | Último traceback mascarado, sem modelo |
| `codigo/cap19/final/desafio-real.py` | `cap-19.md:361` CH-019-R | OK | Só urgente/revisar validados |
| `codigo/cap20/final/desafio-real.py` | `cap-20.md:376` CH-020-R | OK | Dublês; só “não sei”, citação conferida |
| `codigo/cap21/final/desafio-real.py` | `cap-21.md:441` CH-021-R | OK | Contagem por evento, sem conteúdo |
| `codigo/cap22/final/desafio-real.py` | `cap-22.md:390` CH-022-R | OK | Catálogo impresso, servidor não ligado |
| `codigo/cap23/final/desafio-real.py` | `cap-23.md:462` CH-023-R | OK | SQLite somente leitura, falhas mascaradas |
| `codigo/cap24/final/desafio-real.py` | `cap-24.md:449` CH-024-R | OK | Obrigatórios/versões fixadas, sem rede |
| `codigo/cap25/final/desafio-real.py` | `cap-25.md:723` CH-025-R | OK | Pendentes + resumo, sem modelo/rede |

Todos foram construídos como soluções mínimas a partir do enunciado; nenhum é
solução oficial do autor. O smoke test inicial do cap. 3 tentou conectar aos
endereços de documentação e recebeu falha nos três alvos. A ajuda foi então
ajustada para terminar antes de qualquer conexão; nenhuma tentativa foi
repetida. O primeiro teste manual de célula do cap. 9 verificou a coluna errada
(o relatório agrega por departamento e não grava a categoria); o smoke foi
corrigido para conferir o total agregado. Esse primeiro resultado não é
contabilizado como falha do programa.

## Testes reconstruídos

Comando executado em cada arquivo: `python -m pytest <arquivo> -q`, usando a
venv Python 3.11. Todos os dublês atuam na fronteira; não houve chamada a modelo
ou serviço externo.

| Arquivo | Código de saída final | Saída final | Tempo real |
|---|---:|---|---:|
| `test_fund05.py` | 0 | 6 passed | 0,388 s |
| `teste_llm_local.py` | 0 | 3 passed | 0,487 s |
| `teste_local.py` | 0 | 2 passed | 0,607 s |
| `tests/test_autoops_saude.py` | 0 | 11 passed | 0,506 s |
| `tests/test_cap26.py` | 0 | 10 passed; 11 subtests passed (`unittest`) | 0,489 s |
| `tests/teste_central.py` | 0 | 10 passed | 0,605 s |

Na primeira execução da suíte da central, três testes falharam por divergência
no nome de um helper de teste; o nome foi corrigido e a execução final passou.
O manuscrito anuncia “63 checagens” da central, mas não publica os 63 casos
individuais. A suíte reconstruída cobre as categorias descritas (lista fechada,
aprovação, pausa/trava, máscara, avisos, webhook e histórico), sem fabricar
uma contagem de 63 casos.

## Verificação mecânica e limitações

- `python -m py_compile` sobre todos os `.py` sob `codigo/` e os seis testes da
  raiz: exit 0.
- `ast.parse` sobre os mesmos caminhos: **84 arquivos**, todos aceitos.
- Importados sem serviço: módulos de cap. 14–25 e `agente_prod.py`: 20/20
  importações concluídas.
- Smoke tests locais adicionais: caminhos sem serviço executados conforme a
  tabela. O cap. 3 falhou em rede sem listener; o cap. 12 terminou
  intencionalmente antes de chamar a API por ausência de token.
- Não testados: Ollama, Docker/Podman, SSH/Netmiko, portal Playwright,
  PostgreSQL/pgvector, Qdrant, cliente MCP, painel FastAPI servido e API de
  chamados.
- `manuais.py` é um stub explícito; a integração RAG do capítulo 20 permanece
  incompleta.
- A revisão semântica humana de todo o código reconstruído continua pendente.

## Correções da Fase C

As três alterações autorizadas foram aplicadas após a verificação da Fase B.
O teste do cliente LLM foi reexecutado depois da validação IPv4: 3 passed,
exit 0, 0,324 s. A célula Excel foi verificada com quatro valores de teste e a
fórmula de total permaneceu ativa. O comando de `pip-audit` foi corrigido no
texto, mas não executado. Evidências detalhadas em
`CORRECOES_EDITORIAIS.md`; PDF/EPUB ainda não foram regenerados.

## Fechamento das pendências 1 e 2 — 2026-12-26

### Pendência 2 — texto ↔ `teste_local.py` caps. 19–25: FIXADO

Os sete arquivos eram testes simulados e imprimiam apenas o resumo do
`unittest`, divergindo das saídas prometidas. Foram reescritos como cenários
reais sem rede, usando os módulos de cada capítulo e dublês somente na
fronteira. Backups em `backups/pre-teste-local-20261226/cap19/` a `cap25/`.
Nenhum `.md` de capítulo foi alterado. Validação: `py_compile` e `ast.parse`
OK nos sete; execução com saída exatamente igual ao bloco “Saída de exemplo ·
python teste_local.py” dos caps. 19, 20, 21, 22, 23, 24 e 25 (diff vazio).

Ressalvas B ligadas a esta correção: `consulta.py`/`manuais.py` do cap. 20
continuam fragmentário/stub e o cenário monta busca/citação conforme a prosa;
no cap. 21, `pedido`, `diagnostico` e `correcao` são auditados pelo programa
principal do teste para fechar os 8 eventos; no cap. 22, o SDK `mcp` precisa
estar instalado conforme `requirements.txt`; no cap. 25, o aviso de correção
não é enviado automaticamente por `central.executar_decisao` e foi gerado via
`avisos.notificar`, além de campos extras reais (`novas_propostas`,
`recusado`) não aparecerem na saída abreviada do capítulo.

### Pendência 1 — `desafio-real.py` caps. 15–25: FIXADO

Os enunciados `CH-015-R` a `CH-025-R` estavam descritos com detalhe suficiente.
Foram criadas soluções mínimas reconstruídas em
`codigo/cap15/final/desafio-real.py` até `codigo/cap25/final/desafio-real.py`,
com cabeçalho `# RECONSTRUÍDO`, somente leitura/seguras e reusando os módulos
dos capítulos. Validação: `py_compile`, `ast.parse`, `--help` e smoke tests
temporários/dublês nos 11; nenhum serviço real foi acessado.

Ressalvas B: formato do arquivo de resultados do cap. 19 não é definido no
capítulo (aceitos lista JSON e linhas emitidas por `triagem.py`); busca/geração
mínimas do cap. 20 foram reconstruídas no desafio porque `consulta.py` está
quebrado e `manuais.py` é stub; lista de obrigatórios do cap. 24 foi inferida
do capítulo; cap. 25 cita `python ../desafio-real.py --pasta .` a partir de
`cap25/final`, enquanto o Apêndice G cita `python desafio-real.py --pasta .`
— arquivo criado em `cap25/final/` conforme Apêndice G, inconsistência do
`.md` mantida e registrada.

### Regeneração condicional

Nenhum `.md` de capítulo mudou nesta rodada; portanto EPUB/PDF **não foram
regenerados**, conforme instrução. Hashes mantidos: EPUB
`03d888325991150cc91d96cff6d3760d78f4bb77011d099deb3a610d5c848c9c`;
PDF `954346f464ab8bdc1ff0733c95bca8bcf58e217494a115a27be18696b70e6d35`
(494 páginas). Código e documentos foram sincronizados em
`ENTREGA_PUBLICAVEL/` sem regenerar os artefatos.
