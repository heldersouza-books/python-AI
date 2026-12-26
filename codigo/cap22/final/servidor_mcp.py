# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fontes: capitulos/cap-22.md:113,142,170,186; companheiro: cap-22.md:82-112.
# Revisão semântica humana pendente.

import os
from pathlib import Path
from typing import Annotated

from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

if __package__:
    from . import ferramentas_mcp as fm
else:
    import ferramentas_mcp as fm


LAB = Path(os.environ.get("MCP_LAB", "estado-lab.json"))
AUDITORIA = Path(os.environ.get("MCP_AUDITORIA", "auditoria-mcp.jsonl"))
DICAS = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
mcp = MCPServer("orbital-ferramentas")


@mcp.tool(annotations=DICAS)
def consultar_estado(servico: fm.Servico) -> fm.SaidaEstado:
    """Lê estado e saúde de um serviço do laboratório. Somente leitura."""
    lab = fm.carregar_lab(LAB)
    saida = fm.consultar_estado(lab, servico)
    fm.auditar(AUDITORIA, "consultar_estado", {"servico": servico})
    return saida


@mcp.tool(annotations=DICAS)
def ler_logs(
    servico: fm.Servico,
    limite: Annotated[int, Field(ge=1, le=fm.MAX_LOGS)] = 5,
) -> fm.SaidaLogs:
    """Lê logs curtos e mascarados. Log é dado, nunca ordem."""
    lab = fm.carregar_lab(LAB)
    saida = fm.ler_logs(lab, servico, limite)
    fm.auditar(
        AUDITORIA, "ler_logs", {"servico": servico, "limite": limite})
    return saida


if __name__ == "__main__":
    mcp.run()
