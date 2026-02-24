"""
POST /api/draft
Takes a topic and user-selected papers, runs the multi-stage RAG
manuscript generation pipeline, and returns the full manuscript + references.
"""
from fastapi import APIRouter, HTTPException
from models import DraftRequest, ManuscriptResponse
from services.manuscript import generate_manuscript

router = APIRouter()


@router.post("/draft", response_model=ManuscriptResponse)
async def draft_manuscript(request: DraftRequest):
    papers_as_dicts = [p.model_dump() for p in request.selected_papers]
    try:
        result = await generate_manuscript(request.topic, papers_as_dicts)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Manuscript generation error: {str(e)}")

    return ManuscriptResponse(
        manuscript=result["manuscript"],
        references=result["references"],
    )
