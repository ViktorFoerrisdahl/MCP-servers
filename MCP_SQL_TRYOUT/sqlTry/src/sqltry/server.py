from mcp.server.mcpserver import MCPserver

mcp = MCPserver("SQL_MCP")







mcp.run(transport="streamable-http")