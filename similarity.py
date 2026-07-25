"""
similarity.py
Embedding Generator + Similarity Engine modules.

Primary method: Sentence-BERT embeddings (all-MiniLM-L6-v2) + cosine
similarity -- captures semantic (meaning-level) similarity, not just
keyword overlap.

Fallback method: TF-IDF vectors + cosine similarity (scikit-learn) --
used automatically if `sentence-transformers` / its model weights aren't
available (e.g. first run with no internet access), so the app still works.
"""

from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils import safe_percentage

_MODEL_NAME = "all-MiniLM-L6-v2"
_SBERT_AVAILABLE = True
try:
    from sentence_transformers import SentenceTransformer, util as st_util
except Exception:
    _SBERT_AVAILABLE = False


@lru_cache(maxsize=1)
def _get_sbert_model():
    """Load (and cache) the Sentence-BERT model. Cached so it only loads once."""
    return SentenceTransformer(_MODEL_NAME)


def compute_semantic_similarity(text_a: str, text_b: str):
    """
    Compute a semantic similarity score between two texts.
    Returns (score_percentage: float, method_used: str).
    Tries Sentence-BERT first; falls back to TF-IDF cosine similarity.
    """
    if _SBERT_AVAILABLE:
        try:
            model = _get_sbert_model()
            embeddings = model.encode([text_a, text_b], convert_to_tensor=True)
            score = float(st_util.cos_sim(embeddings[0], embeddings[1])[0][0])
            return safe_percentage(score), "Sentence-BERT (semantic)"
        except Exception:
            pass  # fall through to TF-IDF

    return compute_tfidf_similarity(text_a, text_b), "TF-IDF (keyword-based)"


def compute_tfidf_similarity(text_a: str, text_b: str) -> float:
    """TF-IDF + cosine similarity fallback (scikit-learn only, no downloads needed)."""
    if not text_a.strip() or not text_b.strip():
        return 0.0

    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform([text_a, text_b])
    score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    return safe_percentage(score)


def compute_skill_coverage(matched_count: int, total_jd_skills: int) -> float:
    """Percentage of required (JD) skills that the resume already covers."""
    if total_jd_skills == 0:
        return 0.0
    return safe_percentage(matched_count / total_jd_skills)
