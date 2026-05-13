import re


def normalize(text):

    return set(
        re.findall(r"\w+", text.lower())
    )


def topic_overlap_score(query, chunk):

    query_terms = normalize(query)

    heading_terms = normalize(
        chunk.get("heading", "")
    )

    content_terms = normalize(
        chunk.get("content", "")[:300]
    )

    overlap = (
        query_terms.intersection(heading_terms)
        |
        query_terms.intersection(content_terms)
    )

    return len(overlap)


def filter_by_topic(
    query,
    chunks,
    min_overlap=1
):
    """
    Remove weak topical matches.
    """

    filtered = []

    for chunk in chunks:

        score = topic_overlap_score(
            query,
            chunk
        )

        if score >= min_overlap:

            filtered.append(chunk)

    return filtered