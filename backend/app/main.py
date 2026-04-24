from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any
from fastapi.middleware.cors import CORSMiddleware

from .agent import run_agent
from .database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    status: str
    response: Any


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    result = run_agent(req.message)

    return {
        "status": "success",
        "response": result
    }