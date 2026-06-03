"""
matcher.py — Semantic resume ↔ JD matching using sentence-transformers.

The module exposes:
  - get_model()           — cached model loader
  - score_resume()        — score a single resume against a JD
  - batch_score()         — score a folder of resumes with progress reporting
"""

import time
import functools
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np

from resume_parser import extract_text
from utils import (
    clean_text,
    find_matching_keywords,
    estimate_experience,
    match_strength,
    is_resume_file,
)


MODEL_NAME = "all-MiniLM-L6-v2"

# ---------------------------------------------------------------------------
# Model (cached at module level so it is only loaded once per session)
# ---------------------------------------------------------------------------

@functools.lru_cache(maxsize=1)
def get_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


def _embed(texts: List[str]):
    model = get_model()
    return model.encode(texts, convert_to_numpy=True, show_progress_bar=False)


# ---------------------------------------------------------------------------
# Cosine similarity helper
# ---------------------------------------------------------------------------

def _cosine(a: np.ndarray, b: np.ndarray) -> float:
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


# ---------------------------------------------------------------------------
# Chunked similarity (handles long documents better than single embedding)
# ---------------------------------------------------------------------------

def _chunk_text(text: str, chunk_size: int = 512, overlap: int = 64) -> List[str]:
    """Split *text* into overlapping word chunks."""
    words = text.split()
    if len(words) <= chunk_size:
        return [text]
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start += chunk_size - overlap
    return chunks


def _best_chunk_score(jd_emb: np.ndarray, resume_text: str) -> float:
    """Return the max cosine similarity across all resume chunks vs the JD embedding."""
    chunks = _chunk_text(resume_text)
    if not chunks:
        return 0.0
    chunk_embs = _embed(chunks)
    scores = [_cosine(jd_emb, ce) for ce in chunk_embs]
    return max(scores)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def score_resume(
    jd_text: str,
    resume_text: str,
    jd_embedding: Optional[np.ndarray] = None,
) -> Dict:
    """
    Return a dict with:
      score         — 0-100 float
      strength      — 'Excellent' / 'Good' / 'Moderate' / 'Low'
      key_matches   — list of matching keyword strings
      experience    — estimated experience string
    """
    if not resume_text.strip():
        return {
            "score": 0.0,
            "strength": "Low",
            "key_matches": [],
            "experience": "Unknown",
            "error": "No text extracted from resume.",
        }

    if jd_embedding is None:
        jd_embedding = _embed([jd_text])[0]

    raw = _best_chunk_score(jd_embedding, resume_text)
    # Map cosine similarity [-1, 1] → [0, 100] with empirical calibration.
    # Practical resumes typically score 0.3-0.8; we scale so ~0.85 → 100.
    score = min(100.0, max(0.0, raw * 118.0))

    return {
        "score": round(score, 1),
        "strength": match_strength(score),
        "key_matches": find_matching_keywords(jd_text, resume_text),
        "experience": estimate_experience(resume_text),
        "error": None,
    }


def batch_score(
    jd_text: str,
    folder: Path,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
    top_n: Optional[int] = None,
) -> List[Dict]:
    """
    Score every resume in *folder* against *jd_text*.

    *progress_callback(current, total, filename)* is called for each file
    so the caller can update a UI progress bar.

    Returns a list of result dicts sorted by score descending, optionally
    trimmed to *top_n*.  Each dict contains:
      file_name, file_path, score, strength, key_matches, experience,
      parse_error, elapsed_ms
    """
    resume_files = sorted(
        [p for p in folder.iterdir() if p.is_file() and is_resume_file(p)],
        key=lambda p: p.name.lower(),
    )

    if not resume_files:
        return []

    # Pre-compute the JD embedding once
    jd_emb = _embed([jd_text])[0]

    results: List[Dict] = []
    total = len(resume_files)

    for idx, rpath in enumerate(resume_files):
        if progress_callback:
            progress_callback(idx, total, rpath.name)

        t0 = time.time()
        resume_text, parse_err = extract_text(rpath)
        result = score_resume(jd_text, resume_text, jd_embedding=jd_emb)
        elapsed_ms = round((time.time() - t0) * 1000, 1)

        results.append(
            {
                "file_name": rpath.name,
                "file_path": str(rpath),
                "score": result["score"],
                "strength": result["strength"],
                "key_matches": result["key_matches"],
                "experience": result["experience"],
                "parse_error": parse_err or result.get("error"),
                "elapsed_ms": elapsed_ms,
            }
        )

    if progress_callback:
        progress_callback(total, total, "Done")

    results.sort(key=lambda r: r["score"], reverse=True)

    if top_n is not None:
        results = results[:top_n]

    # Add rank
    for rank, res in enumerate(results, start=1):
        res["rank"] = rank

    return results
