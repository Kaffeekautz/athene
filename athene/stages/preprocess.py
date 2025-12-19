"""
Preprocessing stage: Deskew, normalize, DPI, etc.
"""
from athene.models.document import Document

def run(doc: Document) -> Document:
    # Placeholder: Call external tools (e.g., ImageMagick) for deskew, normalize, etc.
    # All transformations must be deterministic and reproducible.
    # For now, just pass through.
    return doc
