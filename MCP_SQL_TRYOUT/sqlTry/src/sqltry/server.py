from mcp.server.mcpserver import MCPServer
from sqltry import functions

mcp = MCPServer("SQL_MCP")

@mcp.tool()
def ListAllTables() -> list[str]:
    """
    Brief:
    This tool return a list of all the tables that are in the database currently.

    Args:
    No arguments needed

    Returns:
    A list of all the tables
    """
    return functions.ShowAllTables()


if __name__ == "__main__":
    mcp.run(transport="stdio")
