"use client";

import { useState, type FormEvent } from "react";

interface SearchBarProps {
    onSearch: (query: string) => void;
    isLoading: boolean;
    currentStep: number;
}

export default function SearchBar({
    onSearch,
    isLoading,
    currentStep,
}: SearchBarProps) {
    const [query, setQuery] = useState("");

    const handleSubmit = (e: FormEvent) => {
        e.preventDefault();
        if (query.trim().length >= 3) {
            onSearch(query.trim());
        }
    };

    const steps = [
        { num: 1, label: "Search" },
        { num: 2, label: "Select" },
        { num: 3, label: "Generate" },
    ];

    return (
        <div className="search-section">
            {/* Step indicator */}
            <div className="step-indicator">
                {steps.map((step, i) => (
                    <div key={step.num} className="step-item-wrapper">
                        <div
                            className={`step-item ${currentStep === step.num
                                    ? "active"
                                    : currentStep > step.num
                                        ? "completed"
                                        : ""
                                }`}
                        >
                            <div className="step-number">
                                {currentStep > step.num ? (
                                    <svg
                                        width="16"
                                        height="16"
                                        viewBox="0 0 24 24"
                                        fill="none"
                                        stroke="currentColor"
                                        strokeWidth="3"
                                        strokeLinecap="round"
                                        strokeLinejoin="round"
                                    >
                                        <polyline points="20 6 9 17 4 12" />
                                    </svg>
                                ) : (
                                    step.num
                                )}
                            </div>
                            <span className="step-label">{step.label}</span>
                        </div>
                        {i < steps.length - 1 && <div className="step-connector" />}
                    </div>
                ))}
            </div>

            {/* Search form */}
            <form onSubmit={handleSubmit} className="search-form">
                <div className="search-input-wrapper">
                    <svg
                        className="search-icon"
                        width="22"
                        height="22"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    >
                        <circle cx="11" cy="11" r="8" />
                        <path d="m21 21-4.3-4.3" />
                    </svg>
                    <input
                        type="text"
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        placeholder="Enter your research topic, e.g. &quot;Impact of AI on healthcare diagnostics&quot;"
                        className="search-input"
                        disabled={isLoading}
                    />
                </div>
                <button
                    type="submit"
                    className="btn btn-primary search-btn"
                    disabled={isLoading || query.trim().length < 3}
                >
                    {isLoading ? (
                        <>
                            <span className="spinner" />
                            Searching…
                        </>
                    ) : (
                        <>
                            <svg
                                width="18"
                                height="18"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="2"
                                strokeLinecap="round"
                                strokeLinejoin="round"
                            >
                                <polyline points="13 17 18 12 13 7" />
                                <polyline points="6 17 11 12 6 7" />
                            </svg>
                            Search Papers
                        </>
                    )}
                </button>
            </form>
        </div>
    );
}
