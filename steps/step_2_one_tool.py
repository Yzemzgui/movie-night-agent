"""Step 2: one handwritten tool. The model asks, our code runs it, the model answers.
Run: uv run steps/step_2_one_tool.py (or the Run button in PyCharm). Change QUESTION to ask something else.
"""
import json
import os
from anthropic import Anthropic
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
client = Anthropic()
MODEL = "claude-sonnet-5-5"
SYSTEM = "You are a movie expert. Answer in 2 or 3 sentences."
QUESTION = "What is the best rated movie released in 2004?"
movies = MongoClient(os.environ["MDB_MCP_CONNECTION_STRING"])["sample_mflix"]["movies"]


def find_movies(filter):
    fields = {"_id": 0, "title": 1, "year": 1, "genres": 1, "directors": 1, "runtime": 1, "imdb": 1}
    return list(movies.find(filter, fields).sort("imdb.rating", -1).limit(5))


TOOLS = [{
    "name": "find_movies",
    "description": "Find movies in our MongoDB collection. Fields: title, year, genres, directors, runtime, imdb.rating, imdb.votes.",
    "input_schema": {"type": "object",
        "properties": {"filter": {"type": "object", "description": "MongoDB filter"}},
        "required": ["filter"]},
}]


def ask(messages):
    return client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM, tools=TOOLS, messages=messages)


def run_tools(content):
    results = []
    for block in content:
        if block.type == "tool_use":
            print("🔧", block.name, block.input)
            output = json.dumps(find_movies(**block.input))
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
    return results


messages = [{"role": "user", "content": QUESTION}]
response = ask(messages)
messages.append({"role": "assistant", "content": response.content})
messages.append({"role": "user", "content": run_tools(response.content)})
response = ask(messages)
print(response.content[-1].text)
