"""
CLI entry point for Athene pipeline.
"""
import argparse
import logging
from pathlib import Path
from config import Config
from logging_config import setup_logging
from pipeline import process_document

def main():
    parser = argparse.ArgumentParser(description="Athene Document OCR Pipeline")
    parser.add_argument("input", type=str, help="Path to input file or directory")
    args = parser.parse_args()

    setup_logging(Config.LOG_LEVEL)
    Config.validate()

    input_path = Path(args.input)
    if input_path.is_file() and input_path.suffix.lower() == ".pdf":
        doc = process_document(input_path)
        print(f"Processed: {doc.source_path} -> {doc.status}")
    elif input_path.is_dir():
        for file in input_path.iterdir():
            if file.is_file() and file.suffix.lower() == ".pdf":
                doc = process_document(file)
                print(f"Processed: {doc.source_path} -> {doc.status}")
    else:
        logging.error(f"Input path not found or no valid PDF files: {input_path}")

if __name__ == "__main__":
    main()
