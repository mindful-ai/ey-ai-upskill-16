"""
mcp_cyber_client.py

Standalone MCP client connecting to the FastAPI-mounted FastMCP server
at http://127.0.0.1:8001/mcp, listing available tools, and running a
LangChain agent created with create_agent().

Prerequisites:
    1. Start the server in a separate terminal:
       python mcp_cyber_tools_server.py
    2. Set your Groq API key:
       set GROQ_API_KEY=your_api_key   (Windows CMD)
       $env:GROQ_API_KEY="your_api_key" (PowerShell)

Requirements:
    pip install langchain langchain-groq langchain-mcp-adapters requests

Run:
    python mcp_cyber_client.py
"""

import asyncio
import os
import sys
import requests
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient

SERVER_BASE_URL = "http://127.0.0.1:8001"
MCP_ENDPOINT_URL = f"{SERVER_BASE_URL}/mcp"
HEALTH_ENDPOINT_URL = f"{SERVER_BASE_URL}/health"


def check_server_health() -> bool:
    """Verify the FastAPI-mounted MCP server is reachable before connecting."""
    try:
        resp = requests.get(HEALTH_ENDPOINT_URL, timeout=5)
        resp.raise_for_status()
        print("Server Status:", resp.json())
        return True
    except requests.exceptions.RequestException as e:
        print(f"Error: Could not reach MCP server at {HEALTH_ENDPOINT_URL}")
        print(f"Details: {e}")
        print("Make sure 'python mcp_cyber_tools_server.py' is running first.")
        return False


async def main():
    if not check_server_health():
        sys.exit(1)

    if not os.environ.get("GROQ_API_KEY"):
        print("Error: GROQ_API_KEY environment variable is not set.")
        sys.exit(1)

    # 1. Connect to the Streamable HTTP MCP endpoint
    client = MultiServerMCPClient(
        {
            "cyber": {
                "transport": "streamable_http",
                "url": MCP_ENDPOINT_URL,
            }
        }
    )

    # 2. Fetch tools exposed by the FastMCP server
    tools = await client.get_tools()

    print("\nAvailable Tools\n----------------")
    for t in tools:
        first_line = t.description.splitlines()[0] if t.description else ""
        print(f"- {t.name}: {first_line}")

    # 3. Initialize the LLM
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        api_key=os.environ.get("GROQ_API_KEY"),
    )

    # 4. Create the agent with the loaded MCP tools
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=(
            "You are a cybersecurity analyst assistant. "
            "Use the available MCP tools to retrieve accurate CVE details, "
            "EPSS scores, CISA KEV entries, MITRE ATT&CK techniques, and CIS policy answers."
        ),
    )

    # 5. Invoke the agent with a test query
    query = "Check the EPSS score and CISA KEV status for CVE-2024-3094"
    print(f"\nUser Query: {query}\n")

    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": query}]}
    )

    # Optional: Print intermediate tool calls made by the agent
    print("Tool Calls Trace\n----------------")
    for msg in result["messages"]:
        if getattr(msg, "tool_calls", None):
            for tc in msg.tool_calls:
                print(f"-> Called '{tc['name']}' with args: {tc['args']}")

    # Print final assistant answer
    print("\nFinal Agent Response\n--------------------")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())