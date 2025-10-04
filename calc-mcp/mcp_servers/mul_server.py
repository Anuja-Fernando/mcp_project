from fastmcp import FastMCP

mul_mcp = FastMCP("mul_server")

@mul_mcp.tool()
def mul_tool(a: int, b: int) -> int:
    print(f"Running mul_tool: {a} * {b}")
    return a * b

if __name__ == "__main__":
    mul_mcp.run()
