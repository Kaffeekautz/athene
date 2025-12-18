"""
Metadata assignment stage: Assign stable internal document ID, etc.
"""
from athene.models.document import Document

def run(doc: Document) -> Document:
    # Already assigned doc_id in ingest, but can add more metadata here.
    doc.metadata['processed_by'] = 'athene-pipeline'
    return doc
