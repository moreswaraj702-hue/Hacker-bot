def is_query_relevant(query, chunk):

    query = query.lower()

    heading = chunk.get("heading", "").lower()
    content = chunk.get("content", "").lower()

    query_terms = [
        term.strip()
        for term in query.replace("/", " ").split()
    ]

    matches = 0

    for term in query_terms:

        if len(term) < 2:
            continue

        if term in heading:
            matches += 3

        elif term in content[:700]:
            matches += 1

    # ---- allow broader semantic retrieval
    return matches >= 1