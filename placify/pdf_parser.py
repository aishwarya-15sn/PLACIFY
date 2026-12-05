
"""Extract readable text from PDF resumes using PyMuPDF."""

import pymupdf

MAX_PDF_BYTES = 5 * 1024 * 1024  # 5 MB


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extract text from PDF bytes and return readable text."""

    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    if len(pdf_bytes) > MAX_PDF_BYTES:
        raise ValueError("PDF must be 5 MB or smaller.")

    if not pdf_bytes.startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF.")

    try:
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
            if document.needs_pass:
                raise ValueError(
                    "Password-protected PDFs are not supported."
                )

            pages = [
                page.get_text("text").strip()
                for page in document
                if page.get_text("text").strip()
            ]

            text = "\n\n".join(pages).strip()

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            "Could not read this PDF. Please try another file."
        ) from exc

    if len(text.split()) < 30:
        raise ValueError(
            "Too little readable text found. "
            "Scanned PDFs may require OCR."
        )

    return text
