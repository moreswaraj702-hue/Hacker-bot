# =========================================================
# IMPORTS
# =========================================================

import os

from app.services.rag_service import (
    answer_query
)

from app.services.bm25_service import (
    BM25Retriever
)

from app.services.answer_compressor import (
    compress_answer
)

from app.services.embedding_service import (
    load_chunks,
    create_embeddings,
    build_faiss_index,
    save_index,
    load_index,
)


# =========================================================
# INDEX CACHE VERSION
# =========================================================

INDEX_VERSION = "v2"


# =========================================================
# RAG PIPELINE
# =========================================================

class RAGPipeline:

    def __init__(self, chunk_path):

        index_path = (
            "data/processed/faiss"
        )

        index_file = os.path.join(
            index_path,
            "index.faiss"
        )

        version_file = os.path.join(
            index_path,
            "version.txt"
        )

        # -------------------------------------------------
        # cache validation
        # -------------------------------------------------

        cache_valid = False

        if (
            os.path.exists(index_file)
            and
            os.path.exists(version_file)
        ):

            with open(
                version_file,
                encoding="utf-8"
            ) as f:

                saved_version = (
                    f.read().strip()
                )

            cache_valid = (
                saved_version
                == INDEX_VERSION
            )

        # -------------------------------------------------
        # load cached index
        # -------------------------------------------------

        if cache_valid:

            print(
                "[INFO] Loading existing "
                "index..."
            )

            self.index, self.chunks = (
                load_index(index_path)
            )

        # -------------------------------------------------
        # rebuild index
        # -------------------------------------------------

        else:

            print(
                "[INFO] Building new "
                "index..."
            )

            self.chunks = load_chunks(
                chunk_path
            )

            embeddings, self.chunks = (
                create_embeddings(
                    self.chunks
                )
            )

            self.index = (
                build_faiss_index(
                    embeddings
                )
            )

            save_index(
                self.index,
                self.chunks,
                index_path
            )

            # -------------------------------------------------
            # save cache version
            # -------------------------------------------------

            os.makedirs(
                index_path,
                exist_ok=True
            )

            with open(
                version_file,
                "w",
                encoding="utf-8"
            ) as f:

                f.write(
                    INDEX_VERSION
                )

        # -------------------------------------------------
        # initialize BM25
        # -------------------------------------------------

        self.bm25 = BM25Retriever(
            self.chunks
        )

        print("[INFO] System ready!")

    # =====================================================
    # retrieval debug
    # =====================================================

    def search(self, query):

        return self.bm25.search(
            query,
            top_k=5
        )

    # =====================================================
    # full RAG pipeline
    # =====================================================

    def ask(self, query):

        result = answer_query(
            query,
            self.index,
            self.chunks,
            self.bm25
        )

        # -------------------------------------------------
        # answer compression
        # -------------------------------------------------

        if (
            isinstance(result, dict)
            and
            "answer" in result
        ):

            result["answer"] = (
                compress_answer(
                    result["answer"]
                )
            )

        return result