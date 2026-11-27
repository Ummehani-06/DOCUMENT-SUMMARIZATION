# Document Intelligence and Summarization

A Streamlit application that extracts text from PDF, DOCX, and TXT documents and generates abstractive summaries using configurable Hugging Face transformers. The system includes map-reduce summarization for long documents, extractive fallback behavior, document metrics, keyword extraction, and summary export.

## Features

- PDF, DOCX, and TXT document upload
- Text-area input for pasted documents
- Balanced and detailed summary modes with length scaled to document size
- Configurable Hugging Face transformer models
- Sentence-aware chunking that summarizes every section without a final pass discarding details
- Extractive fallback when a transformer cannot be loaded
- Document statistics and keyword insights
- Downloadable summary output
- Unit tests for loaders, summarization, analysis, and evaluation

## Architecture

```text
Streamlit UI
    |
    +-- DocumentLoader --> PDF/DOCX/TXT text extraction
    +-- SummarizationEngine --> Chunking + transformer map-reduce
    +-- Analysis --> metrics and keyword extraction
    +-- Evaluation --> compression statistics
```

## Run locally

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`.

## Test

```powershell
pytest -q
```

## Docker

```powershell
docker build -t document-intelligence .
docker run -p 8501:8501 document-intelligence
```

## project summary

This project demonstrates document text extraction, transformer-based NLP, long-document chunking, caching, fallback design, Streamlit UI development, unit testing, linting, CI/CD, and containerized deployment.
