
class BM25Retriever:
    """
    keywords-base retrieval service using BM25 algorithm
        """
    
    def __init__(self, chunks):
        from rank_bm25 import BM25Okapi
        # tokenize chunks for BM25
        self.chunks = chunks
        self.tokenized_corpus = [chunk['content'].lower().split() 
                                 for chunk in chunks]
        
        # build BM25 index
        self.bm25 = BM25Okapi(self.tokenized_corpus)

    def search(self, query, top_k=5):

        tokenized_query = query.lower().split()

        scores = self.bm25.get_scores(tokenized_query)

        top_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )[:top_k]

        results = []

        # normalization
        max_score = max(scores) if len(scores) > 0 else 1

        for i in top_indices:

            chunk = self.chunks[i].copy()

            # normalized BM25 score
            chunk["bm25_score"] = float(
                scores[i] / max_score
            )

            results.append(chunk)

        return results
        
