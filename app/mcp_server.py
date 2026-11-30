"""Servidor MCP somente leitura (SDK mcp 2.x)."""
from mcp.server import MCPServer

from . import dados

mcp = MCPServer("pix-transacoes")


@mcp.tool()
def consultar_transacao(tx_id: str) -> dict:
    """Retorna os atributos de uma transação sintética pelo id (ex.: TX0001)."""
    return dados.buscar_transacao(tx_id) or {"erro": "não encontrada"}


if __name__ == "__main__":
    mcp.run()
