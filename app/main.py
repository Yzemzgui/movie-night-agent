"""Web server: GET / serves the page, POST /ask runs the agent."""
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from app.agent import run_agent

app = FastAPI()


class Question(BaseModel):
    question: str


@app.get("/")
def index():
    return FileResponse("app/index.html")


@app.post("/ask")
async def ask(body: Question):
    return await run_agent(body.question)
