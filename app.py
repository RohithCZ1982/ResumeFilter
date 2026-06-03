"""
app.py — AI Resume Matcher  |  Streamlit front-end
Run:  streamlit run app.py
"""

import time
import os
from pathlib import Path
from typing import Optional

import pandas as pd
import streamlit as st

from utils import export_excel, export_pdf, format_elapsed, strength_color, safe_truncate
from resume_parser import extract_jd_text
from matcher import batch_score


# ---------------------------------------------------------------------------
# Page config & global CSS
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="AI Resume Matcher",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    /* ---- Global ---- */
    [data-testid="stAppViewContainer"] { font-family: 'Inter', sans-serif; }

    /* ---- Header banner ---- */
    .banner {
        background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%);
        padding: 1.6rem 2rem 1.2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        color: white;
    }
    .banner h1 { font-size: 2rem; margin: 0 0 0.3rem; }
    .banner p  { margin: 0; opacity: 0.85; font-size: 0.95rem; }

    /* ---- Strength badges ---- */
    .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        color: white;
    }
    .badge-Excellent { background: #22c55e; }
    .badge-Good      { background: #3b82f6; }
    .badge-Moderate  { background: #f59e0b; }
    .badge-Low       { background: #ef4444; }

    /* ---- Metric cards ---- */
    .metric-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 0.9rem 1.2rem;
        text-align: center;
    }
    .metric-card .label { font-size: 0.78rem; color: #64748b; margin-bottom: 4px; }
    .metric-card .value { font-size: 1.6rem; font-weight: 700; color: #1e3a5f; }

    /* ---- Result row card ---- */
    .result-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #2563eb;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.7rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    /* ---- Sidebar ---- */
    [data-testid="stSidebar"] { background: #f0f4f8; }

    /* ---- Progress bar ---- */
    .stProgress > div > div { background-color: #2563eb; }

    /* ---- Error box ---- */
    .err-box {
        background: #fef2f2;
        border: 1px solid #fca5a5;
        border-radius: 6px;
        padding: 0.5rem 0.8rem;
        font-size: 0.82rem;
        color: #991b1b;
        margin-top: 0.3rem;
    }

    /* ---- Keyword chips ---- */
    .chip {
        display: inline-block;
        background: #dbeafe;
        color: #1e40af;
        border-radius: 12px;
        padding: 1px 8px;
        font-size: 0.75rem;
        margin: 2px 2px 0 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Session state init
# ---------------------------------------------------------------------------

def _init_state():
    defaults = {
        "results": None,
        "jd_text": "",
        "processing_time": None,
        "selected_idx": None,
        "top_n_filter": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()


# ---------------------------------------------------------------------------
# Sidebar — inputs & settings
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("## ⚙️ Settings")
    st.divider()

    st.markdown("### 📁 Resume Folder")
    folder_path_str = st.text_input(
        "Folder path",
        placeholder="/path/to/resumes",
        help="Enter the absolute or relative path to the folder containing resumes (PDF, DOCX, TXT).",
    )

    st.markdown("### 🔍 Filter Results")
    top_n = st.slider(
        "Show top N candidates",
        min_value=1, max_value=200, value=50, step=1,
        help="Limit results to the top N by match score.",
    )
    min_score = st.slider(
        "Minimum match %",
        min_value=0, max_value=100, value=0, step=5,
        help="Hide candidates below this score threshold.",
    )

    st.divider()
    st.markdown("### ℹ️ How to Use")
    st.markdown(
        """
1. **Paste** your Job Description in the main panel,
   _or_ **upload** a JD file (PDF/DOCX).
2. **Enter** the path to the folder containing resumes.
3. Click **▶ Run Analysis**.
4. Browse results, click a row for details,
   then **export** to Excel or PDF.
        """,
        unsafe_allow_html=False,
    )
    st.divider()
    st.caption("Powered by `sentence-transformers` · `all-MiniLM-L6-v2`")


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(
    """
    <div class="banner">
        <h1>🎯 AI Resume Matcher</h1>
        <p>Semantic similarity matching — find the best candidates for your role in seconds.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Job Description input (tab: paste vs upload)
# ---------------------------------------------------------------------------

st.markdown("### 📋 Job Description")
jd_tab_paste, jd_tab_upload = st.tabs(["✍️ Paste JD", "📎 Upload JD File"])

with jd_tab_paste:
    jd_pasted = st.text_area(
        "Paste job description here",
        height=240,
        placeholder="Paste the full job description including required skills, qualifications, responsibilities…",
        key="jd_textarea",
    )

with jd_tab_upload:
    jd_file = st.file_uploader(
        "Upload JD (PDF or DOCX)",
        type=["pdf", "docx"],
        help="Upload the job description as a PDF or Word document.",
    )
    if jd_file:
        with st.spinner("Extracting text from uploaded JD…"):
            jd_from_file, jd_err = extract_jd_text(jd_file)
        if jd_err:
            st.error(f"Could not parse JD: {jd_err}")
        else:
            st.success(f"Extracted {len(jd_from_file):,} characters from '{jd_file.name}'.")
            with st.expander("Preview extracted JD text"):
                st.text(safe_truncate(jd_from_file, 800))

# Resolve effective JD text
jd_text: str = jd_from_file if (jd_file and "jd_from_file" in dir() and jd_from_file) else jd_pasted.strip()


# ---------------------------------------------------------------------------
# Run Analysis button
# ---------------------------------------------------------------------------

st.divider()
run_col, spacer = st.columns([2, 6])
with run_col:
    run_btn = st.button("▶ Run Analysis", type="primary", use_container_width=True)


def _validate_inputs() -> Optional[str]:
    if not jd_text:
        return "Please provide a Job Description (paste or upload)."
    if len(jd_text) < 50:
        return "Job Description is too short. Please provide more detail."
    if not folder_path_str:
        return "Please enter the path to the folder containing resumes."
    folder = Path(folder_path_str.strip())
    if not folder.exists():
        return f"Folder not found: `{folder}`"
    if not folder.is_dir():
        return f"Path is not a directory: `{folder}`"
    return None


if run_btn:
    err_msg = _validate_inputs()
    if err_msg:
        st.error(err_msg)
    else:
        folder = Path(folder_path_str.strip())
        resume_files = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in {".pdf", ".docx", ".txt"}]
        if not resume_files:
            st.warning(f"No PDF, DOCX, or TXT files found in `{folder}`.")
        else:
            # ---- Progress UI ----
            prog_placeholder = st.empty()
            status_placeholder = st.empty()

            with prog_placeholder.container():
                st.markdown(f"**Processing {len(resume_files)} resume(s)…**")
                prog_bar = st.progress(0)

            def progress_cb(current: int, total: int, filename: str):
                pct = current / total if total else 0
                prog_bar.progress(pct)
                status_placeholder.caption(
                    f"Analysing ({current}/{total}): {filename}"
                    if current < total else "✅ Analysis complete!"
                )

            t_start = time.time()
            with st.spinner("Loading AI model and scoring resumes…"):
                results = batch_score(
                    jd_text=jd_text,
                    folder=folder,
                    progress_callback=progress_cb,
                )
            elapsed = time.time() - t_start

            prog_placeholder.empty()
            status_placeholder.empty()

            st.session_state["results"] = results
            st.session_state["jd_text"] = jd_text
            st.session_state["processing_time"] = elapsed
            st.session_state["selected_idx"] = None
            st.rerun()


# ---------------------------------------------------------------------------
# Results section
# ---------------------------------------------------------------------------

results = st.session_state.get("results")

if results is not None:
    proc_time = st.session_state.get("processing_time", 0)

    # ---- Summary metrics ----
    st.divider()
    st.markdown("## 📊 Results")

    total_count = len(results)
    excellent = sum(1 for r in results if r["strength"] == "Excellent")
    good = sum(1 for r in results if r["strength"] == "Good")
    moderate = sum(1 for r in results if r["strength"] == "Moderate")
    avg_score = sum(r["score"] for r in results) / total_count if total_count else 0

    c1, c2, c3, c4, c5 = st.columns(5)
    metrics = [
        (c1, "Total Scanned", total_count),
        (c2, "Excellent Matches", excellent),
        (c3, "Good Matches", good),
        (c4, "Moderate Matches", moderate),
        (c5, "Avg Match %", f"{avg_score:.1f}%"),
    ]
    for col, label, val in metrics:
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="label">{label}</div>'
                f'<div class="value">{val}</div></div>',
                unsafe_allow_html=True,
            )

    st.caption(f"⏱ Processed in {format_elapsed(proc_time)}")

    # ---- Filters ----
    st.divider()
    f_col1, f_col2, f_col3 = st.columns([2, 2, 4])
    with f_col1:
        strength_filter = st.multiselect(
            "Filter by strength",
            ["Excellent", "Good", "Moderate", "Low"],
            default=[],
            placeholder="All strengths",
        )
    with f_col2:
        sort_by = st.selectbox("Sort by", ["Match % (high → low)", "Match % (low → high)", "File Name"])
    with f_col3:
        search_name = st.text_input("Search file name", placeholder="Filter by filename…")

    # Apply filters
    filtered = results[:]
    if strength_filter:
        filtered = [r for r in filtered if r["strength"] in strength_filter]
    if min_score > 0:
        filtered = [r for r in filtered if r["score"] >= min_score]
    if search_name:
        filtered = [r for r in filtered if search_name.lower() in r["file_name"].lower()]
    if sort_by == "Match % (low → high)":
        filtered.sort(key=lambda r: r["score"])
    elif sort_by == "File Name":
        filtered.sort(key=lambda r: r["file_name"].lower())

    no_results_fallback = False
    if not filtered and results:
        no_results_fallback = True
        st.info(
            "No candidates match the active filters. Showing all scanned resumes with their match scores. "
            "Candidates below the threshold are shown as no match."
        )
        filtered = results[:]

    # Trim to top_n after filters
    display_results = filtered[:top_n]

    st.markdown(f"**Showing {len(display_results)} of {len(filtered)} candidates**")

    # ---- Export buttons ----
    exp_col1, exp_col2, exp_col3 = st.columns([2, 2, 6])

    df_export = pd.DataFrame(
        [
            {
                "Rank": r["rank"],
                "File Name": r["file_name"],
                "Match %": r["score"],
                "Strength": r["strength"],
                "Status": "No Match" if min_score > 0 and r["score"] < min_score else "Matched",
                "Experience": r["experience"],
                "Key Matches": ", ".join(r["key_matches"][:10]),
                "Parse Error": r["parse_error"] or "",
                "File Path": r["file_path"],
            }
            for r in filtered
        ]
    )

    with exp_col1:
        xlsx_bytes = export_excel(df_export)
        st.download_button(
            "⬇ Export Excel",
            data=xlsx_bytes,
            file_name="resume_matches.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with exp_col2:
        pdf_bytes = export_pdf(df_export)
        st.download_button(
            "⬇ Export PDF",
            data=pdf_bytes,
            file_name="resume_matches.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    st.divider()

    # ---- Results table (pandas) + detail drill-down ----
    tab_table, tab_detail = st.tabs(["📋 Table View", "🔍 Detail View"])

    with tab_table:
        table_df = pd.DataFrame(
            [
                {
                    "Rank": r["rank"],
                    "File Name": r["file_name"],
                    "Match %": r["score"],
                    "Strength": r["strength"],
                    "Status": "No Match" if min_score > 0 and r["score"] < min_score else "Matched",
                    "Experience": r["experience"],
                    "Key Matches": ", ".join(r["key_matches"][:8]),
                }
                for r in display_results
            ]
        )
        st.dataframe(
            table_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Match %": st.column_config.ProgressColumn(
                    "Match %",
                    min_value=0,
                    max_value=100,
                    format="%.1f%%",
                ),
                "Rank": st.column_config.NumberColumn("Rank", width="small"),
            },
        )

    with tab_detail:
        if not display_results:
            st.info("No results match the current filters.")
        else:
            selected_name = st.selectbox(
                "Select a resume to inspect",
                options=[r["file_name"] for r in display_results],
                index=0,
            )
            selected = next((r for r in display_results if r["file_name"] == selected_name), None)

            if selected:
                score_color = strength_color(selected["strength"])
                st.markdown(
                    f"""
                    <div class="result-card" style="border-left-color:{score_color}">
                        <div style="display:flex; align-items:center; gap:1rem; flex-wrap:wrap;">
                            <div>
                                <div style="font-size:2rem;font-weight:800;color:{score_color}">
                                    {selected['score']:.1f}%
                                </div>
                                <div style="font-size:0.8rem;color:#64748b">Match Score</div>
                            </div>
                            <div>
                                <span class="badge badge-{selected['strength']}">{selected['strength']}</span>
                            </div>
                            <div style="flex:1">
                                <div style="font-size:1.1rem;font-weight:600">{selected['file_name']}</div>
                                <div style="font-size:0.82rem;color:#64748b">{selected['file_path']}</div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                d1, d2 = st.columns(2)
                with d1:
                    st.markdown("**Estimated Experience**")
                    st.info(selected["experience"])
                with d2:
                    st.markdown("**Processing Time**")
                    st.info(f"{selected['elapsed_ms']} ms")

                if selected.get("parse_error"):
                    st.markdown(
                        f'<div class="err-box">⚠️ {selected["parse_error"]}</div>',
                        unsafe_allow_html=True,
                    )

                if selected["key_matches"]:
                    st.markdown("**Top Matching Keywords**")
                    chips = " ".join(
                        f'<span class="chip">{kw}</span>' for kw in selected["key_matches"]
                    )
                    st.markdown(chips, unsafe_allow_html=True)
                else:
                    st.caption("No keyword matches found.")

    # ---- Candidate cards ----
    st.divider()
    st.markdown("### 🏆 Candidate Cards")
    for r in display_results:
        score_color = strength_color(r["strength"])
        kw_chips = " ".join(f'<span class="chip">{kw}</span>' for kw in r["key_matches"][:8])
        err_html = (
            f'<div class="err-box">⚠️ {r["parse_error"]}</div>' if r.get("parse_error") else ""
        )
        st.markdown(
            f"""
            <div class="result-card" style="border-left-color:{score_color}">
                <div style="display:flex; align-items:flex-start; gap:1rem; flex-wrap:wrap;">
                    <div style="min-width:70px; text-align:center;">
                        <div style="font-size:1.5rem;font-weight:800;color:{score_color}">{r['score']:.1f}%</div>
                        <div style="font-size:0.7rem;color:#64748b">Rank #{r['rank']}</div>
                    </div>
                    <div style="flex:1">
                        <div style="font-weight:600;font-size:1rem">{r['file_name']}</div>
                        <div style="font-size:0.8rem;color:#64748b;margin:2px 0">
                            <span class="badge badge-{r['strength']}">{r['strength']}</span>
                            &nbsp;·&nbsp; {r['experience']}
                            &nbsp;·&nbsp; {r['elapsed_ms']} ms
                        </div>
                        <div style="margin-top:6px">{kw_chips}</div>
                        {err_html}
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.divider()
st.markdown(
    "<div style='text-align:center;font-size:0.78rem;color:#94a3b8'>"
    "AI Resume Matcher · Built with Streamlit & sentence-transformers"
    "</div>",
    unsafe_allow_html=True,
)
