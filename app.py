"""
app.py
AI Resume Skill Gap Analyzer -- Streamlit front end.

Three tabs:
  1. Single Analysis  -- one resume vs. one job description (original feature)
  2. Batch Ranking     -- many resumes vs. one job description, ranked
  3. History           -- every past analysis, persisted in SQLite

Run with:  streamlit run app.py
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd

# ---------------------------------------------------------------------------
# One-time NLP data setup (safe to run on every boot -- no-ops if cached).
# Needed on fresh environments like Streamlit Community Cloud, which only
# runs `pip install -r requirements.txt` and won't fetch model data itself.
# ---------------------------------------------------------------------------
def _ensure_nlp_assets():
    try:
        import spacy
        try:
            spacy.load("en_core_web_sm")
        except OSError:
            from spacy.cli import download as spacy_download
            spacy_download("en_core_web_sm")
    except Exception:
        pass  # app still runs via the blank-tokenizer fallback in skill_extractor.py

    try:
        import nltk
        for pkg in ("stopwords", "punkt", "punkt_tab"):
            try:
                nltk.data.find(f"corpora/{pkg}" if pkg == "stopwords" else f"tokenizers/{pkg}")
            except LookupError:
                nltk.download(pkg, quiet=True)
    except Exception:
        pass  # app still runs via the fallback stopword list in preprocess.py


_ensure_nlp_assets()

from parser import extract_resume_text
from preprocess import preprocess_text
from skill_extractor import SkillExtractor, compare_skills
from similarity import compute_semantic_similarity
from recommendations import get_recommendations
from report_generator import generate_pdf_report
import database

database.init_db()

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Resume Skill Gap Analyzer",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 AI Resume Skill Gap Analyzer")
st.caption(
    "Upload your resume and a job description to get a semantic match score, "
    "a skill gap breakdown, and personalized recommendations."
)


@st.cache_resource
def get_skill_extractor():
    return SkillExtractor("skills.csv")


extractor = get_skill_extractor()


# ---------------------------------------------------------------------------
# Shared analysis logic (used by both Single Analysis and Batch Ranking)
# ---------------------------------------------------------------------------
def analyze_resume_against_jd(resume_file, filename, jd_text_raw, extractor):
    """
    Run the full pipeline for one resume against one job description.
    Returns a plain dict of results -- no Streamlit calls in here, so it's
    reusable for a single upload or a loop over many uploads.
    """
    resume_text_raw = extract_resume_text(resume_file, filename=filename)

    resume_clean = preprocess_text(resume_text_raw)
    jd_clean = preprocess_text(jd_text_raw)

    resume_skills = extractor.extract(resume_text_raw)
    jd_skills = extractor.extract(jd_text_raw)
    matched, missing = compare_skills(resume_skills, jd_skills)

    match_score, method_used = compute_semantic_similarity(resume_clean, jd_clean)

    total_jd = len(jd_skills) or 1
    skill_coverage = round(len(matched) / total_jd * 100, 1)

    recs = get_recommendations(missing)

    return {
        "resume_name": filename,
        "match_score": match_score,
        "method_used": method_used,
        "matched": matched,
        "missing": missing,
        "resume_skills": sorted(resume_skills),
        "jd_skills": sorted(jd_skills),
        "skill_coverage": skill_coverage,
        "recommendations": recs,
    }


def get_jd_text(key_prefix: str):
    """Renders the JD input widgets (paste or upload) and returns (jd_text, jd_label)."""
    jd_input_mode = st.radio(
        "Provide JD via:", ["Paste text", "Upload file"], horizontal=True, key=f"{key_prefix}_mode"
    )
    jd_text_raw = ""
    jd_label = ""
    if jd_input_mode == "Paste text":
        jd_text_raw = st.text_area(
            "Paste the job description here", height=220, key=f"{key_prefix}_paste"
        )
        jd_label = (jd_text_raw[:40] + "...") if len(jd_text_raw) > 40 else jd_text_raw
    else:
        jd_file = st.file_uploader(
            "Upload JD (PDF or DOCX)", type=["pdf", "docx"], key=f"{key_prefix}_file"
        )
        if jd_file is not None:
            jd_text_raw = extract_resume_text(jd_file, filename=jd_file.name)
            jd_label = jd_file.name
    return jd_text_raw, (jd_label or "Untitled JD")


# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_single, tab_batch, tab_history = st.tabs(
    ["🔍 Single Analysis", "📊 Batch Ranking", "🕘 History"]
)

# ===========================================================================
# TAB 1 -- Single Analysis
# ===========================================================================
with tab_single:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("1. Upload Resume")
        resume_file = st.file_uploader(
            "Upload resume (PDF or DOCX)", type=["pdf", "docx"], key="single_resume"
        )

    with col2:
        st.subheader("2. Job Description")
        jd_text_raw, jd_label = get_jd_text("single_jd")

    analyze_clicked = st.button(
        "🔍 Analyze Match", type="primary", use_container_width=True, key="single_analyze_btn"
    )

    if analyze_clicked:
        if resume_file is None:
            st.error("Please upload a resume first.")
        elif not jd_text_raw.strip():
            st.error("Please provide a job description (paste text or upload a file).")
        else:
            with st.spinner("Analyzing resume against job description..."):
                result = analyze_resume_against_jd(
                    resume_file, resume_file.name, jd_text_raw, extractor
                )
                database.save_analysis(
                    resume_name=result["resume_name"],
                    jd_label=jd_label,
                    match_score=result["match_score"],
                    method_used=result["method_used"],
                    matched_skills=result["matched"],
                    missing_skills=result["missing"],
                    skill_coverage=result["skill_coverage"],
                )
            st.session_state["single_results"] = result

    if "single_results" in st.session_state:
        r = st.session_state["single_results"]

        st.divider()
        st.header("📊 Results")

        score_col, gauge_col = st.columns([1, 2])

        with score_col:
            st.metric("Resume Match Score", f"{r['match_score']}%")
            st.caption(f"Method: {r['method_used']}")
            st.metric("Skill Coverage", f"{r['skill_coverage']}%")
            st.metric("Skills Matched", f"{len(r['matched'])} / {len(r['jd_skills'])}")

        with gauge_col:
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=r["match_score"],
                title={"text": "Overall Match Score"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#4B4BFF"},
                    "steps": [
                        {"range": [0, 40], "color": "#FFE0E0"},
                        {"range": [40, 70], "color": "#FFF3CD"},
                        {"range": [70, 100], "color": "#D4F4DD"},
                    ],
                },
            ))
            fig.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=10))
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("✅ Matched Skills")
        st.write(", ".join(r["matched"]) if r["matched"] else "No overlapping skills found.")

        st.subheader("❌ Missing Skills")
        st.write(", ".join(r["missing"]) if r["missing"] else "No missing skills — great match!")

        if r["jd_skills"]:
            bar_fig = go.Figure()
            bar_fig.add_trace(go.Bar(
                x=["Matched", "Missing"],
                y=[len(r["matched"]), len(r["missing"])],
                marker_color=["#4CAF50", "#E74C3C"],
            ))
            bar_fig.update_layout(
                title="Skill Coverage Breakdown",
                yaxis_title="Number of Skills",
                height=320,
            )
            st.plotly_chart(bar_fig, use_container_width=True)

        st.subheader("📚 Recommendations")
        if r["missing"]:
            for skill, rec in r["recommendations"].items():
                with st.expander(f"🔧 {skill}"):
                    st.markdown("**Courses:**")
                    for c in rec["courses"]:
                        st.markdown(f"- {c}")
                    st.markdown("**Certifications:**")
                    for c in rec["certifications"] or ["None specific -- build a project instead."]:
                        st.markdown(f"- {c}")
                    st.markdown("**Suggested Projects:**")
                    for p in rec["projects"]:
                        st.markdown(f"- {p}")
        else:
            st.success("You already cover every skill mentioned in this job description!")

        st.divider()
        pdf_bytes = generate_pdf_report(
            r["match_score"], r["method_used"], r["matched"], r["missing"], r["recommendations"]
        )
        st.download_button(
            "⬇️ Download PDF Report",
            data=pdf_bytes,
            file_name="resume_skill_gap_report.pdf",
            mime="application/pdf",
            key="single_download_btn",
        )

# ===========================================================================
# TAB 2 -- Batch Ranking (many resumes vs. one JD)
# ===========================================================================
with tab_batch:
    st.subheader("1. Upload Multiple Resumes")
    resume_files = st.file_uploader(
        "Upload resumes (PDF or DOCX) — select several at once",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        key="batch_resumes",
    )

    st.subheader("2. Job Description")
    batch_jd_text_raw, batch_jd_label = get_jd_text("batch_jd")

    rank_clicked = st.button(
        "📊 Rank Candidates", type="primary", use_container_width=True, key="batch_rank_btn"
    )

    if rank_clicked:
        if not resume_files:
            st.error("Please upload at least one resume.")
        elif not batch_jd_text_raw.strip():
            st.error("Please provide a job description (paste text or upload a file).")
        else:
            batch_id = pd.Timestamp.now().strftime("batch-%Y%m%d-%H%M%S")
            batch_results = []
            progress = st.progress(0.0, text="Starting batch analysis...")

            for i, resume_file in enumerate(resume_files):
                progress.progress(
                    i / len(resume_files), text=f"Analyzing {resume_file.name} ({i + 1}/{len(resume_files)})..."
                )
                result = analyze_resume_against_jd(
                    resume_file, resume_file.name, batch_jd_text_raw, extractor
                )
                database.save_analysis(
                    resume_name=result["resume_name"],
                    jd_label=batch_jd_label,
                    match_score=result["match_score"],
                    method_used=result["method_used"],
                    matched_skills=result["matched"],
                    missing_skills=result["missing"],
                    skill_coverage=result["skill_coverage"],
                    batch_id=batch_id,
                )
                batch_results.append(result)

            progress.progress(1.0, text="Done.")
            batch_results.sort(key=lambda x: x["match_score"], reverse=True)
            st.session_state["batch_results"] = batch_results

    if "batch_results" in st.session_state:
        results = st.session_state["batch_results"]

        st.divider()
        st.header("🏆 Candidate Ranking")

        leaderboard = pd.DataFrame([
            {
                "Rank": i + 1,
                "Candidate": r["resume_name"],
                "Match Score (%)": r["match_score"],
                "Skill Coverage (%)": r["skill_coverage"],
                "Skills Matched": f"{len(r['matched'])} / {len(r['jd_skills'])}",
                "Method": r["method_used"],
            }
            for i, r in enumerate(results)
        ])
        st.dataframe(leaderboard, use_container_width=True, hide_index=True)

        rank_fig = go.Figure(go.Bar(
            x=[r["resume_name"] for r in results],
            y=[r["match_score"] for r in results],
            marker_color="#4B4BFF",
        ))
        rank_fig.update_layout(
            title="Match Score by Candidate",
            yaxis_title="Match Score (%)",
            height=380,
        )
        st.plotly_chart(rank_fig, use_container_width=True)

        st.subheader("📉 Most Common Skill Gaps in This Batch")
        gap_counter = {}
        for r in results:
            for skill in r["missing"]:
                gap_counter[skill] = gap_counter.get(skill, 0) + 1
        if gap_counter:
            gap_df = pd.DataFrame(
                sorted(gap_counter.items(), key=lambda x: x[1], reverse=True),
                columns=["Skill", "Candidates Missing It"],
            )
            st.dataframe(gap_df, use_container_width=True, hide_index=True)
        else:
            st.success("Every candidate in this batch covers all required skills!")

        st.subheader("🔎 Per-Candidate Detail")
        for r in results:
            with st.expander(f"{r['resume_name']} — {r['match_score']}% match"):
                st.write("**Matched skills:**", ", ".join(r["matched"]) or "None")
                st.write("**Missing skills:**", ", ".join(r["missing"]) or "None")

# ===========================================================================
# TAB 3 -- History
# ===========================================================================
with tab_history:
    st.header("🕘 Analysis History")
    st.caption("Every analysis you've run (single or batch) is saved locally in SQLite.")

    history_df = database.get_history()

    if history_df.empty:
        st.info("No analyses yet — run one from the Single Analysis or Batch Ranking tab.")
    else:
        st.subheader("📈 Match Score Over Time")
        trend_fig = go.Figure(go.Scatter(
            x=history_df["timestamp"][::-1],
            y=history_df["match_score"][::-1],
            mode="lines+markers",
            line=dict(color="#4B4BFF"),
        ))
        trend_fig.update_layout(
            xaxis_title="Time", yaxis_title="Match Score (%)", height=320
        )
        st.plotly_chart(trend_fig, use_container_width=True)

        st.subheader("🚨 Most Frequently Missing Skills (All-Time)")
        freq_df = database.get_missing_skill_frequency(top_n=10)
        if freq_df.empty:
            st.write("No missing-skill data yet.")
        else:
            freq_fig = go.Figure(go.Bar(
                x=freq_df["skill"],
                y=freq_df["count"],
                marker_color="#E74C3C",
            ))
            freq_fig.update_layout(
                title="Skills Most Often Missing Across All Analyses",
                yaxis_title="Times Missing",
                height=350,
            )
            st.plotly_chart(freq_fig, use_container_width=True)

        st.subheader("📋 Full History Table")
        st.dataframe(
            history_df[
                ["timestamp", "resume_name", "jd_label", "match_score",
                 "skill_coverage", "method_used", "batch_id"]
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.divider()
        if st.button("🗑️ Clear History", type="secondary"):
            database.clear_history()
            st.success("History cleared.")
            st.rerun()
