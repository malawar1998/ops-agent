"""Optional read-only MCP integration (official Python SDK v1)."""
import os
from mcp.server.fastmcp import FastMCP
from agent import Store
mcp=FastMCP('Synthetic support desk')
@mcp.tool()
def lookup_ticket(ticket_id: str) -> dict:
    """Read synthetic ticket status; no write capability is exposed."""
    return Store(os.getenv('SUPPORT_DB','support.db')).lookup(ticket_id)
if __name__=='__main__': mcp.run(transport='stdio')
