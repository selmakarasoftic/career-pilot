from mcp.server.fastmcp import FastMCP


mcp = FastMCP("CareerPilot")


if __name__ == "__main__":
    mcp.run(transport="stdio")
