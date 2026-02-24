"""
POST /api/search
Fetches papers from Semantic Scholar and ranks them by semantic similarity
to the user's research query using Google text-embedding-004.
"""
from fastapi import APIRouter, HTTPException
from models import SearchRequest, SearchResponse, Paper
from services.scholar import fetch_papers
from services.ranker import rank_papers

router = APIRouter()


@router.post("/search", response_model=SearchResponse)
async def search_papers(request: SearchRequest):
    try:
        raw_papers = await fetch_papers(request.query, request.limit)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Semantic Scholar API error: {str(e)}")

    if not raw_papers:
        return SearchResponse(papers=[], total=0)

    try:
        ranked = await rank_papers(request.query, raw_papers)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ranking error: {str(e)}")

    papers = [Paper(**p) for p in ranked]
    return SearchResponse(papers=papers, total=len(papers))
