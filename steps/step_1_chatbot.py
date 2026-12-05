"""Step 1: a chatbot. One LLM call, no tools.
Run: uv run steps/step_1_chatbot.py (or the Run button in PyCharm). Change QUESTION to ask something else.
"""
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()
MODEL = "claude-haiku-5-5"
SYSTEM = "You are a movie expert. Answer in 2 or 3 sentences."
QUESTION = "How many movies in our database are rated above 8?"

messages = [{"role": "user", "content": QUESTION}]
response = client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM, messages=messages)
print(response.content[-1].text)
