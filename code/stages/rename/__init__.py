from .renamer import rename_document, DEFAULT_CONFIG

def run(doc, config=None, dry_run=None):
    """
    Pipeline stage: Propose or apply deterministic renaming based on OCR text and document metadata.
    Modifies doc.proposed_filename and doc.renaming_audit (dict with metadata, confidence, action, log).
    """
    if config is None:
        config = DEFAULT_CONFIG.copy()
    ocr_text = getattr(doc, 'ocr_text', None)
    docid = getattr(doc, 'doc_id', None)
    if not ocr_text or not docid:
        doc.renaming_audit = {'action': 'skipped', 'log': ['Missing OCR text or doc_id.']}
        return doc
    src_path = getattr(doc, 'archived_path', getattr(doc, 'source_path', None))
    audit = rename_document(src_path, ocr_text, docid, config=config, dry_run=dry_run)
    doc.proposed_filename = audit['proposed_path']
    doc.renaming_audit = audit
    return doc
