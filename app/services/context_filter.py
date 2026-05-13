import numpy as np

from app.services.embedding_service import (
    get_model
)


def filter_context(
    query,
    results,
    threshold=0.4
):
    """
    Filter weak chunks using
    cosine similarity.
    """

    # -------------------------------------------------
    # load model
    # -------------------------------------------------

    model = get_model()

    # -------------------------------------------------
    # encode query once
    # -------------------------------------------------

    query_vec = model.encode(
        [query],
        normalize_embeddings=True
    ).astype("float32")[0] # type: ignore

    filtered = []

    # -------------------------------------------------
    # score chunks
    # -------------------------------------------------

    for r in results:

        # use precomputed embeddings
        if "embedding" not in r:
            continue

        chunk_vec = np.array(
            r["embedding"],
            dtype="float32"
        )

        # cosine similarity
        score = float(
            np.dot(
                query_vec,
                chunk_vec
            )
        )

        # optional debug
        r["filter_score"] = score

        if score >= threshold:

            filtered.append(r)

    # -------------------------------------------------
    # fallback recovery
    # -------------------------------------------------

    if not filtered:

        return results[:2]

    return filtered