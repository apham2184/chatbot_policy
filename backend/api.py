# -*- coding: utf-8 -*-
"""FastAPI RESTful API server for the RAG Chatbot."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.chatbot import Chatbot

# ── Pydantic Models ─────────────────────────────────────────────────────

class ConfigureRequest(BaseModel):
    api_key: str = Field(..., min_length=1, description="Google Gemini API key")


class ConfigureResponse(BaseModel):
    status: str
    message: str
    segments: int


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User question")


class SourceItem(BaseModel):
    text: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    time: float


class StatusResponse(BaseModel):
    status: str
    url: str | None = None


class HealthResponse(BaseModel):
    status: str = "ok"


# ── App Setup ───────────────────────────────────────────────────────────

app = FastAPI(
    title="RAG Chatbot API",
    description="RESTful API for the Presight.io Privacy Policy Chatbot",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global chatbot instance
chatbot_instance: Chatbot | None = None


# ── Endpoints ───────────────────────────────────────────────────────────

@app.get("/api/health", response_model=HealthResponse)
def health():
    """Health check."""
    return HealthResponse()


@app.get("/api/status", response_model=StatusResponse)
def status():
    """Return the current chatbot status."""
    if chatbot_instance and chatbot_instance.ready:
        return StatusResponse(status="ready", url=chatbot_instance.url)
    return StatusResponse(status="not_initialized")


@app.post("/api/configure", response_model=ConfigureResponse)
def configure(body: ConfigureRequest):
    """Initialise the chatbot with the given API key."""
    global chatbot_instance

    try:
        chatbot_instance = Chatbot(api_key=body.api_key)
        return ConfigureResponse(
            status="ready",
            message=(
                f"Chatbot initialized! Crawled {len(chatbot_instance.data)} "
                f"segments from presight.io/privacy-policy."
            ),
            segments=len(chatbot_instance.data),
        )
    except Exception as e:
        chatbot_instance = None
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat", response_model=ChatResponse)
def chat(body: ChatRequest):
    """Send a question and receive an AI-generated answer."""
    if not chatbot_instance or not chatbot_instance.ready:
        raise HTTPException(
            status_code=400,
            detail="Chatbot not initialized. Please configure it first.",
        )

    try:
        result = chatbot_instance.make_request(body.message)
        return ChatResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Run ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    from config import API_HOST, API_PORT

    uvicorn.run("backend.api:app", host=API_HOST, port=API_PORT, reload=True)
