"""
OCR stage: Run Tesseract/ocrmypdf, produce searchable PDF and sidecar text.
"""
from models.document import Document
from config import Config
import subprocess
from pathlib import Path

def run(doc: Document) -> Document:
    from config import Config
    temp_dir = Config.PROJECT_ROOT / "verarbeitung" / "temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    output_pdf = temp_dir / (doc.source_path.stem + ".ocr.pdf")
    sidecar_txt = temp_dir / (doc.source_path.stem + ".txt")
    cmd = [
        "ocrmypdf",
        "--language", Config.OCR_LANG,
        "--output-type", "pdf",
        "--sidecar", str(sidecar_txt),
        "--pdfa-image-compression", "lossless",
        "--optimize", "0",
        "--tesseract-oem", str(Config.OCR_OEM),
        "--tesseract-pagesegmode", str(Config.OCR_PSM),
        str(doc.source_path),
        str(output_pdf),
    ]
    try:
        subprocess.run(cmd, check=True)
        doc.output_pdf = output_pdf
        with open(sidecar_txt, "r", encoding="utf-8") as f:
            doc.ocr_text = f.read()
    except subprocess.CalledProcessError as e:
        doc.status = "failed"
        doc.error = f"OCR failed: {e}"
    return doc
