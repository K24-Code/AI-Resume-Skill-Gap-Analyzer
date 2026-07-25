"""
skill_extractor.py
Skill Gap Extraction module.
Identifies technical and soft skills present in a piece of text by matching
against the skills.csv dictionary. Uses spaCy's PhraseMatcher when available
(fast, handles multi-word phrases cleanly) and falls back to plain regex
substring matching otherwise -- so it works even without downloading a
spaCy language model.
"""

import re
from typing import List, Set

from utils import load_skill_dictionary

try:
    import spacy
    from spacy.matcher import PhraseMatcher
    _SPACY_AVAILABLE = True
except Exception:
    _SPACY_AVAILABLE = False


class SkillExtractor:
    def __init__(self, skills_csv: str = "skills.csv"):
        self.skill_list = load_skill_dictionary(skills_csv)
        self._nlp = None
        self._matcher = None

        if _SPACY_AVAILABLE and self.skill_list:
            try:
                self._nlp = spacy.blank("en")
                self._matcher = PhraseMatcher(self._nlp.vocab, attr="LOWER")
                patterns = [self._nlp.make_doc(skill) for skill in self.skill_list]
                self._matcher.add("SKILLS", patterns)
            except Exception:
                self._nlp = None
                self._matcher = None

    def extract(self, text: str) -> Set[str]:
        """Return the set of skills (lowercase) found in `text`."""
        if not text:
            return set()

        if self._matcher is not None:
            return self._extract_with_spacy(text)
        return self._extract_with_regex(text)

    # -- spaCy PhraseMatcher path -------------------------------------------------
    def _extract_with_spacy(self, text: str) -> Set[str]:
        doc = self._nlp(text.lower())
        matches = self._matcher(doc)
        found = set()
        for match_id, start, end in matches:
            span = doc[start:end].text.strip()
            if span:
                found.add(span)
        return found

    # -- regex fallback path -------------------------------------------------------
    def _extract_with_regex(self, text: str) -> Set[str]:
        text_lower = text.lower()
        found = set()
        for skill in self.skill_list:
            # word-boundary match; escape special regex chars like '++', '#'
            pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
            if re.search(pattern, text_lower):
                found.add(skill)
        return found


def compare_skills(resume_skills: Set[str], jd_skills: Set[str]):
    """
    Compare resume skills against job-description skills.
    Returns (matched_skills, missing_skills) as sorted lists.
    """
    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)
    return matched, missing
