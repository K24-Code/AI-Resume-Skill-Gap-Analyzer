# AI Resume Skill Gap Analyzer (Machine Learning Only)

A Python + NLP application that compares a candidate's resume against a job
description, finds matching and missing skills, calculates a semantic match
score, and recommends courses, certifications, and projects to close the
gap. Pure ML/NLP + Streamlit — no backend server or database.

## Folder Structure

```
AI_Resume_Analyzer/
├── app.py                # Streamlit UI (Single Analysis / Batch Ranking / History tabs)
├── database.py           # SQLite persistence layer (analysis history)
├── parser.py             # Resume Parser (PDF/DOCX -> text)
├── preprocess.py         # Text cleaning, tokenizing, stopwords, lemmatization
├── skill_extractor.py    # Skill matching against skills.csv
├── similarity.py         # Sentence-BERT embeddings + cosine similarity
├── recommendations.py    # Courses / certifications / project suggestions
├── report_generator.py   # Downloadable PDF report (ReportLab)
├── utils.py               # Shared helpers
├── requirements.txt
├── skills.csv             # Master skill dictionary
├── analyzer_history.db    # Auto-created SQLite database (git-ignored)
└── sample_data/           # Example resume + job description for testing
```

## Features

- **Single Analysis** — one resume vs. one job description: match score, matched/missing skills, recommendations, downloadable PDF report.
- **Batch Ranking** — upload multiple resumes against one job description and get a ranked leaderboard, a per-candidate score chart, and the most common skill gaps across the whole batch.
- **History** — every analysis (single or batch) is persisted to a local SQLite database (`analyzer_history.db`, created automatically on first run). The History tab shows a match-score trend over time, the skills that come up as "missing" most often across all analyses, and a full searchable table of past runs. Includes a "Clear History" button.

## Setup

1. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download NLP data (one-time):**
   ```bash
   python -m spacy download en_core_web_sm
   python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt'); nltk.download('punkt_tab')"
   ```
   > Note: the app is written to **degrade gracefully** if you skip this step —
   > it falls back to a built-in stopword list and regex-based skill matching —
   > but installing them gives you full lemmatization and phrase matching.

4. **First run downloads the embedding model** `all-MiniLM-L6-v2` (~80MB)
   from Hugging Face automatically the first time `similarity.py` runs. This
   requires an internet connection once; it's cached locally afterward. If
   there's no internet available, the app automatically falls back to a
   TF-IDF + cosine similarity score instead — the UI will tell you which
   method was used.

## Run the app

```bash
streamlit run app.py
```

Then open the local URL Streamlit prints (usually `http://localhost:8501`).

## How it works

```
Resume + Job Description
        ↓
   Parsing (PyMuPDF / python-docx)
        ↓
   Preprocessing (spaCy / NLTK / regex)
        ↓
   Skill Extraction (skills.csv dictionary)
        ↓
   Embedding Generation (Sentence-BERT)
        ↓
   Cosine Similarity → Match Score
        ↓
   Skill Gap Detection → Missing Skills
        ↓
   Recommendation Engine → Courses / Certs / Projects
        ↓
   Streamlit Output + downloadable PDF report
```

## Customizing the skill dictionary

Edit `skills.csv` — add a row per skill:

```csv
skill,category
kubernetes,tools
```

To add matching learning recommendations for a new skill, add an entry to
`RECOMMENDATION_DB` in `recommendations.py`. Skills without an entry still
get a sensible generic recommendation automatically.

## Testing without Streamlit's UI

Each module can be used standalone, e.g.:

```python
from parser import extract_resume_text
from preprocess import preprocess_text
from skill_extractor import SkillExtractor, compare_skills
from similarity import compute_semantic_similarity

resume_text = extract_resume_text("sample_data/sample_resume.pdf")
jd_text = open("sample_data/sample_job_description.txt").read()

extractor = SkillExtractor("skills.csv")
matched, missing = compare_skills(extractor.extract(resume_text), extractor.extract(jd_text))
score, method = compute_semantic_similarity(preprocess_text(resume_text), preprocess_text(jd_text))

print(score, method, matched, missing)
```

## Tech Stack

- **Language:** Python
- **UI:** Streamlit
- **Data Processing:** Pandas, NumPy
- **Resume Parsing:** PyMuPDF (PDF), python-docx (DOCX)
- **NLP:** spaCy, NLTK, regex
- **Semantic Similarity:** Sentence Transformers (`all-MiniLM-L6-v2`)
- **ML:** scikit-learn (cosine similarity, TF-IDF fallback)
- **Visualization:** Plotly
- **Reports:** ReportLab
