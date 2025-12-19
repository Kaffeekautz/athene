"""
Quality control stage: Heuristics for OCR quality, page count, etc.
"""
from athene.models.document import Document

def run(doc: Document) -> Document:
    # Example heuristics
    if not doc.ocr_text or len(doc.ocr_text.strip()) < 20:
        doc.status = "failed"
        doc.error = "OCR result too short or empty"
    # Add more checks as needed
    return doc
