"use client";

import { useState, useCallback } from "react";
import SearchBar from "@/components/SearchBar";
import PaperCard from "@/components/PaperCard";
import ManuscriptViewer from "@/components/ManuscriptViewer";
import { searchPapers, generateManuscript, type Paper } from "@/lib/api";

type Step = 1 | 2 | 3;

export default function Home() {
  const [step, setStep] = useState<Step>(1);
  const [query, setQuery] = useState("");
  const [papers, setPapers] = useState<Paper[]>([]);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [manuscript, setManuscript] = useState("");
  const [references, setReferences] = useState<string[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // ── Step 1: Search ──────────────────────────────────────────────────
  const handleSearch = useCallback(async (q: string) => {
    setQuery(q);
    setIsSearching(true);
    setError(null);
    setPapers([]);
    setSelectedIds(new Set());
    setManuscript("");
    setReferences([]);

    try {
      const res = await searchPapers(q, 50);
      setPapers(res.papers);
      setStep(2);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Search failed");
    } finally {
      setIsSearching(false);
    }
  }, []);

  // ── Step 2: Select ──────────────────────────────────────────────────
  const togglePaper = useCallback((id: string) => {
    setSelectedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }, []);

  const selectAll = useCallback(() => {
    if (selectedIds.size === papers.length) {
      setSelectedIds(new Set());
    } else {
      setSelectedIds(new Set(papers.map((p) => p.id)));
    }
  }, [papers, selectedIds.size]);

  // ── Step 3: Generate ───────────────────────────────────────────────
  const handleGenerate = useCallback(async () => {
    const selected = papers.filter((p) => selectedIds.has(p.id));
    if (selected.length === 0) return;

    setIsGenerating(true);
    setError(null);
    setStep(3);

    try {
      const res = await generateManuscript(query, selected);
      setManuscript(res.manuscript);
      setReferences(res.references);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Generation failed");
      setStep(2);
    } finally {
      setIsGenerating(false);
    }
  }, [papers, selectedIds, query]);

  const handleReset = () => {
    setStep(1);
    setQuery("");
    setPapers([]);
    setSelectedIds(new Set());
    setManuscript("");
    setReferences([]);
    setError(null);
  };

  return (
    <main className="app-container">
      {/* Header */}
      <header className="app-header">
        <div className="header-content">
          <div className="logo">
            <div className="logo-icon">
              <svg
                width="28"
                height="28"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z" />
                <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z" />
              </svg>
            </div>
            <div>
              <h1 className="logo-title">ResearchSaaS</h1>
              <p className="logo-subtitle">AI-Powered Manuscript Generator</p>
            </div>
          </div>
          {step > 1 && (
            <button className="btn btn-ghost" onClick={handleReset}>
              ← New Search
            </button>
          )}
        </div>
      </header>

      <div className="main-content">
        {/* Search bar - always visible */}
        <SearchBar
          onSearch={handleSearch}
          isLoading={isSearching}
          currentStep={step}
        />

        {/* Error display */}
        {error && (
          <div className="error-banner">
            <svg
              width="20"
              height="20"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
            >
              <circle cx="12" cy="12" r="10" />
              <line x1="15" y1="9" x2="9" y2="15" />
              <line x1="9" y1="9" x2="15" y2="15" />
            </svg>
            <span>{error}</span>
          </div>
        )}

        {/* Step 2: Paper selection */}
        {step === 2 && papers.length > 0 && (
          <div className="papers-section">
            <div className="papers-header">
              <div>
                <h2 className="section-title">
                  Search Results
                  <span className="badge">{papers.length} papers</span>
                </h2>
                <p className="section-subtitle">
                  Ranked by semantic relevance to &quot;{query}&quot;
                </p>
              </div>
              <div className="papers-actions">
                <button className="btn btn-ghost" onClick={selectAll}>
                  {selectedIds.size === papers.length
                    ? "Deselect All"
                    : "Select All"}
                </button>
                <button
                  className="btn btn-primary generate-btn"
                  disabled={selectedIds.size === 0}
                  onClick={handleGenerate}
                >
                  <svg
                    width="18"
                    height="18"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                  >
                    <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
                  </svg>
                  Generate Manuscript ({selectedIds.size} selected)
                </button>
              </div>
            </div>

            <div className="papers-list">
              {papers.map((paper) => (
                <PaperCard
                  key={paper.id}
                  paper={paper}
                  isSelected={selectedIds.has(paper.id)}
                  onToggle={togglePaper}
                />
              ))}
            </div>
          </div>
        )}

        {step === 2 && papers.length === 0 && !isSearching && !error && (
          <div className="empty-state">
            <svg
              width="48"
              height="48"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.5"
            >
              <circle cx="11" cy="11" r="8" />
              <path d="m21 21-4.3-4.3" />
            </svg>
            <h3>No results found</h3>
            <p>Try adjusting your search query for better results.</p>
          </div>
        )}

        {/* Step 3: Generating / Manuscript */}
        {step === 3 && isGenerating && (
          <div className="generating-state">
            <div className="generating-animation">
              <div className="pulse-ring" />
              <div className="pulse-ring delay-1" />
              <div className="pulse-ring delay-2" />
              <svg
                width="32"
                height="32"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                className="generating-icon"
              >
                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
              </svg>
            </div>
            <h3>Generating Your Manuscript</h3>
            <p>
              This takes 30–90 seconds. The AI is analyzing {selectedIds.size}{" "}
              papers, creating an outline, and drafting each section with
              citations…
            </p>
            <div className="progress-steps">
              <div className="progress-step active">
                <span className="spinner small" />
                Generating IMRAD outline…
              </div>
              <div className="progress-step">Drafting sections…</div>
              <div className="progress-step">Building references…</div>
            </div>
          </div>
        )}

        {step === 3 && !isGenerating && manuscript && (
          <ManuscriptViewer
            manuscript={manuscript}
            references={references}
            topic={query}
          />
        )}
      </div>

      {/* Footer */}
      <footer className="app-footer">
        <p>
          Powered by Semantic Scholar API & Google Gemini · RAG-based pipeline ·
          All citations from selected papers only
        </p>
      </footer>
    </main>
  );
}
