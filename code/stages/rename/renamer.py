"""
Deterministic, conservative document renaming stage for Athene pipeline.
- Extracts metadata from OCR text using regex/keyword heuristics
- Assigns confidence scores
- Proposes or applies new filenames
- Logs all actions and stores metadata for auditability
"""
import re
import os
import shutil
import logging
from pathlib import Path
from typing import Optional, Dict, Any, Tuple

# Example config (should be loaded from file in real use)
DEFAULT_CONFIG = {
    'date_patterns': [
        r"(?P<date>\d{4}-\d{2}-\d{2})",  # 2025-12-17
        r"(?P<date>\d{2}\.\d{2}\.\d{4})",  # 17.12.2025
    ],
    'sender_patterns': [
        r'(?P<sender>[A-ZÄÖÜ][\w\s&.,-]*(GmbH|AG|e\.V\.|Stiftung|Universität|Kasse|Versicherung|Amt|Behörde|Bank|KG|OHG|GbR|gGmbH|AOK|TK|DAK|IKK|BKK|Barmer|HUK|LKK|BARMER|BfA|DRV|BfA|BKK|BARMER|BARMER GEK|BARMER Ersatzkasse|BARMER Ersatzkasse e\.V\.|BARMER Ersatzkasse AG|BARMER Ersatzkasse GmbH))',
        r'(?P<sender>[A-ZÄÖÜ][\w\s&.,-]*Krankenkasse)',
        r'(?P<sender>[A-ZÄÖÜ][\w\s&.,-]*Versicherung)',
        r'(?P<sender>[A-ZÄÖÜ][\w\s&.,-]*Amt)',
        r'(?P<sender>[A-ZÄÖÜ][\w\s&.,-]*Behörde)',
    ],
    'doctype_keywords': {
        'rechnung': ['Rechnung', 'Faktura', 'Quittung', 'Abrechnung', 'Zahlungsaufforderung', 'Honorarnote'],
        'bescheid': ['Mitteilung', 'Bescheid', 'Nachricht', 'Bewilligung'],
        'brief': ['Brief', 'Schreiben'],
        # Keine englischen Begriffe und kein contract mehr
    },
    'confidence_threshold': 0.7,
    'enabled_fields': ['date', 'doctype', 'sender', 'recipient'],
    'dry_run': False,
}

# Empfänger-Extraktion (Person)
def extract_recipient(text: str, config=DEFAULT_CONFIG) -> Tuple[Optional[str], float]:
    # Suche nach typischen Anrede- oder Empfängerzeilen
    for line in text.splitlines():
        # Suche nach 'Herr', 'Frau', 'An', 'Empfänger', 'z.Hd.'
        match = re.search(r'\b(Herr|Frau|An|Empfänger|z\.Hd\.|zu Händen)\b[\s:]*([A-ZÄÖÜ][\w\s-]+)', line)
        if match:
            recipient = match.group(2).strip()
            recipient = re.sub(r'[^\w\s.-]', '', recipient)
            conf = 0.8
            return recipient, conf
    return None, 0.0

# --- Metadata Extraction Functions ---
def extract_date(text: str, config=DEFAULT_CONFIG) -> Tuple[Optional[str], float]:
    for pattern in config['date_patterns']:
        match = re.search(pattern, text)
        if match:
            date = match.group('date')
            # Heuristic: ISO date = high confidence, D.M.YYYY = medium
            if re.match(r"\d{4}-\d{2}-\d{2}", date):
                return date, 0.95
            else:
                # Convert D.M.YYYY to YYYY-MM-DD
                parts = re.match(r"(\d{2})\.(\d{2})\.(\d{4})", date)
                if parts:
                    y, m, d = parts.group(3), parts.group(2), parts.group(1)
                    return f"{y}-{m}-{d}", 0.8
    return None, 0.0

def extract_sender(text: str, config=DEFAULT_CONFIG) -> Tuple[Optional[str], float]:
    # Suche nach typischen deutschen Firmen/Kassen/Behördennamen
    for pattern in config.get('sender_patterns', []):
        for line in text.splitlines():
            match = re.search(pattern, line)
            if match:
                sender = match.group('sender').strip()
                # Confidence: längere Namen und typische Endungen = höher
                conf = 0.9 if re.search(r'(GmbH|AG|e\.V\.|Kasse|Versicherung|Amt|Behörde)', sender) else 0.8
                sender = re.sub(r'[^\w\s.-]', '', sender)
                return sender, conf
    return None, 0.0

def extract_doctype(text: str, config=DEFAULT_CONFIG) -> Tuple[Optional[str], float]:
    for doctype, keywords in config['doctype_keywords'].items():
        for kw in keywords:
            if kw in text:
                conf = 0.9 if doctype == 'rechnung' else 0.8
                return doctype, conf
    return None, 0.0

