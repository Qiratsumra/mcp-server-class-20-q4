import asyncio
import os
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled
from agents.mcp import MCPServerStdio
from dotenv import load_dotenv

load_dotenv()
set_tracing_disabled(disabled=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = AsyncOpenAI(
    api_key=GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.5-flash",
    openai_client=client
)


async def main():

    print("🚀 Starting MCP Agent...\n")

    async with MCPServerStdio(
        params={
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-github"],
            "env": {
                **os.environ,
                "GITHUB_PERSONAL_ACCESS_TOKEN": os.getenv("GITHUB_TOKEN")
            }
        },
        client_session_timeout_seconds=30
    ) as github_server, MCPServerStdio(       # ✅ geocode-mcp added
        params={
            "command": "uvx",                 # uses uvx just like your reference code
            "args": ["geocode-mcp"],
            # "env": {**os.environ}             # no API key needed, 100% free!
        },
        client_session_timeout_seconds=30
    ) as geocode_server:

        print("✅ Connected to GitHub MCP Server!\n")
        print("✅ Connected to Geocode MCP Server!\n")

        agent = Agent(
            name="Personal AI Assistant",
            model=model,
            instructions="""
            You are a personal AI assistant.
            You have access to the following tools:
            - GitHub tools: manage repositories, issues, pull requests, code etc.
            - Geocode tools: search places, addresses, coordinates, location info etc.
              When using geocode tools:
              - DO NOT provide GPS coordinates (latitude/longitude)
              - Provide full address and simple description of the location
              - Tell the user which city, area, or province the place is in
              - Keep it conversational and easy to understand
            Use the available tools whenever needed to complete tasks.
            """,
            mcp_servers=[github_server, geocode_server],  # ✅ both servers
        )

        print("✅ Agent is ready!\n")
        print("=" * 50)
        print("💬 Chat started! Type 'exit' or 'quit' to stop.\n")

        conversation_history = []

        while True:
            task = input("You: ").strip()

            if not task:
                continue

            if task.lower() in ["exit", "quit"]:
                print("👋 Goodbye!")
                break

            conversation_history.append({"role": "user", "content": task})

            result = await Runner.run(
                agent,
                input=conversation_history
            )

            response = result.final_output
            print(f"\n🤖 Agent: {response}\n")
            print("-" * 50)

            conversation_history.append({"role": "assistant", "content": response})


if __name__ == "__main__":
    asyncio.run(main())