"""
preprocess.py
Text Preprocessing module.
Cleans raw resume / job-description text: lowercasing, punctuation removal,
stopword removal, tokenization, and lemmatization.

Primary path uses NLTK (stopwords, tokenizer) and spaCy (lemmatization).
Falls back gracefully to a built-in stopword list and a regex tokenizer if
the NLTK corpora haven't been downloaded yet, so the app never hard-crashes
on a fresh machine.
"""

import re
from utils import FALLBACK_STOPWORDS, normalize_whitespace

# ---------------------------------------------------------------------------
# Optional NLTK setup
# ---------------------------------------------------------------------------
_NLTK_READY = False
try:
    import nltk
    from nltk.corpus import stopwords as nltk_stopwords
    from nltk.tokenize import word_tokenize

    try:
        STOPWORDS = set(nltk_stopwords.words("english"))
    except LookupError:
        nltk.download("stopwords", quiet=True)
        STOPWORDS = set(nltk_stopwords.words("english"))

    try:
        word_tokenize("test sentence")
    except LookupError:
        nltk.download("punkt", quiet=True)
        nltk.download("punkt_tab", quiet=True)

    _NLTK_READY = True
except Exception:
    STOPWORDS = FALLBACK_STOPWORDS


# ---------------------------------------------------------------------------
# Optional spaCy setup (lemmatization)
# ---------------------------------------------------------------------------
_NLP = None
try:
    import spacy
    try:
        _NLP = spacy.load("en_core_web_sm")
    except OSError:
        # Model not downloaded -- fall back to a blank tokenizer-only pipeline
        # (still fine for cleaning/tokenizing; lemmatization is skipped).
        _NLP = spacy.blank("en")
except Exception:
    _NLP = None


def clean_text(text: str) -> str:
    """Lowercase, strip URLs/emails, and remove non-alphanumeric characters."""
    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)          # URLs
    text = re.sub(r"\S+@\S+", " ", text)                    # emails
    text = re.sub(r"[^a-z0-9\+\#\.\s]", " ", text)          # keep C++, C#, versions
    text = normalize_whitespace(text)
    return text


def tokenize(text: str):
    """Tokenize cleaned text into words."""
    if _NLTK_READY:
        try:
            return word_tokenize(text)
        except Exception:
            pass
    return text.split()


def remove_stopwords(tokens):
    """Filter out stopwords and single-character tokens."""
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


def lemmatize(tokens):
    """Lemmatize tokens using spaCy if a full pipeline is available."""
    if _NLP is not None and "lemmatizer" in _NLP.pipe_names:
        doc = _NLP(" ".join(tokens))
        return [tok.lemma_ for tok in doc]
    return tokens


def preprocess_text(raw_text: str) -> str:
    """
    Full preprocessing pipeline:
    clean -> tokenize -> remove stopwords -> lemmatize -> rejoin.
    Returns a single cleaned string (used for embeddings / TF-IDF).
    """
    cleaned = clean_text(raw_text)
    tokens = tokenize(cleaned)
    tokens = remove_stopwords(tokens)
    tokens = lemmatize(tokens)
    return " ".join(tokens)
