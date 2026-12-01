"""Standalone MCP server exposing the draft registration tool."""
import os
from fastmcp import FastMCP
from .config import APP_NAME
from .tools import save_lead_draft

mcp = FastMCP(f"{APP_NAME.lower().replace(' ', '-')}-tools")


@mcp.tool
def create_lead_draft(
    service_interest: str,
    goal: str,
    budget_eur: str,
    region: str,
    preferred_mode: str,
    contact: str,
    notes: str = "",
) -> str:
    """Register a non-binding service request for human review; this does not confirm a transaction."""
    return save_lead_draft.invoke({
        "service_interest": service_interest,
        "goal": goal,
        "budget_eur": budget_eur,
        "region": region,
        "preferred_mode": preferred_mode,
        "contact": contact,
        "notes": notes,
    })


if __name__ == "__main__":
    mcp.run(
        transport=os.getenv("MCP_TRANSPORT", "stdio"),
        # Bind to loopback locally; override MCP_HOST only when remote access is required.
        host=os.getenv("MCP_HOST", "127.0.0.1"),
        port=int(os.getenv("MCP_PORT", "8001")),
    )
