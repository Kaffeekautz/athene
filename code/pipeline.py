"""
Pipeline orchestrator for Athene.
"""
import logging
from pathlib import Path
from config import Config
from models.document import Document
from stages import ingest, preprocess, ocr, qc, optimize, metadata, archive

logger = logging.getLogger("athene.pipeline")

def process_document(source_path: Path) -> Document:
    # Ingest
    doc = ingest.run(source_path)
    # Preprocessing
    doc = preprocess.run(doc)
    # OCR
    doc = ocr.run(doc)
    # Quality Control
    doc = qc.run(doc)
    if doc.status == "failed":
        archive.route_failed(doc)
        return doc
    # Optimization
    doc = optimize.run(doc)
    # Metadata
    doc = metadata.run(doc)
    # Archival Output
    doc = archive.run(doc)

    # Deterministisches Renaming (Standardkonfiguration)
    from stages import rename
    doc = rename.run(doc)
    return doc
