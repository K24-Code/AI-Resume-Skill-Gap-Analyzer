"""
parser.py
Resume Parser module.
Extracts raw text from an uploaded PDF or DOCX resume.

- PDF parsing uses PyMuPDF (imported as `fitz`)
- DOCX parsing uses python-docx
"""

import io
import os

import fitz  # PyMuPDF
import docx  # python-docx

from utils import normalize_whitespace


def extract_text_from_pdf(file) -> str:
    """
    Extract text from a PDF file.
    `file` can be a file path (str) or a file-like object (e.g. from
    Streamlit's file_uploader, which yields a BytesIO-like object).
    """
    text_parts = []

    if hasattr(file, "read"):
        file_bytes = file.read()
        pdf_doc = fitz.open(stream=file_bytes, filetype="pdf")
    else:
        pdf_doc = fitz.open(file)

    try:
        for page in pdf_doc:
            text_parts.append(page.get_text())
    finally:
        pdf_doc.close()

    return normalize_whitespace("\n".join(text_parts))


def extract_text_from_docx(file) -> str:
    """
    Extract text from a DOCX file.
    `file` can be a file path (str) or a file-like object.
    """
    if hasattr(file, "read"):
        # python-docx needs a stream it can seek; wrap raw bytes
        file_stream = io.BytesIO(file.read())
        document = docx.Document(file_stream)
    else:
        document = docx.Document(file)

    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]

    # Also pull text out of tables, since resumes sometimes use table layouts
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    paragraphs.append(cell.text)

    return normalize_whitespace("\n".join(paragraphs))


def extract_resume_text(file, filename: str = None) -> str:
    """
    Unified entry point. Dispatches to the correct extractor based on
    file extension.

    `file`     : file path (str) or file-like object (e.g. Streamlit upload)
    `filename` : optional filename to infer extension when `file` is a
                 file-like object without a usable `.name` attribute.
    """
    if filename is None:
        filename = getattr(file, "name", None) or (file if isinstance(file, str) else "")

    ext = os.path.splitext(filename)[1].lower()

    if ext == ".pdf":
        return extract_text_from_pdf(file)
    elif ext == ".docx":
        return extract_text_from_docx(file)
    else:
        raise ValueError(
            f"Unsupported file type '{ext}'. Please upload a .pdf or .docx resume."
        )
