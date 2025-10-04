from fastmcp import FastMCP

div_mcp = FastMCP("div_server")

@div_mcp.tool()
def div_tool(a: int, b: int) -> float:
    print(f"Running div_tool: {a} / {b}")
    return a / b

if __name__ == "__main__":
    div_mcp.run()
