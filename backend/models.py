from pydantic import BaseModel, Field
from typing import Optional


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=3, description="The research topic or question to search for")
    limit: int = Field(default=50, ge=5, le=100, description="Max papers to retrieve")


class Paper(BaseModel):
    id: str
    title: str
    abstract: Optional[str] = None
    authors: list[str] = []
    year: Optional[int] = None
    doi: Optional[str] = None
    pdf_url: Optional[str] = None
    score: float = Field(default=0.0, description="Relevance score [0.0–1.0]")


class SearchResponse(BaseModel):
    papers: list[Paper]
    total: int


class DraftRequest(BaseModel):
    topic: str = Field(..., min_length=3)
    selected_papers: list[Paper] = Field(..., min_length=1)


class ManuscriptResponse(BaseModel):
    manuscript: str
    references: list[str]
