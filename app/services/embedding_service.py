import hashlib
import os
import pickle
import json
import numpy as np
import torch
# lazy-loaded embedding model
_model = None

def get_model():

    global _model

    if _model is None:

        from sentence_transformers import (
            SentenceTransformer
        )

        device = (
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

        print(f"[EMBEDDING DEVICE] {device}")

        _model = SentenceTransformer(
            "BAAI/bge-large-en-v1.5",
            device=device
        )

    return _model

def load_chunks(file_path):
    chunks=[]
    with open(file_path, 'r',encoding='utf-8') as f:
        for line in f:
            chunks.append(json.loads(line))
    return chunks

def create_embeddings(chunks):

    model = get_model()

    # -------------------------------------------------
    # build embedding texts
    # -------------------------------------------------

    texts = [

        f"""
Book: {chunk.get('book', '')}

Heading:
{chunk.get('heading', '')}

Content:
{chunk['content']}
"""

        for chunk in chunks
    ]

    # -------------------------------------------------
    # generate embeddings
    # -------------------------------------------------

    embeddings = model.encode(
        texts,
        batch_size=32,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    embeddings = np.array(
        embeddings
    ).astype("float32")

    # -------------------------------------------------
    # store embeddings inside chunks
    # -------------------------------------------------

    for chunk, emb in zip(
        chunks,
        embeddings
    ):

        chunk["embedding"] = (
            emb.tolist()
        )
    # -------------------------------------------------
    # stable chunk ids
    # -------------------------------------------------

    for chunk in chunks:

        identity = f"""

    {chunk.get('book', '')}
    {chunk.get('page', '')}
    {chunk.get('heading', '')}
    {chunk.get('content', '')[:500]}

    """

        chunk["chunk_id"] = (
            hashlib.md5(
                identity.encode("utf-8")
            ).hexdigest()
        )

    return embeddings, chunks

def build_faiss_index(embeddings):
    import numpy as np
    import faiss

    # ---- validate input
    if embeddings is None:
        raise ValueError("Embeddings is None.")

    if not isinstance(embeddings, np.ndarray):
        raise TypeError("Embeddings must be a numpy array.")

    if embeddings.ndim != 2:
        raise ValueError(f"Expected 2D embeddings, got shape {embeddings.shape}")

    if embeddings.shape[0] == 0:
        raise ValueError("No embeddings to index.")

    if embeddings.shape[1] == 0:
        raise ValueError("Embedding dimension is zero.")

    # ---- ensure correct dtype
    if embeddings.dtype != np.float32:
        embeddings = embeddings.astype("float32")

    # ---- normalize + build index
    faiss.normalize_L2(embeddings)

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings) # type: ignore

    return index

# =========================================================
# app/services/embedding_service.py
# =========================================================

def search(query, index, chunks, top_k=10):

    model = get_model()

    query_vec = model.encode(
        [
            f"Represent this sentence for searching relevant passages: {query}"
        ],
        normalize_embeddings=True
    ).astype("float32") # type: ignore

    distances, indices = index.search(
        query_vec,
        top_k
    )

    results = []

    for score, idx in zip(
        distances[0],
        indices[0]
    ):

        chunk = chunks[idx].copy()

        chunk["semantic_score"] = float(score)

        results.append(chunk)

    return results


def save_index(index , chunks, path="data/processed/faiss"):
    import faiss
    """
    save FAISS index + chunk metadata for later use.

    """
    # saving FAISS index
    os.makedirs(path, exist_ok=True)
    faiss.write_index(index , os.path.join(path, "index.faiss"))

    # saving chunk metadata
    with open(os.path.join(path, "chunks.pkl"), "wb") as f:
        pickle.dump(chunks, f)

    print(f"Index and chunks saved to {path}")



def load_index(path="data/processed/faiss"):
    import faiss
    """
    load FAISS index + chunk metadata.
    """
    index = faiss.read_index(os.path.join(path, "index.faiss"))
    with open(os.path.join(path, "chunks.pkl"), "rb") as f:
        chunks = pickle.load(f)
    return index , chunks