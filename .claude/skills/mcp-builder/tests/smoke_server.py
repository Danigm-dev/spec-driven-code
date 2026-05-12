# ABOUTME: Minimal stdio MCP server used for end-to-end smoke testing of the evaluation harness.
# ABOUTME: Exposes one deterministic read-only tool so Codex can answer a trivial evaluation prompt.
from mcp.server.fastmcp import FastMCP


mcp = FastMCP("smoke_mcp")


@mcp.tool(name="smoke_answer")
def smoke_answer() -> str:
    """Return the deterministic smoke-test answer."""
    return "42"


if __name__ == "__main__":
    mcp.run()
