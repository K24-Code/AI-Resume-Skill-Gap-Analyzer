"""
database.py
Local persistence layer (SQLite) for the AI Resume Skill Gap Analyzer.

No server, no external service -- just Python's built-in `sqlite3` module
writing to a single file (`analyzer_history.db`) next to the app. This is
what turns the app from a stateless, single-session demo into something
that remembers every analysis it has ever run.
"""

import sqlite3
from contextlib import contextmanager
from collections import Counter
from datetime import datetime
from typing import List, Dict, Optional

import pandas as pd

DB_PATH = "analyzer_history.db"


@contextmanager
def _get_conn(db_path: str = DB_PATH):
    conn = sqlite3.connect(db_path)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: str = DB_PATH) -> None:
    """Create the history table if it doesn't already exist. Safe to call every boot."""
    with _get_conn(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analysis_history (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp       TEXT    NOT NULL,
                batch_id        TEXT,
                resume_name     TEXT    NOT NULL,
                jd_label        TEXT    NOT NULL,
                match_score     REAL    NOT NULL,
                method_used     TEXT    NOT NULL,
                skill_coverage  REAL    NOT NULL,
                matched_skills  TEXT,
                missing_skills  TEXT
            )
            """
        )


def save_analysis(
    resume_name: str,
    jd_label: str,
    match_score: float,
    method_used: str,
    matched_skills: List[str],
    missing_skills: List[str],
    skill_coverage: float,
    batch_id: Optional[str] = None,
    db_path: str = DB_PATH,
) -> None:
    """Persist one resume-vs-JD analysis result as a row."""
    init_db(db_path)
    with _get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO analysis_history
                (timestamp, batch_id, resume_name, jd_label, match_score,
                 method_used, skill_coverage, matched_skills, missing_skills)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now().isoformat(timespec="seconds"),
                batch_id,
                resume_name,
                jd_label,
                float(match_score),
                method_used,
                float(skill_coverage),
                ", ".join(matched_skills),
                ", ".join(missing_skills),
            ),
        )


def get_history(db_path: str = DB_PATH) -> pd.DataFrame:
    """Return the full analysis history as a DataFrame, most recent first."""
    init_db(db_path)
    with _get_conn(db_path) as conn:
        df = pd.read_sql_query(
            "SELECT * FROM analysis_history ORDER BY timestamp DESC", conn
        )
    return df


def get_missing_skill_frequency(top_n: int = 10, db_path: str = DB_PATH) -> pd.DataFrame:
    """
    Across every stored analysis, count how often each skill has shown up
    as 'missing'. Useful for spotting the skill gaps that recur most often
    across candidates/JDs over time.
    """
    df = get_history(db_path)
    counter: Counter = Counter()
    for row in df["missing_skills"].dropna():
        for skill in [s.strip() for s in row.split(",") if s.strip()]:
            counter[skill] += 1

    if not counter:
        return pd.DataFrame(columns=["skill", "count"])

    most_common = counter.most_common(top_n)
    return pd.DataFrame(most_common, columns=["skill", "count"])


def clear_history(db_path: str = DB_PATH) -> None:
    """Wipe all stored analyses. Used by the 'Clear History' button in the UI."""
    init_db(db_path)
    with _get_conn(db_path) as conn:
        conn.execute("DELETE FROM analysis_history")
