"""
Multi-stage RAG manuscript generation pipeline using Google Gemini.

Stage A: Generate a structured IMRAD outline from selected paper abstracts.
Stage B: Draft sections in batches (to reduce API calls).
Stage C: Stitch sections together and build APA reference list.
"""
import os
import time
import asyncio
import google.generativeai as genai

MODEL = "gemini-2.0-flash-lite"

RAG_SYSTEM_INSTRUCTION = (
    "You are a rigorous, scholarly writing assistant. "
    "Your ONLY source of facts is the paper excerpts explicitly provided to you in each prompt. "
    "You MUST NOT use your internal training knowledge for any factual claims, statistics, or findings. "
    "Every factual statement you make must be supported by an in-text APA citation in the format: "
    "(FirstAuthorLastName et al., Year) or (AuthorLastName, Year) for single-author papers. "
    "If the provided context does not cover a point, acknowledge the gap rather than fabricating information."
)

MAX_RETRIES = 5
BASE_DELAY = 2.0  # seconds


def _configure():
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set.")
    genai.configure(api_key=api_key)


def _get_model() -> genai.GenerativeModel:
    _configure()
    return genai.GenerativeModel(
        model_name=MODEL,
        system_instruction=RAG_SYSTEM_INSTRUCTION,
    )


def _build_paper_context(papers: list[dict]) -> str:
    """Flatten all paper metadata + abstracts into a labelled context block."""
    parts = []
    for i, p in enumerate(papers, 1):
        authors = p.get("authors", [])
        author_str = "; ".join(authors[:3])
        if len(authors) > 3:
            author_str += " et al."
        year = p.get("year", "n.d.")
        title = p.get("title", "Untitled")
        abstract = p.get("abstract", "No abstract available.")
        parts.append(
            f"[Paper {i}]\n"
            f"Title: {title}\n"
            f"Authors: {author_str}\n"
            f"Year: {year}\n"
            f"Abstract: {abstract}"
        )
    return "\n\n---\n\n".join(parts)


def _build_apa_references(papers: list[dict]) -> list[str]:
    """Generate APA-formatted reference strings for each paper."""
    refs = []
    for p in papers:
        authors = p.get("authors", [])
        if not authors:
            authors = ["Unknown Author"]
        formatted_authors = []
        for a in authors[:6]:
            parts = a.strip().split()
            if len(parts) >= 2:
                last = parts[-1]
                initials = ". ".join(w[0].upper() for w in parts[:-1]) + "."
                formatted_authors.append(f"{last}, {initials}")
            else:
                formatted_authors.append(a)
        if len(p.get("authors", [])) > 6:
            formatted_authors.append("... et al.")

        author_str = ", ".join(formatted_authors[:-1])
        if len(formatted_authors) > 1:
            author_str += f", & {formatted_authors[-1]}"
        else:
            author_str = formatted_authors[0] if formatted_authors else "Unknown"

        year = p.get("year", "n.d.")
        title = p.get("title", "Untitled")
        doi = p.get("doi")
        pdf_url = p.get("pdf_url")
        source = f"https://doi.org/{doi}" if doi else (pdf_url or "")
        ref = f"{author_str} ({year}). {title}."
        if source:
            ref += f" {source}"
        refs.append(ref)
    return refs


async def _call_gemini(prompt: str) -> str:
    """Call Gemini with retry + exponential backoff for rate limits."""
    model = _get_model()

    for attempt in range(MAX_RETRIES):
        try:
            def _sync_call():
                response = model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.3,
                        max_output_tokens=8192,
                    ),
                )
                return response.text

            result = await asyncio.to_thread(_sync_call)
            return result

        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "Resource exhausted" in error_str:
                delay = BASE_DELAY * (2 ** attempt)
                print(f"[Gemini] Rate limited (attempt {attempt + 1}/{MAX_RETRIES}), retrying in {delay}s...")
                await asyncio.sleep(delay)
            else:
                raise

    raise Exception("Gemini API rate limit exceeded after all retries. Please wait a minute and try again.")


async def generate_manuscript(topic: str, papers: list[dict]) -> dict:
    """
    Full multi-stage RAG pipeline:
      A) Generate IMRAD outline
      B) Draft all sections in 2 batched calls (to minimize rate limiting)
      C) Stitch + build reference list
    Returns: { "manuscript": str, "references": list[str] }
    """
    context = _build_paper_context(papers)

    # ── Stage A: Outline ──────────────────────────────────────────────────────
    outline_prompt = f"""
You are drafting a scholarly manuscript on the following research topic:
"{topic}"

Below are the research papers you MUST use as your ONLY source of information:
{context}

Generate a detailed IMRAD manuscript outline with the following sections:
1. Abstract
2. Introduction
3. Literature Review / Theoretical Background
4. Methodology / Research Approach
5. Results & Findings
6. Discussion
7. Conclusion

For each section, list 3-5 key bullet points that MUST be covered, drawing only from the provided papers.
Output the outline in a clean, numbered format.
""".strip()

    outline = await _call_gemini(outline_prompt)

    # ── Stage B: Draft all sections in 2 batched calls ────────────────────────
    # Batch 1: Abstract + Introduction + Literature Review + Methodology
    batch1_prompt = f"""
You are writing a scholarly manuscript on: "{topic}"

PAPER CONTEXT (your ONLY factual source):
{context}

OUTLINE (for structural reference):
{outline}

Write the following sections of the manuscript, clearly separated with markdown ## headers.
For EACH section, write at least 3 substantial paragraphs (except Abstract which should be 200-300 words).
Include in-text APA citations after every factual claim: (AuthorLastName et al., Year).
Use ONLY facts from the provided papers. Write in formal academic English.

## Abstract
Write a comprehensive abstract summarising the research problem, methods, key findings, and implications.

## Introduction
Establish the research problem, explain its importance, and provide background context.

## Literature Review
Synthesise findings across the provided papers, identify themes, agreements, and gaps.

## Methodology
Describe the research approaches, methods, and designs used in the provided papers.
""".strip()

    batch1_text = await _call_gemini(batch1_prompt)

    # Batch 2: Results + Discussion + Conclusion
    batch2_prompt = f"""
You are writing a scholarly manuscript on: "{topic}"

PAPER CONTEXT (your ONLY factual source):
{context}

OUTLINE (for structural reference):
{outline}

Write the following sections of the manuscript, clearly separated with markdown ## headers.
For EACH section, write at least 3 substantial paragraphs.
Include in-text APA citations after every factual claim: (AuthorLastName et al., Year).
Use ONLY facts from the provided papers. Write in formal academic English.

## Results & Findings
Present the key findings from the provided papers with supporting evidence and citations.

## Discussion
Interpret the findings, compare across papers, address limitations, and discuss broader implications.

## Conclusion
Summarise key insights, state contributions to the field, and suggest directions for future research.
""".strip()

    batch2_text = await _call_gemini(batch2_prompt)

    # ── Stage C: Stitch + References ─────────────────────────────────────────
    references = _build_apa_references(papers)
    ref_block = "\n".join(f"{i+1}. {r}" for i, r in enumerate(references))

    full_manuscript = (
        f"# Manuscript: {topic}\n\n"
        f"{batch1_text}\n\n"
        f"---\n\n"
        f"{batch2_text}\n\n"
        f"---\n\n"
        f"## References\n\n{ref_block}"
    )

    return {
        "manuscript": full_manuscript,
        "references": references,
    }
