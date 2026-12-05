"""Step 4: MCP. Our handwritten tool is replaced by the official MongoDB MCP server.
Run: uv run steps/step_4_mcp.py (or the Run button in PyCharm). Change QUESTION to ask something else.
"""
import asyncio
import os
from anthropic import Anthropic
from dotenv import load_dotenv
from mcp import Client, StdioServerParameters

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"
MAX_STEPS = 8
SYSTEM = "You are a movie expert. Answer in 2 or 3 sentences. The database is sample_mflix. Check the collection schema before querying."
QUESTION = "What is the best rated movie released in 2004?"
ALLOWED = {"find", "aggregate", "count", "collection-schema", "list-collections"}
server = StdioServerParameters(command="mongodb-mcp-server", env={
    "MDB_MCP_CONNECTION_STRING": os.environ["MDB_MCP_CONNECTION_STRING"],
    "MDB_MCP_READ_ONLY": "true",
    "MDB_MCP_MAX_DOCUMENTS_PER_QUERY": "20",
    "MDB_MCP_DISABLED_TOOLS": "atlas",
})


def ask(messages, tools):
    return client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM, tools=tools, messages=messages)


async def run_tools(mcp, content):
    results = []
    for block in content:
        if block.type == "tool_use":
            print("🔧", block.name, block.input)
            result = await mcp.call_tool(block.name, block.input)
            output = "\n".join(c.text for c in result.content)
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
    return results


async def main(question):
    async with Client(server) as mcp:
        tools = [{"name": t.name, "description": t.description, "input_schema": t.input_schema}
                 for t in (await mcp.list_tools()).tools if t.name in ALLOWED]
        messages = [{"role": "user", "content": question}]
        for step in range(MAX_STEPS):
            print(f"--- step {step + 1}")
            response = ask(messages, tools)
            if response.stop_reason != "tool_use":
                break
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": await run_tools(mcp, response.content)})
    print(response.content[-1].text)


asyncio.run(main(QUESTION))
