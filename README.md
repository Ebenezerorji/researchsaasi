# ResearchSaaS — AI-Powered Manuscript Generator

A full-stack RAG-based research assistant that searches academic papers, ranks them by semantic relevance, and generates a fully-cited IMRAD manuscript using Google Gemini.

## Features

- **Academic Paper Search** — Fetches papers from Google Scholar via the Scholar API Provider
- **Semantic Ranking** — TF-IDF + cosine similarity ranks papers by relevance to your research topic
- **Human-in-the-Loop** — Select which papers to include in your manuscript
- **Multi-Stage RAG Pipeline** — Generates an IMRAD manuscript (Abstract, Introduction, Literature Review, Methodology, Results, Discussion, Conclusion) with APA in-text citations
- **Strict Grounding** — LLM is explicitly instructed to use ONLY the provided papers, never its training data

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI (Python) |
| Frontend | Next.js 14 (TypeScript) |
| LLM | Google Gemini 2.0 Flash Lite |
| Academic API | Scholar API Provider (Google Scholar) |
| Ranking | TF-IDF + Cosine Similarity |

## Quick Start

### 1. Backend

```bash
cd backend
cp .env.example .env
# Edit .env with your API keys

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

### 3. Open http://localhost:3000

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | Yes | Google AI Studio API key |
| `SCHOLAR_API_KEY` | Yes | Scholar API Provider key |

## Architecture

```
User Query → Scholar API → TF-IDF Ranking → Paper Selection →
  Gemini (Outline) → Gemini (Sections Batch 1) → Gemini (Sections Batch 2) →
  Stitched IMRAD Manuscript with APA Citations
```

## License

MIT