# --- Main Renaming Logic ---
def propose_filename(metadata: Dict[str, Tuple[Optional[str], float]], docid: str, config=DEFAULT_CONFIG) -> str:
    parts = []
    # Reihenfolge: Datum, Dokumenttyp (groß), Firma (normalisiert), Empfänger
    if 'date' in config['enabled_fields'] and metadata['date'][0] and metadata['date'][1] >= config['confidence_threshold']:
        parts.append(metadata['date'][0])
    if 'doctype' in config['enabled_fields'] and metadata['doctype'][0] and metadata['doctype'][1] >= config['confidence_threshold']:
        if metadata['doctype'][0] in ['rechnung', 'bescheid', 'brief']:
            parts.append(metadata['doctype'][0].capitalize())
    if 'sender' in config['enabled_fields'] and metadata['sender'][0] and metadata['sender'][1] >= config['confidence_threshold']:
        sender = metadata['sender'][0]
        # Entferne führende Possessivpronomen wie "ihre", "meine", "unsere", "deine", "seine", "unsere", "meiner", "unserer", "Ihrer" (Groß/Kleinschreibung)
        sender = re.sub(r'^(ihre|meine|unsere|deine|seine|meiner|unserer|Ihrer)\s+', '', sender, flags=re.IGNORECASE)
        sender = sender.replace(' ', '_')
        # Normalisiere bekannte Kassen/Firmen
        sender = re.sub(r'(?i)^AOK.*', 'AOK', sender)
        sender = re.sub(r'(?i)^TK.*', 'TK', sender)
        sender = re.sub(r'(?i)^DAK.*', 'DAK', sender)
        sender = re.sub(r'(?i)^Barmer.*', 'Barmer', sender)
        sender = re.sub(r'(?i)^IKK.*', 'IKK', sender)
        sender = re.sub(r'(?i)^HUK.*', 'HUK', sender)
        parts.append(sender)
    if 'recipient' in config['enabled_fields'] and metadata['recipient'][0] and metadata['recipient'][1] >= config['confidence_threshold']:
        parts.append(metadata['recipient'][0].replace(' ', '_'))
    filename_base = '__'.join(parts)
    filename_base = re.sub(r'[^\w.-]', '_', filename_base)
    # Prüfe auf bestehende Dateien und zähle ggf. hoch
    from config import Config
    output_dir = getattr(Config, 'OUTBOX_DIR', Path('.'))
    filename = filename_base + '.pdf'
    counter = 1
    while (output_dir / filename).exists():
        filename = f"{filename_base}__{counter}.pdf"
        counter += 1
    return filename


def rename_document(
    src_path: Path,
    ocr_text: str,
    docid: str,
    config: Dict[str, Any] = DEFAULT_CONFIG,
    dry_run: Optional[bool] = None,
    log_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Propose or apply a new filename for a document based on OCR text and config.
    Returns a dict with metadata, confidence, and actions taken.
    """
    dry_run = config['dry_run'] if dry_run is None else dry_run
    metadata = {
        'date': extract_date(ocr_text, config),
        'doctype': extract_doctype(ocr_text, config),
        'sender': extract_sender(ocr_text, config),
        'recipient': extract_recipient(ocr_text, config),
    }
    new_filename = propose_filename(metadata, docid, config)
    log_entries = []
    if src_path is None:
        action = 'skipped'
        new_path = None
        log_entries.append('No source path for renaming. Skipping.')
    else:
        # Ziel: Output-Ordner, nicht Archive
        from config import Config
        output_dir = getattr(Config, 'OUTBOX_DIR', src_path.parent)
        base_name = new_filename[:-4]  # ohne .pdf
        ext = '.pdf'
        candidate = output_dir / (base_name + ext)
        counter = 1
        # Falls Datei existiert, zähle hoch
        while candidate.exists():
            candidate = output_dir / (f"{base_name}_{counter}{ext}")
            counter += 1
        new_path = candidate
        action = 'proposed' if dry_run else 'renamed'
        if new_path.exists():
            log_entries.append(f"Target file {new_path} already exists. Skipping.")
            action = 'skipped'
        elif not dry_run:
            # Atomic move: copy then move
            tmp_path = new_path.with_suffix('.tmp')
            shutil.copy2(src_path, tmp_path)
            os.rename(tmp_path, new_path)
            log_entries.append(f"Renamed {src_path} -> {new_path}")
            # Entferne .tmp falls noch vorhanden
            if tmp_path.exists():
                try:
                    tmp_path.unlink()
                except Exception as e:
                    log_entries.append(f"Could not remove tmp file: {tmp_path}: {e}")
        else:
            log_entries.append(f"Proposed rename: {src_path} -> {new_path}")
    # Log metadata and confidence
    audit = {
        'original_path': str(src_path) if src_path else None,
        'proposed_path': str(new_path) if new_path else None,
        'metadata': {k: v[0] for k, v in metadata.items()},
        'confidence': {k: v[1] for k, v in metadata.items()},
        'action': action,
        'log': log_entries,
    }
    if log_path:
        with open(log_path, 'a') as f:
            f.write(str(audit) + '\n')
    return audit

# --- Example CLI usage ---
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Propose or apply deterministic document renaming.")
    parser.add_argument("src", type=str, help="Path to PDF file")
    parser.add_argument("ocr", type=str, help="Path to OCR text file")
    parser.add_argument("docid", type=str, help="Internal document ID")
    parser.add_argument("--apply", action="store_true", help="Apply renaming (default: dry-run)")
    parser.add_argument("--log", type=str, help="Path to log file")
    args = parser.parse_args()
    with open(args.ocr, 'r', encoding='utf-8') as f:
        ocr_text = f.read()
    config = DEFAULT_CONFIG.copy()
    config['dry_run'] = not args.apply
    result = rename_document(
        Path(args.src),
        ocr_text,
        args.docid,
        config=config,
        log_path=Path(args.log) if args.log else None,
    )
    print(result)
