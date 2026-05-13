import re


def split_sentences(text):

    return re.split(
        r'(?<=[.!?])\s+',
        text
    )


def compress_context(
    query,
    results,
    max_sentences=3
):

    query_terms = set(
        query.lower().split()
    )

    compressed = []

    for chunk in results:

        content = chunk.get(
            "content",
            ""
        )

        sentences = split_sentences(
            content
        )

        scored = []

        for idx, sentence in enumerate(sentences):

            sentence_lower = (
                sentence.lower()
            )

            overlap = sum(

                1
                for term in query_terms

                if term in sentence_lower
            )

            scored.append(
                (sentence, overlap, idx)
            )

        # -------------------------------------------------
        # rank by overlap
        # -------------------------------------------------

        scored.sort(
            key=lambda x: x[1],
            reverse=True
        )

        # -------------------------------------------------
        # keep top sentences
        # -------------------------------------------------

        top_sentences = scored[:max_sentences]

        # -------------------------------------------------
        # restore original order
        # -------------------------------------------------

        top_sentences.sort(
            key=lambda x: x[2]
        )

        best_sentences = [
            s[0]
            for s in top_sentences
        ]

        new_chunk = chunk.copy()

        new_chunk["content"] = " ".join(
            best_sentences
        )

        compressed.append(new_chunk)

    return compressed