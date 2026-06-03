# AI Resume Matcher — Skills & Feature Catalogue

## Core Skills

### 1. Semantic Resume Matching
**What it does:** Converts both the job description and each resume into dense vector embeddings
using `sentence-transformers/all-MiniLM-L6-v2`, then computes cosine similarity to produce a
0–100% match score.

**How it works:**
- The JD is embedded once before the loop (efficiency).
- Each resume is split into overlapping 512-word chunks; the highest per-chunk score is used
  so that the most relevant section of a long resume always surfaces.
- Raw cosine similarity is calibrated (×118, clamped to 100) to produce a percentage
  that aligns with recruiter intuition.

**Inputs:** Job description text, resume file (PDF / DOCX / TXT)
**Output:** `score` (float 0–100), `strength` label, `key_matches` list, `experience` string

---

### 2. Multi-Format Resume Parsing

| Format | Library     | Notes                                              |
|--------|-------------|----------------------------------------------------|
| PDF    | pdfplumber  | Multi-page; warns if image-based (no text layer)   |
| DOCX   | python-docx | Extracts paragraphs and table cells                |
| TXT    | built-in    | Tries utf-8 → latin-1 → cp1252                     |

All parsers return `(text: str, error: str | None)`. Errors are shown as inline warnings in
the UI; processing continues for remaining files.

---

### 3. Keyword Extraction & Matching
- Strips common English stop-words and short tokens.
- Ranks remaining words by frequency within the JD.
- Returns the intersection of top JD keywords and words present in the resume.
- Up to 15 matching keywords displayed as chips in the UI.

---

### 4. Experience Estimation
Two-pass heuristic:

1. **Explicit patterns** — regex matches on phrases such as
   "5+ years of experience", "experience of 3 years".
2. **Date-range analysis** — parses `Month YYYY – Month YYYY` blocks,
   unions the year sets, and counts distinct years.

Output labels: `Entry Level` (0–1 yr) · `Mid Level` (2–4) · `Senior Level` (5–9) · `Expert / Lead` (10+)

---

### 5. Batch Folder Processing
- Discovers all `.pdf`, `.docx`, `.txt` files in the supplied folder.
- Streams progress via a callback so Streamlit can update the progress bar in real time.
- Sorts results by score descending; adds a sequential `rank` field.
- Accepts an optional `top_n` parameter to limit output.

---

### 6. Interactive Results UI

| View          | Description                                                         |
|---------------|---------------------------------------------------------------------|
| Metric cards  | Total scanned, Excellent / Good / Moderate counts, average score   |
| Table View    | Sortable dataframe with a native `ProgressColumn` for match %       |
| Detail View   | Dropdown selector → score ring, keyword chips, experience, path    |
| Candidate Cards | Colour-coded HTML cards with strength badge, keyword chips, errors |

---

### 7. Filtering & Sorting
- **Strength filter** — multi-select (Excellent / Good / Moderate / Low)
- **Minimum score** — slider (0–100%)
- **Top-N** — sidebar slider (1–200)
- **Filename search** — live text filter
- **Sort order** — Match % high→low, Match % low→high, File Name A–Z

---

### 8. Export

| Format | Contents                                      | Library     |
|--------|-----------------------------------------------|-------------|
| Excel  | Full filtered results with auto-fit columns   | openpyxl    |
| PDF    | Styled table report with header and timestamp | reportlab   |

Both exports respect the current filter state (only filtered rows are exported).

---

## Strength Classification

| Range   | Label     | Colour  |
|---------|-----------|---------|
| 80–100% | Excellent | Green   |
| 60–79%  | Good      | Blue    |
| 40–59%  | Moderate  | Amber   |
| 0–39%   | Low       | Red     |

---

## Performance Characteristics

| Operation              | Typical time (per resume) |
|------------------------|---------------------------|
| Model load (first run) | 5–15 s (downloads ~90 MB) |
| PDF extraction         | 50–300 ms                 |
| DOCX extraction        | 20–100 ms                 |
| Embedding + scoring    | 80–400 ms                 |

Model is cached after first load; subsequent runs within the same session are fast.

---

## Planned / Possible Extensions

- **Named Entity Recognition** — extract candidate name, email, phone automatically.
- **Section-aware parsing** — weight skills section higher than hobbies section.
- **Batch JD comparison** — score one resume pool against multiple JDs simultaneously.
- **Resume clustering** — group similar candidates to surface diversity in shortlists.
- **ATS field extraction** — auto-fill structured fields (education, certifications, tools).
- **Async processing** — run embedding in a background thread to keep UI responsive for
  very large folders (> 200 resumes).
- **Database storage** — persist results to SQLite so previous runs can be recalled.
