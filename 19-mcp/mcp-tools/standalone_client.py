import asyncio
import os
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_groq import ChatGroq
from langchain.agents import create_agent


async def main():
    client = MultiServerMCPClient(
        {
            "cyber": {
                "transport": "streamable_http",
                "url": "http://127.0.0.1:8001/mcp",
            }
        }
    )

    tools = await client.get_tools()
    print("\nAvailable Tools\n----------------")
    for t in tools:
        print(t.name)

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        api_key=os.environ.get("GROQ_API_KEY"),
    )

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="You are a cybersecurity analyst assistant. Use the MCP tools to look up accurate vulnerability, threat intelligence, and policy data.",
    )

    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "Check the EPSS score and CISA KEV status for CVE-2024-3094"}]}
    )

    print("\nAgent Response\n----------------")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())