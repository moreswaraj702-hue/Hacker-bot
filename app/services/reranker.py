import torch

_reranker = None


def get_reranker():

    global _reranker

    if _reranker is None:

        from sentence_transformers import (
            CrossEncoder
        )

        device = (
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

        print(
            f"[RERANKER DEVICE] "
            f"{device}"
        )

        _reranker = CrossEncoder(
            "BAAI/bge-reranker-base",
            device=device
        )

    return _reranker


def rerank(query, chunks, top_n=3):

    reranker = get_reranker()

    pairs = []

    for chunk in chunks:

        heading = chunk.get("heading", "")
        content = chunk.get("content", "")
        book = chunk.get("book", "")

        boosted_text = f"""
Book:
{book}

Heading:
{heading}

IMPORTANT:
The heading represents the primary semantic topic.

Content:
{content}
"""

        pairs.append([query, boosted_text])

    # -------------------------------------------------
    # PREDICT RELEVANCE SCORES
    # -------------------------------------------------

    scores = reranker.predict(pairs)

    # -------------------------------------------------
    # HEADING-AWARE SCORE BOOSTING
    # -------------------------------------------------

    scored_chunks = []

    query_terms = query.lower().replace("/", " ").split()

    conceptual_terms = [
        "what is",
        "overview",
        "introduction",
        "definition",
        "basics"
    ]

    for chunk, score in zip(chunks, scores):

        heading = chunk.get("heading", "").lower()

        # -------------------------------------------------
        # WHOLE-WORD HEADING BOOST
        # -------------------------------------------------

        heading_words = set(
            heading.replace("/", " ").split()
        )

        query_words = set(
            query.lower()
            .replace("/", " ")
            .split()
        )

        heading_overlap = len(
            heading_words & query_words
        )

        score += heading_overlap * 0.03

        # ---- conceptual heading boost
        if any(term in heading for term in conceptual_terms):
            score += 0.05

        scored_chunks.append((chunk, score))

    # -------------------------------------------------
    # SORT BY FINAL SCORE
    # -------------------------------------------------

    ranked = sorted(
        scored_chunks,
        key=lambda x: x[1],
        reverse=True
    )

    # -------------------------------------------------
    # FILTER WEAK CHUNKS
    # -------------------------------------------------

    filtered = [
        chunk
        for chunk, score in ranked
        if score >= 0.12
    ]

    # -------------------------------------------------
    # FALLBACK SAFETY
    # -------------------------------------------------

    if not filtered:
        filtered = [x[0] for x in ranked[:2]]

    return filtered[:top_n]