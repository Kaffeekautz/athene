"""
Configuration loading and validation for Athene pipeline.
Reads from environment variables or .env file.
"""
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

class Config:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    INBOX_DIR: Path = Path(os.getenv("ATHENE_INBOX_DIR", str(PROJECT_ROOT / "verarbeitung" / "input")))
    OUTBOX_DIR: Path = Path(os.getenv("ATHENE_OUTBOX_DIR", str(PROJECT_ROOT / "verarbeitung" / "output")))
    FAILED_DIR: Path = Path(os.getenv("ATHENE_FAILED_DIR", str(PROJECT_ROOT / "verarbeitung" / "failed")))
    ARCHIVE_DIR: Path = Path(os.getenv("ATHENE_ARCHIVE_DIR", str(PROJECT_ROOT / "verarbeitung" / "archive")))
    LOG_LEVEL: str = os.getenv("ATHENE_LOG_LEVEL", "INFO")
    OCR_LANG: str = os.getenv("ATHENE_OCR_LANG", "deu")
    DPI: int = int(os.getenv("ATHENE_DPI", "300"))
    TESSERACT_PATH: Optional[str] = os.getenv("ATHENE_TESSERACT_PATH")
    OCR_PSM: int = int(os.getenv("ATHENE_OCR_PSM", "1"))
    OCR_OEM: int = int(os.getenv("ATHENE_OCR_OEM", "1"))
    RAGCTIVATED: bool = os.getenv("RAG", "False").lower() in ("true", "1", "yes")
    AICTIVATED: bool = os.getenv("AI", "False").lower() in ("true", "1", "yes")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    MODEL: str = os.getenv("MODEL", "")
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0"))
    # Add more config as needed

    @classmethod
    def validate(cls):
        for d in [cls.INBOX_DIR, cls.OUTBOX_DIR, cls.FAILED_DIR, cls.ARCHIVE_DIR]:
            if not d.exists():
                raise FileNotFoundError(f"Directory does not exist: {d}")
