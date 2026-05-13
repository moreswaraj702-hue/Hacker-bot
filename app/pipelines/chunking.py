def create_chunks(structured_data, max_words=120, overlap=20):

    chunks = []

    current_heading = None
    buffer = []
    current_page = None
    current_book = None   # ✅ added

    for item in structured_data:
        item_type = item['type']
        text = item['text']
        page = item['page']

        if item_type in ['Heading', 'Title']:

            if current_heading and buffer:
                chunks.extend(
                    split_into_chunks(
                        current_heading,
                        buffer,
                        current_page,
                        current_book,   # ✅ correct
                        max_words,
                        overlap
                    )
                )

            current_heading = text
            buffer = []
            current_page = page
            current_book = item.get("book", "unknown")  # ✅ set here

        elif item_type == 'NarrativeText':
            buffer.append(text)

    # ---- final flush
    if current_heading and buffer:
        chunks.extend(
            split_into_chunks(
                current_heading,
                buffer,
                current_page,
                current_book,   # ✅ correct
                max_words,
                overlap
            )
        )

    return chunks
    

## helper function 
def estimate_tokens(text):
    """
    Rough token estimator:
    1 token ≈ 0.75 words
    """
    return int(len(text.split()) * 0.75)

def split_into_chunks(heading, paragraphs, page, book, max_words, overlap):

    text = ' '.join(paragraphs)
    words = text.split()

    chunks = []
    start = 0

    while start < len(words):

        end = start + max_words
        chunk_words = words[start:end]

        chunk_text = ' '.join(chunk_words)

        # ---- token safety
        if estimate_tokens(chunk_text) > 200:
            end = start + int(max_words * 0.8)
            chunk_text = ' '.join(words[start:end])

        chunks.append({
            'heading': heading,
            'content': chunk_text,
            'page': page,        
            'book': book
        })

        start += (max_words - overlap)

    return chunks