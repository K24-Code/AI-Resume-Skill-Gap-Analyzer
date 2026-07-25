"""
utils.py
Shared helper functions used across the AI Resume Skill Gap Analyzer.
"""

import os
import re
import csv
from typing import List, Set


# ---------------------------------------------------------------------------
# Skill dictionary loading
# ---------------------------------------------------------------------------
def load_skill_dictionary(csv_path: str = "skills.csv") -> List[str]:
    """
    Load the master list of skills from skills.csv.
    Returns a list of lowercase skill strings, sorted by length (longest
    first) so multi-word skills (e.g. "machine learning") are matched
    before shorter substrings (e.g. "learning").
    """
    skills = []
    if not os.path.exists(csv_path):
        return skills

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            skill = row.get("skill", "").strip().lower()
            if skill:
                skills.append(skill)

    # De-duplicate while keeping order, then sort longest-first for matching
    skills = sorted(set(skills), key=len, reverse=True)
    return skills


def load_skill_categories(csv_path: str = "skills.csv") -> dict:
    """Return a dict mapping skill -> category, e.g. {'python': 'programming'}."""
    mapping = {}
    if not os.path.exists(csv_path):
        return mapping
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            skill = row.get("skill", "").strip().lower()
            category = row.get("category", "").strip().lower()
            if skill:
                mapping[skill] = category
    return mapping


# ---------------------------------------------------------------------------
# Generic text helpers
# ---------------------------------------------------------------------------
def normalize_whitespace(text: str) -> str:
    """Collapse repeated whitespace/newlines into single spaces."""
    return re.sub(r"\s+", " ", text).strip()


def safe_percentage(value: float) -> float:
    """Clamp a similarity score into the [0, 100] range and round to 1 decimal."""
    value = max(0.0, min(1.0, value))
    return round(value * 100, 1)


def chunk_list(items: List, size: int) -> List[List]:
    """Split a list into chunks of a given size (used for grid layouts in the UI)."""
    return [items[i:i + size] for i in range(0, len(items), size)]


# ---------------------------------------------------------------------------
# Fallback English stopword list
# ---------------------------------------------------------------------------
# Used if NLTK's stopword corpus has not been downloaded on the host machine,
# so the app degrades gracefully instead of crashing.
FALLBACK_STOPWORDS: Set[str] = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "yourselves", "he", "him", "his", "himself", "she",
    "her", "hers", "herself", "it", "its", "itself", "they", "them", "their",
    "theirs", "themselves", "what", "which", "who", "whom", "this", "that",
    "these", "those", "am", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "having", "do", "does", "did", "doing", "a", "an",
    "the", "and", "but", "if", "or", "because", "as", "until", "while", "of",
    "at", "by", "for", "with", "about", "against", "between", "into",
    "through", "during", "before", "after", "above", "below", "to", "from",
    "up", "down", "in", "out", "on", "off", "over", "under", "again",
    "further", "then", "once", "here", "there", "when", "where", "why",
    "how", "all", "any", "both", "each", "few", "more", "most", "other",
    "some", "such", "no", "nor", "not", "only", "own", "same", "so", "than",
    "too", "very", "s", "t", "can", "will", "just", "don", "should", "now",
}
