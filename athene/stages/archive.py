"""
Archival output stage: Write final PDFs, set permissions, route failed docs.
"""
from athene.models.document import Document
from athene.config import Config
from athene.utils.file_ops import safe_copy, set_permissions
from pathlib import Path
import logging

logger = logging.getLogger("athene.archive")

def run(doc: Document) -> Document:
    if not doc.output_pdf and doc.source_path.suffix.lower() != ".pdf":
        print(f"No output PDF to archive for {doc.source_path}")
        doc.status = "failed"
        doc.error = "No output PDF to archive"
        return doc
    # Benenne die Archivdatei nach dem Originalnamen, aber mit .pdf-Endung
    orig_stem = Path(doc.original_filename).stem
    archive_path = Config.ARCHIVE_DIR / f"{orig_stem}.pdf"
    print(f"Archiving document to {archive_path}")
    try:
        if doc.output_pdf:
            safe_copy(doc.output_pdf, archive_path)
        else:
            safe_copy(doc.source_path, archive_path)
        set_permissions(archive_path)
        doc.status = "archived"
        doc.archived_path = archive_path  # <--- für Renaming-Stage
    except Exception as e:
        print(f"Archival failed for {doc.source_path}: {e}")
        doc.status = "failed"
        doc.error = f"Archival failed: {e}"
    return doc

def route_failed(doc: Document):
    failed_path = Config.FAILED_DIR / doc.source_path.name
    try:
        safe_copy(doc.source_path, failed_path)
        set_permissions(failed_path)
        logger.warning(f"Document routed to failed: {failed_path}")
    except Exception as e:
        logger.error(f"Failed to route document: {e}")
