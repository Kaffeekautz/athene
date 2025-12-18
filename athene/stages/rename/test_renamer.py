"""
Unit tests for renamer.py metadata extraction functions.
"""
import unittest
from athene.stages.rename.renamer import extract_date, extract_sender, extract_doctype, propose_filename

class TestMetadataExtraction(unittest.TestCase):
    def test_extract_date_iso(self):
        text = "Rechnung vom 2025-12-17"
        date, conf = extract_date(text)
        self.assertEqual(date, "2025-12-17")
        self.assertGreater(conf, 0.9)

    def test_extract_date_german(self):
        text = "Datum: 17.12.2025"
        date, conf = extract_date(text)
        self.assertEqual(date, "2025-12-17")
        self.assertGreater(conf, 0.7)

    def test_extract_sender(self):
        text = "Muster GmbH\nRechnung"
        sender, conf = extract_sender(text)
        self.assertIn("Muster GmbH", sender)
        self.assertGreater(conf, 0.7)

    def test_extract_doctype_invoice(self):
        text = "Rechnung Nr. 1234"
        doctype, conf = extract_doctype(text)
        self.assertEqual(doctype, "invoice")
        self.assertGreater(conf, 0.8)

    def test_propose_filename(self):
        metadata = {
            'date': ("2025-12-17", 0.95),
            'sender': ("Muster GmbH", 0.8),
            'doctype': ("invoice", 0.9),
        }
        docid = "abc123"
        filename = propose_filename(metadata, docid)
        self.assertTrue(filename.startswith("2025-12-17__Muster_GmbH__invoice__abc123"))
        self.assertTrue(filename.endswith(".pdf"))

if __name__ == "__main__":
    unittest.main()
