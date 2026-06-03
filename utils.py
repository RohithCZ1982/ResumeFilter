"""
utils.py — Shared helpers: text cleaning, keyword extraction, experience estimation,
Excel/PDF export, and UI styling.
"""

import re
import time
import io
from pathlib import Path
from typing import List, Optional
import pandas as pd


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

def clean_text(text: str) -> str:
    """Normalise whitespace and remove non-printable characters."""
    if not text:
        return ""
    text = re.sub(r"[^\x20-\x7E\n]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_skills_section(text: str) -> str:
    """
    Extract the Skills section from a resume.
    Looks for patterns like "Skills:", "Technical Skills:", "Core Competencies:", etc.
    Returns the extracted skills text or empty string if not found.
    """
    if not text:
        return ""
    
    # Pattern to find skills section header
    patterns = [
        r"(?:^|\n)\s*(?:technical\s+)?skills\s*:?(.+?)(?:^|\n)\s*(?:experience|education|projects|certif|awards|summary|objective|about)",
        r"(?:^|\n)\s*core\s+(?:skills|competencies)\s*:?(.+?)(?:^|\n)\s*(?:experience|education|projects|certif|awards|summary|objective)",
        r"(?:^|\n)\s*(?:professional\s+)?expertise\s*:?(.+?)(?:^|\n)\s*(?:experience|education|projects|certif|awards)",
        r"(?:^|\n)\s*key\s+(?:skills|competencies)\s*:?(.+?)(?:^|\n)\s*(?:experience|education|projects|certif|awards)",
    ]
    
    text_lower = text.lower()
    for pattern in patterns:
        match = re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1).strip()
    
    return ""


def extract_keywords(text: str, top_n: int = 30) -> List[str]:
    """
    Return the top-N meaningful words from *text* by frequency,
    filtering common English stop-words.
    """
    stop_words = {
        "the", "and", "for", "are", "with", "that", "this", "have", "from",
        "not", "was", "but", "they", "you", "all", "been", "more", "also",
        "into", "its", "can", "will", "may", "has", "our", "your", "their",
        "than", "then", "when", "such", "each", "about", "over", "within",
        "using", "used", "use", "work", "worked", "working", "including",
        "strong", "good", "well", "able", "various", "across", "both", "other",
        "new", "team", "role", "job", "candidate", "experience", "skills",
        "ability", "required", "requirements", "responsibilities",
        "qualification", "qualifications",
    }
    words = re.findall(r"\b[a-zA-Z][a-zA-Z\+\#]{2,}\b", text.lower())
    freq: dict = {}
    for w in words:
        if w not in stop_words:
            freq[w] = freq.get(w, 0) + 1
    sorted_words = sorted(freq, key=lambda k: freq[k], reverse=True)
    return sorted_words[:top_n]


def find_matching_keywords(jd_text: str, resume_text: str, top_n: int = 15) -> List[str]:
    """
    Return keywords that appear in both JD and resume.
    Prioritizes keywords from the dedicated Skills section of the resume.
    """
    jd_keywords = set(extract_keywords(jd_text, top_n=60))
    
    # First, try to extract skills from dedicated Skills section
    skills_section = extract_skills_section(resume_text)
    
    if skills_section:
        # Extract keywords from skills section only
        skills_words = set(re.findall(r"\b[a-zA-Z][a-zA-Z\+\#]{2,}\b", skills_section.lower()))
        matches = jd_keywords & skills_words
        
        if matches:
            # If we found matches in skills section, prioritize them
            # Preserve JD frequency ordering
            ordered = [k for k in extract_keywords(jd_text, top_n=60) if k in matches]
            return ordered[:top_n]
    
    # Fallback: if no dedicated skills section found, use entire resume text
    resume_words = set(re.findall(r"\b[a-zA-Z][a-zA-Z\+\#]{2,}\b", resume_text.lower()))
    matches = jd_keywords & resume_words
    # Preserve rough JD frequency ordering
    ordered = [k for k in extract_keywords(jd_text, top_n=60) if k in matches]
    return ordered[:top_n]


# ---------------------------------------------------------------------------
# Experience estimation
# ---------------------------------------------------------------------------

_YEAR_PATTERNS = [
    re.compile(r"(\d+)\+?\s*years?\s+of\s+(?:work\s+)?experience", re.I),
    re.compile(r"(\d+)\+?\s*years?\s+experience", re.I),
    re.compile(r"experience\s+of\s+(\d+)\+?\s*years?", re.I),
]

