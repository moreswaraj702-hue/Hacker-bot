from app.pipelines.pdf_extraction import extract_pdf
from app.pipelines.clean_text import clean_data
from app.pipelines.structure import structure_data
from app.pipelines.chunking import create_chunks
from app.pipelines.refine_chunks import refine_chunks_with_langchain

from app.services.embedding_service import (
    create_embeddings,
    build_faiss_index,
    save_index
)

from app.utils.io_utils import save_json, save_jsonl

import os
from pathlib import Path


def run():
    """
    End-to-end pipeline:

    PDF
    → clean
    → structure
    → chunk
    → refine
    → embeddings
    → FAISS
    """

    # -------------------------------------------------
    # PATHS
    # -------------------------------------------------

    base = Path(".")

    books_dir = base / "data" / "external" / "books"

    raw_path = (
        base / "data" / "raw" / "text" /
        "all_raw_data.json"
    )

    clean_path = (
        base / "data" / "interim" /
        "cleaned.json"
    )

    struct_path = (
        base / "data" / "processed" /
        "structured.jsonl"
    )

    chunk_path = (
        base / "data" / "processed" /
        "chunks.jsonl"
    )

    refined_path = (
        base / "data" / "processed" /
        "refined_chunks.jsonl"
    )

    # -------------------------------------------------
    # 1. EXTRACT PDFs
    # -------------------------------------------------

    all_raw = []

    for file in os.listdir(books_dir):

        if file.endswith(".pdf"):

            path = books_dir / file

            print(f"[PROCESSING] {file}")

            raw = extract_pdf(str(path))

            # attach metadata
            for page in raw:
                page["book"] = file

            all_raw.extend(raw)

    # -------------------------------------------------
    # 2. CLEAN
    # -------------------------------------------------

    cleaned = clean_data(all_raw)

    save_json(cleaned, str(clean_path))

    for i in range(min(10, len(cleaned))):

        print(
            f"[CLEAN] Page {i+1}: "
            f"{len(cleaned[i]['text_blocks'])} blocks"
        )

    # -------------------------------------------------
    # 3. STRUCTURE
    # -------------------------------------------------

    structured = structure_data(cleaned)

    for item in structured:

        if "book" not in item:
            item["book"] = "unknown"

    save_jsonl(structured, str(struct_path))

    print("[STRUCT] Sample:", structured[:3])

    # -------------------------------------------------
    # 4. CHUNKING
    # -------------------------------------------------

    chunks = create_chunks(
        structured,
        max_words=82,
        overlap=16
    )

    for c in chunks:

        if "book" not in c:
            c["book"] = "unknown"

    save_jsonl(chunks, str(chunk_path))

    # -------------------------------------------------
    # 5. REFINE CHUNKS
    # -------------------------------------------------

    refined_chunks = refine_chunks_with_langchain(
        chunks
    )

    for c in refined_chunks:

        if "book" not in c:
            c["book"] = "unknown"

    save_jsonl(refined_chunks, str(refined_path))

    print("[REFINE] Sample:", refined_chunks[:3])

    print(
        f"[REFINE] Total refined chunks: "
        f"{len(refined_chunks)}"
    )

    # -------------------------------------------------
    # 6. CREATE EMBEDDINGS
    # -------------------------------------------------

    print("\n[EMBEDDING] Creating embeddings...")

    embeddings, refined_chunks = create_embeddings(
        refined_chunks
    )

    # -------------------------------------------------
    # 7. BUILD FAISS INDEX
    # -------------------------------------------------

    print("[FAISS] Building index...")

    index = build_faiss_index(embeddings)

    # -------------------------------------------------
    # 8. SAVE INDEX
    # -------------------------------------------------

    save_index(index, refined_chunks)

    print("\n[SUCCESS] Pipeline completed.")


if __name__ == "__main__":
    run()