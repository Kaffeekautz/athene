"""
Archival output stage: Write final PDFs, set permissions, route failed docs.
"""
from models.document import Document
from config import Config
from utils.file_ops import safe_copy, set_permissions
from pathlib import Path
import shutil
import logging

logger = logging.getLogger("athene.archive")

def run(doc: Document) -> Document:
    if not doc.output_pdf:
        doc.status = "failed"
        doc.error = "No output PDF to archive"
        return doc
    # Benenne die Archivdatei nach dem Originalnamen, aber mit .pdf-Endung
    orig_stem = Path(doc.original_filename).stem
    archive_path = Config.ARCHIVE_DIR / f"{orig_stem}.pdf"
    try:
        safe_copy(doc.output_pdf, archive_path)
        set_permissions(archive_path)
        doc.status = "archived"
        doc.archived_path = archive_path  # <--- für Renaming-Stage
    except Exception as e:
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
