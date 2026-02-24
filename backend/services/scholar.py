"""
Scholar API Provider client (Google Scholar scraper).
Endpoint: GET https://scholar-api-provider.vercel.app/api/v1/scholar
Params: q (query), limit (max results)
Auth: x-api-key header
"""
import os
import httpx
from typing import Optional

SCHOLAR_BASE = "https://scholar-api-provider.vercel.app/api/v1/scholar"


def _get_api_key() -> str:
    api_key = os.getenv("SCHOLAR_API_KEY", "").strip()
    if not api_key:
        raise ValueError("SCHOLAR_API_KEY environment variable is not set.")
    return api_key


async def fetch_papers(query: str, limit: int = 50) -> list[dict]:
    """
    Search for papers using the Scholar API Provider.
    GET /api/v1/scholar?q={query}&limit={limit}
    """
    headers = {
        "x-api-key": _get_api_key(),
        "Accept": "application/json",
    }
    params = {
        "q": query,
        "limit": limit,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.get(
            SCHOLAR_BASE,
            params=params,
            headers=headers,
        )
        response.raise_for_status()
        data = response.json()

    raw_papers = data.get("papers", data.get("results", data.get("data", [])))
    if isinstance(data, list):
        raw_papers = data

    papers = []
    for item in raw_papers:
        # Extract abstract/summary/snippet
        abstract = (
            item.get("abstract")
            or item.get("summary")
            or item.get("snippet")
            or ""
        ).strip()

        if not abstract:
            continue  # Can't rank without text

        # Parse authors — could be string or list
        authors_raw = item.get("authors", "")
        if isinstance(authors_raw, list):
            authors = authors_raw
        elif isinstance(authors_raw, str) and authors_raw:
            authors = [a.strip() for a in authors_raw.split(",")]
        else:
            authors = []

        # Parse year
        year_raw = item.get("year")
        year: Optional[int] = None
        if year_raw:
            try:
                year = int(str(year_raw).strip())
            except ValueError:
                pass

        # Build paper dict
        paper_id = (
            item.get("id")
            or item.get("paperId")
            or str(hash(item.get("title", "")))
        )

        papers.append({
            "id": str(paper_id),
            "title": item.get("title", "Untitled"),
            "abstract": abstract,
            "authors": authors,
            "year": year,
            "doi": item.get("doi"),
            "pdf_url": item.get("pdf_url") or item.get("link"),
        })

    return papers
