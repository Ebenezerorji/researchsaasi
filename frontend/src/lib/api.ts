const API_BASE = "/api";

export interface Paper {
    id: string;
    title: string;
    abstract: string | null;
    authors: string[];
    year: number | null;
    doi: string | null;
    pdf_url: string | null;
    score: number;
}

export interface SearchResponse {
    papers: Paper[];
    total: number;
}

export interface ManuscriptResponse {
    manuscript: string;
    references: string[];
}

export async function searchPapers(
    query: string,
    limit: number = 50
): Promise<SearchResponse> {
    const res = await fetch(`${API_BASE}/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, limit }),
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail || "Search request failed");
    }
    return res.json();
}

export async function generateManuscript(
    topic: string,
    selectedPapers: Paper[]
): Promise<ManuscriptResponse> {
    const res = await fetch(`${API_BASE}/draft`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic, selected_papers: selectedPapers }),
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail || "Manuscript generation failed");
    }
    return res.json();
}
