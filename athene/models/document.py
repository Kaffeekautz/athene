"""
Document dataclass and pipeline state for Athene.
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Dict, Any

@dataclass
class Document:
    source_path: Path
    sha256: str
    doc_id: str
    original_filename: str
    stage_data: Dict[str, Any] = field(default_factory=dict)
    ocr_text: Optional[str] = None
    page_count: Optional[int] = None
    output_pdf: Optional[Path] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: str = "pending"  # pending, failed, archived, etc.
    error: Optional[str] = None
    archived_path: Optional[Path] = None  # für Renaming-Stage
