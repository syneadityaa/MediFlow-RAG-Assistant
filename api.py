
"""MediFlow RAG API using hosted Gemini embeddings."""

import asyncio
import logging
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, Depends, Header
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from src.rag_pipeline import RAGPipeline

load_dotenv()

logger = logging.getLogger(__name__)

KB_DIR = Path(__file__).parent / "knowledge_base"

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 768
EMBEDDING_BATCH_SIZE = 16


class GeminiEmbedder:
    """Generate normalized embeddings through Google's hosted Gemini API."""

    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    def _embed(self, texts, task_type: str) -> np.ndarray:
        texts = list(texts)

        if not texts:
            return np.empty((0, EMBEDDING_DIMENSIONS), dtype="float32")

        all_vectors = []

        for start in range(0, len(texts), EMBEDDING_BATCH_SIZE):
            batch = texts[start:start + EMBEDDING_BATCH_SIZE]

            config = types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBEDDING_DIMENSIONS,
                title=(
                    "MediFlow project documentation"
                    if task_type == "RETRIEVAL_DOCUMENT"
                    else None
                ),
            )

            response = self.client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=batch,
                config=config,
            )

            if not response.embeddings:
                raise RuntimeError("Gemini returned no embeddings.")

            if len(response.embeddings) != len(batch):
                raise RuntimeError(
                    "Gemini returned an unexpected number of embeddings."
                )

            for embedding in response.embeddings:
                vector = np.asarray(embedding.values, dtype="float32")

                if vector.shape != (EMBEDDING_DIMENSIONS,):
                    raise RuntimeError(
                        f"Unexpected embedding dimension: {vector.shape}"
                    )

                all_vectors.append(vector)

        vectors = np.vstack(all_vectors)

        norms = np.linalg.norm(vectors, axis=1, keepdims=True)

        if np.any(norms == 0):
            raise RuntimeError("Gemini returned a zero-length embedding.")

        vectors = vectors / norms

        return np.ascontiguousarray(vectors, dtype="float32")

    def embed_documents(self, texts) -> np.ndarray:
        return self._embed(texts, "RETRIEVAL_DOCUMENT")

    def embed_query(self, texts) -> np.ndarray:
        return self._embed(texts, "RETRIEVAL_QUERY")


async def initialize_pipeline(app: FastAPI):
    """Build the RAG index without blocking FastAPI startup."""

    try:
        logger.info("Starting background RAG initialization...")

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured.")

        embedder = GeminiEmbedder(api_key)

        pipeline = RAGPipeline(
            KB_DIR,
            embedder=embedder,
        )

        logger.info("Generating knowledge-base embeddings...")

        await asyncio.to_thread(pipeline.build_index)

        app.state.pipeline = pipeline
        app.state.ready = True

        logger.info("RAG knowledge base initialized successfully.")

    except Exception:
        app.state.initialization_error = True
        logger.exception("RAG initialization failed.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pipeline = None
    app.state.ready = False
    app.state.initialization_error = False

    # Start indexing in the background instead of blocking server startup.
    initialization_task = asyncio.create_task(
        initialize_pipeline(app)
    )

    logger.info("FastAPI startup completed; RAG initialization is running.")

    yield

    if not initialization_task.done():
        initialization_task.cancel()


app = FastAPI(
    title="MediFlow RAG API",
    description="Documentation assistant API for MediFlow",
    version="1.2.0",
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


def get_ready_pipeline(request: Request):
    """Return the pipeline only after indexing has completed."""

    if request.app.state.initialization_error:
        raise HTTPException(
            status_code=503,
            detail="RAG initialization failed. Check service logs.",
        )

    if not request.app.state.ready:
        raise HTTPException(
            status_code=503,
            detail="RAG knowledge base is initializing. Try again shortly.",
        )

    return request.app.state.pipeline


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    history: list[dict[str, str]] = Field(
        default_factory=list,
        max_length=6,
    )


@app.get("/health")
def health(request: Request):
    if request.app.state.initialization_error:
        return {
            "status": "error",
            "service": "MediFlow RAG API",
            "ready": False,
        }

    return {
        "status": "ok" if request.app.state.ready else "initializing",
        "service": "MediFlow RAG API",
        "ready": request.app.state.ready,
    }


@app.get("/documents")
def documents(
    request: Request,
    _: None = Depends(verify_service_token),
):
    pipeline = get_ready_pipeline(request)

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

    pipeline = get_ready_pipeline(request)

    result = pipeline.answer(
        question=payload.question,
        history=payload.history,
        api_key=api_key,
    )

    return result
