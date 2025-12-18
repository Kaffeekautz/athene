"""
Pipeline orchestrator for Athene.
"""
import logging
from pathlib import Path
from athene.config import Config
from athene.models.document import Document
from athene.stages import ingest, preprocess, ocr, qc, optimize, metadata, archive,rename, rag

logger = logging.getLogger("athene.pipeline")

def process_document(source_path: Path) -> Document:
    # Ingest
    doc = ingest.run(source_path)
    print("Ingestion completed.")
    # Preprocessing
    doc = preprocess.run(doc)
    print("Preprocessing completed.")
    # OCR
    doc = ocr.run(doc)
    print("OCR completed. Status:", doc.status)
    print(doc.ocr_text[:500])  # Print first 500 characters of OCR text for debugging
    # Quality Control
    doc = qc.run(doc)
    print("QC completed. Status:", doc.status)

    doc = rag.run(doc)
    print("RAG stage completed. Status:", doc.status)

    if doc.status == "failed":
        archive.route_failed(doc)
        print("Document failed QC. Routed to failed archive.")
        return doc
    # Optimization
    doc = optimize.run(doc)
    print("Optimization completed. Status:", doc.status)
    # Metadata
    doc = metadata.run(doc)
    print("Metadata extraction completed. Status:", doc.status)
    # Archival Output
    doc = archive.run(doc)
    print("Archival output completed." "Status:", doc.status)

    # Deterministisches Renaming (Standardkonfiguration)
    doc = rename.run(doc)
    print("Renaming completed." "Status:", doc.status)
    return doc
