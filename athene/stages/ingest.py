"""
Ingest stage: Validate, hash, and register document.
"""
from pathlib import Path
from athene.models.document import Document
from athene.utils.hashing import sha256sum
import mimetypes
import uuid

def run(source_path: Path) -> Document:
    # Validate file type
    mime, _ = mimetypes.guess_type(source_path)
    if mime not in ("application/pdf", "image/tiff"):
        raise ValueError(f"Unsupported file type: {mime}")
    # Compute hash
    sha256 = sha256sum(source_path)
    # Assign stable document ID
    doc_id = str(uuid.uuid5(uuid.NAMESPACE_URL, sha256))
    return Document(
        source_path=source_path,
        sha256=sha256,
        doc_id=doc_id,
        original_filename=source_path.name,
    )
