from mcp.server.mcpserver import MCPServer

# Create MCP server
mcp = MCPServer("Behavior Analysis Pilot")


@mcp.tool()
def add_numbers(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@mcp.tool()
def multiply_numbers(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


@mcp.tool()
def count_words(text: str) -> int:
    """Count the words in a given text."""
    return len(text.split())


# Start the MCP server
if __name__ == "__main__":
    mcp.run(transport="stdio")