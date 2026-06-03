# AI Resume Matcher — Project Guide

## Project Overview

AI Resume Matcher is a production-ready Streamlit application that semantically matches a folder
of resumes (PDF, DOCX, TXT) against a job description using `sentence-transformers`.
It ranks candidates by match percentage, highlights keyword overlaps, estimates experience,
and exports results to Excel or PDF.

---

## Repository Structure

```
ResumeFilter/
├── app.py              # Streamlit front-end — all UI, tabs, export buttons
├── matcher.py          # Semantic scoring engine (sentence-transformers)
├── resume_parser.py    # PDF / DOCX / TXT text extraction
├── utils.py            # Text helpers, keyword extraction, export utilities
├── requirements.txt    # Python dependencies
├── CLAUDE.md           # This file — project context for Claude Code
└── skills.md           # Feature catalogue and extension guide
```

---

## Tech Stack

| Layer         | Library                                     |
|---------------|---------------------------------------------|
| UI            | Streamlit ≥ 1.32                            |
| AI / Embeddings | sentence-transformers `all-MiniLM-L6-v2`  |
| PDF parsing   | pdfplumber                                  |
| DOCX parsing  | python-docx                                 |
| Data / Export | pandas, openpyxl, reportlab                 |
| ML backend    | PyTorch, scikit-learn, numpy                |

---

## Running the App

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch
streamlit run app.py
```

The app opens at `http://localhost:8501` by default.

---

## Development Conventions

- **No comments** unless the WHY is non-obvious (hidden constraint, workaround, subtle invariant).
- **No docstrings** beyond a single-line module description at the top of each file.
- **No backward-compat shims** — change the code directly.
- **Error handling** only at system boundaries (file I/O, model loading, user uploads).
- Keep each module focused on its single responsibility — do not mix UI code into `matcher.py`
  or `utils.py`.

---

## Key Design Decisions

### Chunked cosine similarity (`matcher.py`)
Long resumes are split into overlapping 512-word windows; the max per-chunk cosine score
is used. This prevents the embedding of an 8-page resume from averaging away the most
relevant section.

### Score calibration
Raw cosine similarity is multiplied by 118 and clamped to [0, 100]. Empirically, strong
matches sit in the 0.55–0.85 cosine range; ×118 maps these to the 65–100% display range
that users expect.

### Single model load (`lru_cache`)
`get_model()` in `matcher.py` is decorated with `@functools.lru_cache(maxsize=1)` so the
300 MB model is loaded exactly once per Streamlit session, not once per analysis run.

### JD upload via temp file (`resume_parser.py`)
Streamlit `UploadedFile` objects cannot be passed directly to `pdfplumber` or `python-docx`.
`extract_jd_text()` writes the upload to a `tempfile`, parses it, then deletes it.

---

## Module Responsibilities

### `app.py`
- Page config, global CSS injection
- Session state initialisation
- Sidebar inputs (folder path, top-N, min-score, how-to)
- JD input tabs (paste / upload)
- Run Analysis button + validation + progress callback wiring
- Results display: metric cards, filters, table view, detail view, candidate cards
- Export buttons (Excel, PDF)

### `matcher.py`
- `get_model()` — cached model loader
- `_embed(texts)` — thin wrapper around `SentenceTransformer.encode`
- `_best_chunk_score(jd_emb, resume_text)` — chunked similarity
- `score_resume(jd_text, resume_text, jd_embedding)` — single-resume scoring dict
- `batch_score(jd_text, folder, progress_callback, top_n)` — folder-level scoring

### `resume_parser.py`
- `parse_pdf(path)` — pdfplumber, returns `(text, error)`
- `parse_docx(path)` — python-docx paragraphs + tables, returns `(text, error)`
- `parse_txt(path)` — multi-encoding fallback, returns `(text, error)`
- `extract_text(path)` — dispatcher by extension
- `extract_jd_text(uploaded_file)` — Streamlit upload → temp file → `extract_text`

### `utils.py`
- `clean_text(text)` — strip non-printable chars, normalise whitespace
- `extract_keywords(text, top_n)` — frequency-ranked, stop-word filtered
- `find_matching_keywords(jd_text, resume_text, top_n)` — JD ∩ resume keyword intersection
- `estimate_experience(text)` — regex + date-range heuristic → human label
- `match_strength(score)` — 0-100 → Excellent / Good / Moderate / Low
- `strength_color(strength)` — strength → hex colour for UI
- `export_excel(df)` — pandas → openpyxl workbook bytes
- `export_pdf(df)` — ReportLab table report bytes
- `format_elapsed(seconds)` — human duration string
- `is_resume_file(path)` — extension whitelist check
- `safe_truncate(text, max_chars)` — word-boundary truncation

---

## Extending the App

### Add a new file format
1. Add a `parse_<ext>(path)` function in `resume_parser.py`.
2. Add the extension to `extract_text()` dispatcher.
3. Add the extension to `is_resume_file()` in `utils.py`.

### Swap the embedding model
Change `MODEL_NAME` in `matcher.py`. The rest of the pipeline is model-agnostic.

### Add a new export format
Add an `export_<fmt>(df) -> bytes` function in `utils.py`, then wire a
`st.download_button` in `app.py`'s export column block.

### Adjust score calibration
Edit the `raw * 118.0` multiplier in `score_resume()` inside `matcher.py`.
