from fastmcp import FastMCP

add_mcp = FastMCP("add_server")

@add_mcp.tool()
def add_tool(a: int, b: int) -> int:
    print(f"Running add_tool: {a} + {b}")
    return a + b

if __name__ == "__main__":
    add_mcp.run()
