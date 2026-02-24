"""
Semantic relevance ranker using TF-IDF + Cosine Similarity.
Pure Python/NumPy implementation — no external embedding API required.
"""
import re
import math
import numpy as np
from collections import Counter


# Common English stop words to exclude from TF-IDF
_STOP_WORDS = frozenset({
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "need", "dare",
    "this", "that", "these", "those", "it", "its", "not", "no", "nor",
    "as", "if", "than", "too", "very", "just", "about", "above", "after",
    "again", "all", "also", "am", "any", "because", "before", "between",
    "both", "each", "few", "further", "here", "how", "into", "more",
    "most", "other", "our", "out", "over", "own", "same", "so", "some",
    "such", "then", "there", "through", "under", "until", "up", "we",
    "what", "when", "where", "which", "while", "who", "whom", "why",
    "you", "your", "he", "she", "they", "me", "him", "her", "us", "them",
    "my", "his", "their", "i",
})


def _tokenize(text: str) -> list[str]:
    """Lowercase, strip non-alpha, remove stop words."""
    words = re.findall(r"[a-z]+", text.lower())
    return [w for w in words if w not in _STOP_WORDS and len(w) > 1]


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def _build_tfidf_vectors(documents: list[str]) -> list[np.ndarray]:
    """
    Build TF-IDF vectors for a list of documents.
    Returns one vector per document, all sharing the same vocabulary index.
    """
    # Tokenize all documents
    tokenized = [_tokenize(doc) for doc in documents]

    # Build vocabulary from all documents
    vocab: dict[str, int] = {}
    for tokens in tokenized:
        for token in set(tokens):  # unique per doc for DF
            if token not in vocab:
                vocab[token] = len(vocab)

    n_docs = len(documents)
    n_terms = len(vocab)

    if n_terms == 0:
        return [np.zeros(1) for _ in documents]

    # Compute document frequency (DF) for each term
    df = np.zeros(n_terms)
    for tokens in tokenized:
        seen = set(tokens)
        for token in seen:
            if token in vocab:
                df[vocab[token]] += 1

    # IDF: log(N / df) + 1 (smoothed)
    idf = np.log((n_docs + 1) / (df + 1)) + 1.0

    # Build TF-IDF vector for each document
    vectors = []
    for tokens in tokenized:
        tf_counts = Counter(tokens)
        vec = np.zeros(n_terms)
        for token, count in tf_counts.items():
            if token in vocab:
                idx = vocab[token]
                # Sublinear TF: 1 + log(tf)
                tf = 1 + math.log(count) if count > 0 else 0
                vec[idx] = tf * idf[idx]
        # L2 normalize
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        vectors.append(vec)

    return vectors


async def rank_papers(query: str, papers: list[dict]) -> list[dict]:
    """
    Rank papers by TF-IDF cosine similarity between the query
    and each paper's abstract.
    Returns papers sorted descending by `score` field (0.0 – 1.0).
    """
    if not papers:
        return []

    # Build document list: query + all abstracts
    abstracts = [p["abstract"] for p in papers]
    all_docs = [query] + abstracts

    # Compute TF-IDF vectors
    vectors = _build_tfidf_vectors(all_docs)

    query_vec = vectors[0]
    abstract_vecs = vectors[1:]

    ranked = []
    for paper, vec in zip(papers, abstract_vecs):
        score = _cosine_similarity(query_vec, vec)
        ranked.append({**paper, "score": round(score, 4)})

    ranked.sort(key=lambda p: p["score"], reverse=True)
    return ranked
