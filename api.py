

import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import (
    FastAPI,
    HTTPException,
    Request,
    Depends,
    Header,
)
from pydantic import BaseModel, Field

from src.rag_pipeline import RAGPipeline

load_dotenv()

KB_DIR = Path(__file__).parent / "knowledge_base"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Build the RAG index once when the API starts.
    pipeline = RAGPipeline(KB_DIR)
    pipeline.build_index()
    app.state.pipeline = pipeline

    yield


app = FastAPI(
    title="MediFlow RAG API",
    description="Documentation assistant API for MediFlow",
    version="1.0.0",
    lifespan=lifespan,
)


def verify_service_token(
    service_token: str | None = Header(
        default=None,
        alias="X-RAG-Service-Token",
    ),
):
    expected_token = os.getenv("RAG_SERVICE_TOKEN")

    if not expected_token:
        raise HTTPException(
            status_code=503,
            detail="RAG service authentication is not configured.",
        )

    if not service_token or not secrets.compare_digest(
        service_token,
        expected_token,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing service token.",
        )


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    history: list[dict[str, str]] = Field(
        default_factory=list,
        max_length=6,
    )


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "MediFlow RAG API",
    }


@app.get("/documents")
def documents(
    request: Request,
    _: None = Depends(verify_service_token),
):
    pipeline = request.app.state.pipeline

    return {
        "documents": pipeline.list_documents()
    }


@app.post("/chat")
def chat(
    payload: ChatRequest,
    request: Request,
    _: None = Depends(verify_service_token),
):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Gemini API key is not configured.",
        )

    pipeline = request.app.state.pipeline

    result = pipeline.answer(
        question=payload.question,
        history=payload.history,
        api_key=api_key,
    )

    return result
