# Project Interview Guide

## 1. Project Overview

This project is a **Document Intelligence and Text Summarization application** built with Python and Streamlit.

It accepts:

- PDF documents
- DOCX documents
- TXT documents
- Pasted text

It extracts text, generates a summary, calculates document metrics, extracts keywords, evaluates compression, and provides a downloadable summary.

The main problem it solves is helping users understand large documents without reading every word.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10 | Main application language |
| Streamlit | Web interface and user interactions |
| Hugging Face Transformers | Transformer-based summarization |
| PyTorch | Transformer model computation backend |
| PyMuPDF | Extract text from PDF files |
| python-docx | Read text from DOCX paragraphs |
| Regular expressions | Split text and extract words and sentences |
| heapq | Select the highest-scoring fallback sentences |
| pytest | Unit testing |
| Ruff | Code linting |
| Docker | Containerized deployment |
| GitHub Actions | Automated testing and linting |

The available models are:

- `sshleifer/distilbart-cnn-12-6`
- `facebook/bart-large-cnn`

## 3. Architecture

```text
User
  |
Streamlit UI
  |
  +-- document_loader.py
  |     Extract PDF, DOCX, or TXT text
  |
  +-- summarizer.py
  |     Split text into chunks
  |     Run transformer summarization
  |     Or run extractive fallback
  |
  +-- analysis.py
  |     Calculate metrics and keywords
  |
  +-- evaluation.py
        Calculate summary compression
```

## 4. Execution Flow

1. Streamlit starts `app.py`.
2. The sidebar selects Balanced or Detailed mode.
3. The sidebar selects a Hugging Face transformer model.
4. The user uploads a document or pastes text.
5. Uploaded text is sent to `load_document()`.
6. Document metrics are displayed.
7. When Generate summary is selected:
   - Empty text is rejected.
   - Text longer than 50,000 characters is truncated.
   - `SummarizationEngine.summarize()` creates the summary.
   - Keywords are extracted.
   - The compression ratio is calculated.
8. The summary, insights, keywords, and download button are displayed.

## 5. Folder Structure

```text
Text-Summarization-using-NLP-master/
├── app.py
├── src/
│   ├── document_loader.py
│   ├── summarizer.py
│   ├── analysis.py
│   ├── evaluation.py
│   └── __init__.py
├── tests/
├── requirements.txt
├── pyproject.toml
├── Dockerfile
├── README.md
└── .github/workflows/ci.yml
```

## 6. Important Implementation

### `app.py`

`app.py` contains the Streamlit interface.

`get_engine()` creates a summarization engine and caches it:

```python
@st.cache_resource
def get_engine(model_name: str) -> SummarizationEngine:
    return SummarizationEngine(model_name=model_name)
```

The cache prevents the model pipeline from being unnecessarily recreated after Streamlit reruns.

### `SummarizationEngine`

`SummarizationEngine` stores the selected model name and lazily loads the Hugging Face pipeline:

```python
pipeline(
    "summarization",
    model=self.model_name,
    tokenizer=self.model_name,
    device=-1,
)
```

`device=-1` requests CPU execution.

### Transformer summarization

`_transformer_summary()`:

1. Splits text into chunks of approximately 350 words.
2. Passes chunks larger than 35 words to the model.
3. Keeps shorter chunks as they are.
4. Calculates a model output length for each chunk.
5. Adds the chunk summaries to the final output.

The chunk summaries are joined with blank lines. This is chunk-wise summarization, not a final reduction pass over all chunk summaries.

### `_split_text()`

This function keeps complete sentences together where possible.

- A chunk target of 350 words is used.
- Adding a sentence would cross the target, so a flush starts a new chunk.
- A sentence longer than 350 words is split by word count.

### Balanced and Detailed modes

The `_summary_max_length()` function uses:

- Balanced: 32% of chunk words, with a 45 to 135 word range
- Detailed: 45% of chunk words, with a 60 to 180 word range

The detailed mode requests more context, while the balanced mode requests a shorter summary.

### Extractive fallback

`_extractive_summary()`:

1. Splits text into sentences.
2. Tokenizes meaningful words.
3. Removes stop words.
4. Counts word frequencies.
5. Normalizes frequencies.
6. Scores each sentence by its average word importance.
7. Selects top sentences.
8. Returns them in original document order.

Balanced mode selects approximately 25% of sentences. Detailed mode selects approximately 40%.

This fallback does not generate new sentences; it copies sentences from the source.

### `document_loader.py`

`load_document()` supports:

- PDF using PyMuPDF
- DOCX using python-docx
- TXT using UTF-8 decoding

Unknown formats raise `ValueError`. Empty documents raise `ValueError`.

`clean_text()` removes extra whitespace and avoids excessive blank lines. All returned text is limited to 50,000 characters.

### `analysis.py`

`build_document_metrics()` calculates:

- Word count
- Sentence count
- Reading time at 200 words per minute

`extract_keywords()` converts text to lowercase, removes stop words, counts word frequencies, and returns up to 12 keywords.

### `evaluation.py`

The compression ratio is:

```text
summary word count / original word count * 100
```

It measures text reduction, not summary quality.

## 7. Input and Output Processing

### PDF

```text
Uploaded PDF
  -> bytes
  -> PyMuPDF
  -> page text
  -> whitespace cleanup
  -> 50,000-character limit
```

