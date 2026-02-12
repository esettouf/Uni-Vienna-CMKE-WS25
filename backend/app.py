from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Any, Dict
from answer_generator import generate_answer

app = FastAPI()

class ChatRequest(BaseModel):
    query: str
    history: List[Any] = []

# Endpoint returns OpenAI-style answers to query
@app.post("/chat")
def chat(req: ChatRequest):
    # generate_answer --> gibt OpenAI-style dict zurück
    response = generate_answer(req.query, req.history)
    return response

@app.get("/health")
def health():
    return {"status": "ok"}