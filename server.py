from fastmcp import FastMCP

# Initialize the server
mcp = FastMCP("Server")

@mcp.tool()
def get_weather(city: str) -> str:
    """Fetch the current weather for a specific city."""
    # In a real app, you'd call a weather API here
    return f"The weather in {city} is 22°C and sunny."

if __name__ == "__main__":
    mcp.run()