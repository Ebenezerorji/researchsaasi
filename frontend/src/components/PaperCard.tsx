"use client";

import { useState } from "react";
import type { Paper } from "@/lib/api";

interface PaperCardProps {
    paper: Paper;
    isSelected: boolean;
    onToggle: (id: string) => void;
}

function getScoreColor(score: number): string {
    if (score >= 0.8) return "var(--score-high)";
    if (score >= 0.6) return "var(--score-mid)";
    return "var(--score-low)";
}

function getScoreLabel(score: number): string {
    if (score >= 0.8) return "Excellent";
    if (score >= 0.6) return "Good";
    if (score >= 0.4) return "Fair";
    return "Low";
}

export default function PaperCard({
    paper,
    isSelected,
    onToggle,
}: PaperCardProps) {
    const [expanded, setExpanded] = useState(false);

    const percent = Math.round(paper.score * 100);
    const authorStr =
        paper.authors.length > 3
            ? `${paper.authors.slice(0, 3).join(", ")} et al.`
            : paper.authors.join(", ");

    return (
        <div
            className={`paper-card ${isSelected ? "selected" : ""}`}
            onClick={() => onToggle(paper.id)}
        >
            {/* Checkbox */}
            <div className="paper-checkbox">
                <input
                    type="checkbox"
                    checked={isSelected}
                    onChange={() => onToggle(paper.id)}
                    onClick={(e) => e.stopPropagation()}
                    id={`paper-${paper.id}`}
                />
                <label
                    htmlFor={`paper-${paper.id}`}
                    className="checkbox-custom"
                    onClick={(e) => e.stopPropagation()}
                />
            </div>

            {/* Content */}
            <div className="paper-content">
                <div className="paper-header">
                    <h3 className="paper-title">{paper.title}</h3>
                    <div
                        className="score-badge"
                        style={
                            {
                                "--score-color": getScoreColor(paper.score),
                            } as React.CSSProperties
                        }
                    >
                        <span className="score-percent">{percent}%</span>
                        <span className="score-label">{getScoreLabel(paper.score)}</span>
                    </div>
                </div>

                <div className="paper-meta">
                    {authorStr && <span className="meta-authors">{authorStr}</span>}
                    {paper.year && <span className="meta-year">{paper.year}</span>}
                    {paper.doi && (
                        <a
                            href={`https://doi.org/${paper.doi}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="meta-doi"
                            onClick={(e) => e.stopPropagation()}
                        >
                            DOI ↗
                        </a>
                    )}
                    {paper.pdf_url && (
                        <a
                            href={paper.pdf_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="meta-pdf"
                            onClick={(e) => e.stopPropagation()}
                        >
                            PDF ↗
                        </a>
                    )}
                </div>

                {paper.abstract && (
                    <div className={`paper-abstract ${expanded ? "expanded" : ""}`}>
                        <p>{paper.abstract}</p>
                        {paper.abstract.length > 250 && (
                            <button
                                className="btn-expand"
                                onClick={(e) => {
                                    e.stopPropagation();
                                    setExpanded(!expanded);
                                }}
                            >
                                {expanded ? "Show less" : "Show more"}
                            </button>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
}
