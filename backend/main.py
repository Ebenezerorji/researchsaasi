"""
FastAPI application entry point.
Run with: uvicorn main:app --reload --port 8000
"""
import sys
import os

# Ensure the backend directory is on the path so imports resolve correctly
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.search import router as search_router
from routers.draft import router as draft_router

app = FastAPI(
    title="AI Research Assistant API",
    description=(
        "RAG-based research assistant: fetch academic papers from Semantic Scholar, "
        "rank them by semantic relevance, and generate a fully-cited IMRAD manuscript "
        "using Google Gemini — strictly grounded on the selected papers."
    ),
    version="1.0.0",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
# Allow the Next.js dev server and any deployed frontend origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(search_router, prefix="/api", tags=["Search"])
app.include_router(draft_router, prefix="/api", tags=["Manuscript"])


@app.get("/", tags=["Health"])
async def root():
    return {
        "status": "ok",
        "message": "AI Research Assistant API is running.",
        "docs": "/docs",
    }
