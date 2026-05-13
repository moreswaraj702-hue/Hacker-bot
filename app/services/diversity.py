def diversify_by_book(
    results,
    max_per_book=2,
    top_k=6
):
    """
    Diversify retrieval results by:
    - book
    - heading
    - duplicate content

    Improves context variety and reduces redundancy.
    """

    selected = []

    book_count = {}

    seen_headings = set()

    seen_content = set()

    for r in results:

        # ---------------------------------------------
        # metadata
        # ---------------------------------------------

        book = (
            r.get("book", "unknown")
            .strip()
        )

        heading = (
            r.get("heading", "")
            .strip()
            .lower()
        )

        content = (
            r.get("content", "")[:180]
            .strip()
            .lower()
        )

        # ---------------------------------------------
        # init book counter
        # ---------------------------------------------

        if book not in book_count:
            book_count[book] = 0

        # ---------------------------------------------
        # limit per book
        # ---------------------------------------------

        if book_count[book] >= max_per_book:
            continue

        # ---------------------------------------------
        # skip duplicate headings
        # ---------------------------------------------

        if heading and heading in seen_headings:
            continue

        # ---------------------------------------------
        # skip near-duplicate content
        # ---------------------------------------------

        if content in seen_content:
            continue

        # ---------------------------------------------
        # accept result
        # ---------------------------------------------

        selected.append(r)

        book_count[book] += 1

        if heading:
            seen_headings.add(heading)

        seen_content.add(content)

        # ---------------------------------------------
        # stop at top_k
        # ---------------------------------------------

        if len(selected) >= top_k:
            break

    return selected