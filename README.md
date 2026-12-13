# Automatic Copy Grader

A Flask application for comparing reference answers and student submissions using document text extraction, OCR and semantic similarity. Originally developed as a collaborative academic project; this repository preserves the original commit history and includes subsequent improvements.

## Features
- Responsive dark interface with document uploads and extracted-text review.
- PDF text extraction with pypdf; scanned pages and images use Tesseract and OpenCV.
- Up to 10 pages per PDF and 20 MB combined request size.
- Cached all-MiniLM-L6-v2 sentence transformer and bidirectional chunk-level cosine similarity.
- Isolated temporary upload directories with automatic cleanup.

## Application screenshots

### Homepage
![Homepage](docs/screenshots/homepage.webp)

### Evaluation dashboard
![Dashboard](docs/screenshots/dashboard.webp)

### Comparison results
![Results](docs/screenshots/results.webp)

Example: unrelated printed answers returned 4.5% semantic similarity in a local test.

## Architecture
```mermaid
flowchart LR
 A[Upload documents] --> B[Flask API]
 B --> C[PDF text extraction or OCR]
 C --> D[Sentence Transformer embeddings]
 D --> E[Cosine similarity]
 E --> F[Results dashboard]
```

## Local setup
Python 3.11 recommended. Install [Tesseract](https://github.com/UB-Mannheim/tesseract/wiki) with English language data and [Poppler for Windows](https://github.com/oschwartz10612/poppler-windows/releases) for scanned PDFs. Add their executable directories to PATH. Verify with `tesseract --version` and `pdfinfo -v`.

```powershell
git clone https://github.com/officialutkarsh7/automatic-copy-grader.git
cd automatic-copy-grader/autograder
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000. The model downloads on first use; subsequent comparisons reuse it within the server process.

## Project structure
- `autograder/app.py`: routes, validation and document extraction
- `autograder/recog.py`: image preprocessing and OCR
- `autograder/checkanswer.py`: embeddings and similarity
- `autograder/templates/`: web interface

## Manual validation
Compare identical printed documents, unrelated documents, paraphrased answers, scanned images, multi-page PDFs, and invalid uploads. Inspect extracted text as well as the score.

## Limitations
Similarity is not a calibrated grade, plagiarism verdict or factual correctness measure. OCR may misread handwriting; mixed text/image pages may omit embedded image text. Chunk matching is approximate and may miss answer ordering or repeated content. Use dummy documents for testing. This is a local academic prototype, not a hardened public upload service.

## Stack
Python, Flask, HTML, CSS, JavaScript, OpenCV, Tesseract, pypdf, pdf2image, Sentence Transformers.