### DOCX

```text
Uploaded DOCX
  -> BytesIO
  -> python-docx
  -> paragraph text
  -> whitespace cleanup
```

### TXT

```text
Uploaded TXT
  -> UTF-8 decode
  -> replace invalid characters
  -> whitespace cleanup
```

Pasted text bypasses file extraction and is used directly.

The output contains:

- Executive summary
- Compression ratio
- Keyword list
- Downloadable text file

## 8. AI/ML Concepts

### Abstractive summarization

The Hugging Face BART models can generate new summary wording based on the source text.

### Extractive summarization

The fallback ranks and copies source sentences.

### Text chunking

Chunking keeps input close to the target model size and lets the application summarize documents longer than the model's normal input limit.

### Frequency-based importance

For the fallback, common meaningful words receive higher frequency scores. Sentences containing those words receive higher sentence scores.

### Caching

`st.cache_resource` keeps the pipeline and engine in memory where supported.

## 9. APIs, Database, and Deployment

### APIs

There is no custom REST API. The Hugging Face model is used through the Python `transformers.pipeline` API.

The first model run may download model files from Hugging Face.

### Database

No database is used.

- No users are stored
- No documents are stored
- No summaries are saved persistently
- Processing happens in memory

### Docker

The Docker image:

- Uses Python 3.10 slim
- Installs required packages
- Copies the project
- Exposes port 8501
- Runs Streamlit on `0.0.0.0:8501`

### GitHub Actions

The CI workflow:

- Runs on push and pull requests
- Uses Ubuntu and Python 3.10
- Installs requirements
- Runs Ruff
- Runs pytest

## 10. Practical Example

Input:

```text
Cloud computing allows organizations to access computing resources on demand.
It improves scalability and reduces the need for physical infrastructure.
Security teams must protect cloud data and monitor unusual activity.
Automation can reduce operational costs.
```

Transformer behavior:

- The text becomes one chunk
- The selected BART model receives the text
- The model generates a shorter summary

Fallback behavior:

1. Remove common stop words
2. Count meaningful words
3. Score sentences
4. Select approximately 25% of sentences for Balanced mode
5. Preserve the selected sentences in original order

## 11. Limitations and Improvements

### Limitations

- CPU inference may be slow
- GPU support is not explicitly configured
- There is no final summary pass over chunk summaries
- PDF quality depends on document structure
- Scanned PDFs may require OCR
- The 50,000-character limit may omit late document content
- Keyword extraction is frequency-based rather than semantic
- Compression ratio does not indicate accuracy or quality
- No database or authentication is implemented
- No automated ROUGE or human quality evaluation is implemented

### Improvements

- Add GPU detection
- Add OCR for scanned PDFs
- Add a final reduction pass
- Add semantic keyword or topic extraction
- Add adjustable summary length
- Add sentence citations
- Add ROUGE evaluation
- Add database persistence
- Add authentication
- Add REST API endpoints
- Stream partial results for better response feedback

## 12. Interview Questions

### What is this project?

It is a Streamlit document summarization system that accepts PDF, DOCX, TXT, or pasted text and creates an executive summary using Hugging Face transformers.

### What happens if the transformer model cannot load?

The application catches `ImportError`, `OSError`, `RuntimeError`, and `ValueError`, then uses extractive summarization.

### What is abstractive summarization?

Abstractive summarization generates a summary using new or rephrased wording.

### What is extractive summarization?

Extractive summarization copies and combines important source sentences.

### Why is text chunked?

Transformer models have input limits. Chunking lets the application summarize documents longer than one model input.

### Is this true map-reduce summarization?

No. It summarizes each chunk and joins the summaries, but it does not create a final summary from all chunk summaries.

### Why is `st.cache_resource` used?

It caches the Python summarization engine across Streamlit reruns, avoiding repeated model setup.

### How does the fallback score sentences?

It removes stop words, normalizes word frequencies, and averages those frequencies across each sentence.

### How is the compression ratio calculated?

It divides summary word count by original word count and multiplies by 100.

### How are files extracted?

PDF uses PyMuPDF, DOCX uses python-docx, and TXT uses UTF-8 decoding.

### How is the project tested?

pytest covers loaders, text metrics, keyword extraction, fallback behavior, chunk splitting, and summary compression. Ruff validates code style and lint rules.

## 13. Two-Minute Interview Explanation

> “I built a Document Intelligence application that converts PDF, DOCX, TXT, or pasted text into an executive summary.
>
> The Streamlit interface lets the user choose Balanced or Detailed mode and select between DistilBART and BART models.
>
> Uploaded documents are processed by a document-loader module. PDFs are read using PyMuPDF, DOCX files using python-docx, and TXT files using UTF-8 decoding. The text is cleaned and limited to 50,000 characters.
>
> The summarization engine divides the document into approximately 350-word chunks and sends each chunk to a Hugging Face summarization pipeline running on CPU. The summary size depends on chunk length and the selected mode.
>
> If transformer loading or processing fails, an extractive fallback removes stop words, scores word frequencies, ranks sentences, and returns selected source sentences in their original order.
>
> The application also shows word count, sentence count, reading time, keywords, compression ratio, and a downloadable summary.
>
> I used pytest for unit testing, Ruff for linting, Docker for deployment, and GitHub Actions for continuous integration.”

