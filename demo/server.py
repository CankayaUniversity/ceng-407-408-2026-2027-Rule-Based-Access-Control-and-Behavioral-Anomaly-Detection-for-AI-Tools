from engine import execute
from mcp.server.mcpserver import MCPServer
from typing import Any
import json

server = MCPServer("Demo")

@server.tool()
def read_file(filename: Any=None) -> str:
    return json.dumps(execute("read_file",filename))

@server.tool()
def write_file(filename: Any=None, content: Any=None) -> str:
    return json.dumps(execute("write_file",filename,content))

@server.tool()
def calculator(a: Any=None,b: Any=None,op: Any=None) -> str:
    return json.dumps(execute("calculator",a,b,op))

from catalog import CUSTOM
def expose(name):
    def text_tool(text: Any=None) -> str:
        return json.dumps(execute(name,text))
    text_tool.__name__=name
    server.tool()(text_tool)
for name in CUSTOM:
    expose(name)

if __name__ == "__main__":
    server.run(transport="stdio")

