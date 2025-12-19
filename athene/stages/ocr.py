
"""
OCR stage: Run pytesseract on PDF pages, produce sidecar text.
"""
from athene.models.document import Document
from athene.config import Config
import fitz  # PyMuPDF
from PIL import Image
import pytesseract

def run(doc: Document) -> Document:
    temp_dir = Config.PROJECT_ROOT / ".." / "verarbeitung" / "txt"
    temp_dir.mkdir(parents=True, exist_ok=True)
    sidecar_txt = temp_dir / (doc.source_path.stem + ".txt")
    try:
        pdf_path = str(doc.source_path)
        doc_pdf = fitz.open(pdf_path)
        ocr_text = []
        for page_num in range(doc_pdf.page_count):
            page = doc_pdf.load_page(page_num)
            pix = page.get_pixmap()
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text = pytesseract.image_to_string(
                img,
                lang=getattr(Config, "OCR_LANG", "deu"),
                config=f"--oem {getattr(Config, 'OCR_OEM', 3)} --psm {getattr(Config, 'OCR_PSM', 1)}"
            )
            ocr_text.append(text)
        full_text = "\n".join(ocr_text)
        with open(sidecar_txt, "w", encoding="utf-8") as f:
            f.write(full_text)
        doc.ocr_text = full_text
    except Exception as e:
        print(f"OCR failed for {doc.source_path}: {e}")
        doc.status = "failed"
        doc.error = f"OCR failed: {e}"
    return doc
