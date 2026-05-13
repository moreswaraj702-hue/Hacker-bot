from langchain_text_splitters import RecursiveCharacterTextSplitter
import re


def refine_chunks_with_langchain(chunks):

    """
    Refine semantic chunks using LangChain splitter.
    Keeps heading + page metadata intact.
    """

    # -------------------------------------------------
    # SPLITTER
    # -------------------------------------------------

    splitter = RecursiveCharacterTextSplitter(

        chunk_size=700,
        chunk_overlap=80,

        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ],
    )

    refined_chunks = []

    chunk_id = 0

    # -------------------------------------------------
    # PROCESS CHUNKS
    # -------------------------------------------------

    for chunk in chunks:

        heading = chunk["heading"]

        content = chunk["content"]

        page = chunk["page"]

        # ---------------------------------------------
        # SPLIT
        # ---------------------------------------------

        splits = splitter.split_text(content)

        for split in splits:

            # -----------------------------------------
            # CLEAN OCR NOISE
            # -----------------------------------------

            split = re.sub(
                r"[^\x00-\x7F]+",
                " ",
                split
            )

            split = re.sub(
                r"\s+",
                " ",
                split
            ).strip()

            # -----------------------------------------
            # REMOVE NOISY CHUNKS
            # -----------------------------------------

            if len(split) < 80:
                continue

            if re.search(r"[\[\]\$\@\#]{2,}", split):
                continue

            # -----------------------------------------
            # APPEND
            # -----------------------------------------

            refined_chunks.append({

                "heading": heading,

                "content": split,

                "page": page,

                "chunk_id": chunk_id,

                "book": chunk.get(
                    "book",
                    "unknown"
                )
            })

            chunk_id += 1

    return refined_chunks