# Hacker Bot

Hacker Bot is a local Python RAG application for asking networking and cybersecurity questions over a curated PDF library. It extracts text from books, cleans and chunks the content, builds embeddings and a FAISS index, retrieves relevant passages with hybrid search, and generates answers through a local Ollama model.

## What the project does

- Ingests PDFs from `data/external/books/`
- Extracts text with PyMuPDF and falls back to OCR when needed
- Cleans, structures, chunks, and refines extracted content
- Builds semantic embeddings with `sentence-transformers`
- Stores a FAISS index plus chunk metadata for fast retrieval
- Combines semantic search and BM25 keyword search for retrieval
- Reranks, filters, compresses, and prompts a local LLM for answers
- Evaluates answer quality with retrieval metrics and an LLM judge

## High-level flow

```text
PDF books
  -> PDF extraction
  -> text cleaning
  -> structure detection
  -> chunking
  -> chunk refinement
  -> embeddings
  -> FAISS index
  -> hybrid retrieval
  -> prompt building
  -> Ollama answer generation
  -> evaluation
```

## Main control files

- `app/main.py`: interactive CLI entrypoint
- `app/core/pipeline.py`: runtime orchestrator that loads or builds the retrieval index
- `app/services/rag_service.py`: main answer pipeline with retrieval, reranking, filtering, prompting, generation, caching, and evaluation
- `app/pipelines/run_pipeline.py`: end-to-end preprocessing pipeline from PDFs to refined chunks and FAISS
- `run_all.ps1`: automation script for pipeline generation and evaluation

## Project structure

```text
Hacker_bot/
|-- app/
|   |-- main.py
|   |-- api/
|   |-- core/
|   |   `-- pipeline.py
|   |-- evaluation/
|   |-- models/
|   |-- pipelines/
|   |   |-- pdf_extraction.py
|   |   |-- clean_text.py
|   |   |-- structure.py
|   |   |-- chunking.py
|   |   |-- refine_chunks.py
|   |   `-- run_pipeline.py
|   |-- services/
|   |   |-- rag_service.py
|   |   |-- embedding_service.py
|   |   |-- bm25_service.py
|   |   |-- reranker.py
|   |   |-- prompt_builder.py
|   |   |-- cache_service.py
|   |   `-- ...
|   `-- utils/
|-- config/
|   `-- settings.yaml
|-- data/
|   |-- eval/
|   |   `-- test_set.json
|   |-- external/
|   |   `-- books/
|   |-- interim/
|   `-- processed/
|-- docs/
|   |-- PROJECT_STRUCTURE.md
|   `-- guides/
|       `-- FILE_PURPOSES.md
|-- notebooks/
|-- scripts/
|   `-- setup/
|-- tests/
|   |-- integration/
|   `-- unit/
|-- pyproject.toml
|-- requirements.txt
`-- run_all.ps1
```

## Prerequisites

- Python 3.11+
- Ollama running locally on `http://localhost:11434`
- A compatible Ollama model, currently `qwen2.5-coder:3b`
- Tesseract installed if you want OCR fallback for image-heavy or low-text PDF pages

## Data layout

- `data/external/books/`: source PDFs used as the knowledge base
- `data/interim/`: temporary cleaned outputs
- `data/processed/`: structured chunks, refined chunks, and saved FAISS index
- `data/eval/test_set.json`: evaluation queries and expected answers

## Typical workflow

### 1. Build the knowledge base

Run the preprocessing pipeline to extract PDFs, build chunks, generate embeddings, and save the FAISS index:

```powershell
python -m app.pipelines.run_pipeline
```

This produces outputs such as:

- `data/interim/cleaned.json`
- `data/processed/structured.jsonl`
- `data/processed/chunks.jsonl`
- `data/processed/refined_chunks.jsonl`
- `data/processed/faiss/index.faiss`

### 2. Start the interactive chatbot

```powershell
python -m app.main
```

You can then ask questions in the terminal. The runtime loads the saved index if available; otherwise it rebuilds it from `data/processed/refined_chunks.jsonl`.

### 3. Run evaluation

```powershell
python app/evaluation/run_eval.py
python app/evaluation/summarize.py
```

Or use the helper script:

```powershell
.\run_all.ps1
```

## Retrieval and generation pipeline

At query time the system currently does the following:

1. Rewrites the user query
2. Checks response cache
3. Classifies the query type
4. Runs semantic search over FAISS
5. Runs BM25 keyword retrieval
6. Merges both with reciprocal rank fusion
7. Applies topic filtering and reranking
8. Compresses and budgets context
9. Builds a prompt from the selected passages
10. Streams an answer from Ollama
11. Evaluates answer quality and stores cache/debug metadata

## Tests

- `tests/unit/test_smoke.py`: lightweight smoke test for pipeline startup with mocked heavy dependencies
- `tests/integration/test_rag_pipeline.py`: end-to-end integration test for the RAG pipeline

## Current status and caveats

- The repository has moved beyond a scaffold and now contains a working local RAG pipeline.
- The CLI in `app/main.py` currently prints the full response object returned by the pipeline, not just the answer text.
- OCR is optional and only used when Tesseract is available.
- Evaluation depends on the local retrieval index, the book corpus, and a reachable Ollama server.
- `pyproject.toml` currently contains a malformed dependency list, so tools that parse it, including `pytest`, fail before test execution. The immediate issue is a missing comma between `pandas` and `Pillow`.

## Important files to read first

- `README.md`: project overview
- `docs/PROJECT_STRUCTURE.md`: technical layout notes
- `docs/guides/FILE_PURPOSES.md`: beginner-friendly explanation of folders and files
- `app/main.py`: runtime entrypoint
- `app/core/pipeline.py`: main orchestration layer
- `app/services/rag_service.py`: core retrieval and answer logic

## Notes

- `requirements.txt` currently installs the project in editable mode via `-e .`
- The effective dependency list lives in `pyproject.toml`
- Source material should stay under `data/external/books/`