_DATE_RANGE = re.compile(
    r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
    r"jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|"
    r"dec(?:ember)?)[,\s]+(\d{4})\s*[-–—to]+\s*"
    r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
    r"jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|"
    r"dec(?:ember)?|present|current|now)[,\s]*(\d{4})?",
    re.I,
)


def estimate_experience(text: str) -> str:
    """Return a human-readable experience estimate or 'Unknown'."""
    for pat in _YEAR_PATTERNS:
        m = pat.search(text)
        if m:
            yrs = int(m.group(1))
            return _exp_label(yrs)

    # Fallback: count distinct year ranges
    years_found = set()
    for m in _DATE_RANGE.finditer(text):
        try:
            start_year = int(m.group(2))
            end_raw = m.group(4)
            end_year = int(end_raw) if end_raw else 2024
            for y in range(start_year, min(end_year + 1, 2025)):
                years_found.add(y)
        except (TypeError, ValueError):
            pass

    if years_found:
        yrs = len(years_found)
        return _exp_label(yrs)

    return "Unknown"


def _exp_label(years: int) -> str:
    if years < 2:
        return f"{years} yr — Entry Level"
    if years < 5:
        return f"{years} yrs — Mid Level"
    if years < 10:
        return f"{years} yrs — Senior Level"
    return f"{years} yrs — Expert / Lead"


# ---------------------------------------------------------------------------
# Match strength
# ---------------------------------------------------------------------------

def match_strength(score: float) -> str:
    """Categorise a 0-100 score into a human label."""
    if score >= 80:
        return "Excellent"
    if score >= 60:
        return "Good"
    if score >= 40:
        return "Moderate"
    return "Low"


def strength_color(strength: str) -> str:
    """Return a hex colour for the strength label."""
    return {
        "Excellent": "#22c55e",
        "Good": "#3b82f6",
        "Moderate": "#f59e0b",
        "Low": "#ef4444",
    }.get(strength, "#6b7280")


# ---------------------------------------------------------------------------
# Export helpers
# ---------------------------------------------------------------------------

def export_excel(df: pd.DataFrame) -> bytes:
    """Serialise *df* to an in-memory Excel workbook and return raw bytes."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Resume Matches")
        ws = writer.sheets["Resume Matches"]
        # Auto-fit column widths (capped at 60)
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 60)
    return buf.getvalue()


def export_pdf(df: pd.DataFrame) -> bytes:
    """Generate a simple PDF summary report and return raw bytes."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        rightMargin=1.5 * cm, leftMargin=1.5 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title2", parent=styles["Title"],
        fontSize=18, spaceAfter=6,
    )
    sub_style = ParagraphStyle(
        "Sub", parent=styles["Normal"],
        fontSize=9, textColor=colors.grey, spaceAfter=14,
    )

    elements = [
        Paragraph("AI Resume Matcher — Results Report", title_style),
        Paragraph(
            f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}  |  "
            f"Total candidates: {len(df)}",
            sub_style,
        ),
        Spacer(1, 0.3 * cm),
    ]

    display_cols = ["Rank", "File Name", "Match %", "Strength", "Experience", "Key Matches"]
    available = [c for c in display_cols if c in df.columns]

    # If there are no available columns or no rows, show a friendly message
    if not available or df.empty:
        msg = "No results to display. No candidates matched or no data available."
        elements.append(Paragraph(msg, styles["Normal"]))
        doc.build(elements)
        return buf.getvalue()

    table_data = [available]
    for _, row in df.iterrows():
        table_data.append([str(row.get(c, "")) for c in available])

    col_widths = [1.2 * cm, 5.5 * cm, 2 * cm, 2.5 * cm, 3.5 * cm, 7.5 * cm]
    col_widths = col_widths[: len(available)]

    tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0f4f8")]),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    elements.append(tbl)
    doc.build(elements)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Misc
# ---------------------------------------------------------------------------

def format_elapsed(seconds: float) -> str:
    """Human-readable elapsed time string."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    m, s = divmod(int(seconds), 60)
    return f"{m}m {s}s"


def is_resume_file(path: Path) -> bool:
    """Return True if *path* has a recognised resume extension."""
    return path.suffix.lower() in {".pdf", ".docx", ".txt"}


def safe_truncate(text: str, max_chars: int = 500) -> str:
    """Truncate *text* at a word boundary near *max_chars*."""
    if len(text) <= max_chars:
        return text
    truncated = text[:max_chars]
    last_space = truncated.rfind(" ")
    return (truncated[:last_space] if last_space > 0 else truncated) + "…"
