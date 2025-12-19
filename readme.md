# Athene Document Processing

## Introduction

The main language used in this project is German which explains folder names
To start Athene from command line, use:

```
python athene
```

## Requirements

### Windows

Simple steps for Tesseract installation in Windows:
- Download tesseract exe from https://github.com/UB-Mannheim/tesseract/wiki.
- Install this exe in C:\Program Files (x86)\Tesseract-OCR
- Add Tesseract OCR to your environment variables
- Restart your computer. 
- Check installation by running `tesseract -v` in command prompt.
- If this does not work, you may need to specify the tesseract path in your Python script:
  ```python
  import pytesseract
  pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe'
  ```
- Ensure the language is install in tessdata in the Tesseract installation folder. You can download additional language data files from https://github.com/tesseract-ocr/tessdata

### Linux

1. **Install Tesseract-OCR:**
	```sh
	sudo apt-get update
	sudo apt-get install tesseract-ocr
	```
	For additional languages (e.g., German):
	```sh
	sudo apt-get install tesseract-ocr-deu
	```

2. **Install Python dependencies:**
	```sh
	pip install pytesseract pymupdf Pillow
	```

3. **No code changes are needed**—the script will work as-is on Linux.


For RAG functionality, ensure you have the necessary environment variables set in your `.env` file. You can enable AI and RAG features individually.
for RAG you need https://www.google.com/search?q=install+hnsw&sca_esv=3133790e937d3e51&rlz=1C1CHBD_deDE839DE839&sxsrf=AE3TifPTmtQTx7KW_1CN-Ly7D-rH1RTAhA%3A1766008830143&ei=_idDaYO-COb8i-gP8J7XsQ0&ved=0ahUKEwiDtfbHz8WRAxVm_gIHHXDPNdYQ4dUDCBE&uact=5&oq=install+hnsw&gs_lp=Egxnd3Mtd2l6LXNlcnAiDGluc3RhbGwgaG5zdzIIEAAYgAQYywEyBhAAGAUYHjIGEAAYBRgeMgYQABgFGB4yBhAAGAUYHjIGEAAYBRgeMgYQABgIGB4yBhAAGAgYHjIGEAAYCBgeMgYQABgIGB5I0ThQwQlY5TBwCHgBkAEAmAG8AaAB4wqqAQQwLjEwuAEDyAEA-AEBmAIRoALOC8ICChAAGLADGNYEGEfCAgYQABgHGB7CAgUQABiABMICChAAGIAEGEMYigXCAgcQABiABBgNwgIIEAAYBxgKGB7CAgkQABiABBgKGA3CAggQABgHGAgYHsICCBAAGAgYDRgewgIFEAAY7wXCAggQABiiBBiJBcICCBAAGIAEGKIEwgIJEAAYgAQYExgNwgIKEAAYExgIGA0YHpgDAIgGAZAGCJIHAzguOaAH9C2yBwMwLjm4B_EKwgcGMi03LjEwyAesAYAIAA&sclient=gws-wiz-serp

## What was changed recently?

-> Project structure to work with poetry
-> add ui
-> add rag system