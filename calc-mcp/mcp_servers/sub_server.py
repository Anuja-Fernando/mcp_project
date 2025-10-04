from fastmcp import FastMCP

sub_mcp = FastMCP("sub_server")

@sub_mcp.tool()
def sub_tool(a: int, b: int) -> int:
    print(f"Running sub_tool: {a} - {b}")
    return a - b

if __name__ == "__main__":
    sub_mcp.run()
