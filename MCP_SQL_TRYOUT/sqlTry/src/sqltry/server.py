from mcp.server.mcpserver import MCPServer
from sqltry import functions

mcp = MCPServer("SQL_MCP")

@mcp.tool()
def ListAllTables() -> list[str]:
    """
    Brief:
    Returns the names of all tables in the Dynamics database as a JSON list. Call this first to find valid table names.

    Args:
    No arguments needed

    Returns:
    A list of all the tables
    """
    return functions.ShowAllTables()


if __name__ == "__main__":
    mcp.run(transport="stdio")
