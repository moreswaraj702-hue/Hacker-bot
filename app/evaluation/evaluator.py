from typing import List,Dict
from app.services.embedding_service import get_model
import numpy as np

_model = None

def get_eval_model():
    global _model
    if _model is None:
        from app.services.embedding_service import get_model
        _model = get_model()
    return _model

def cosine_similarity(a,b):
    return float(np.dot(a,b) / (np.linalg.norm(a) * np.linalg.norm(b))
                 )

def evaluate_answer(query:str , answer:str, context_chunks:List[Dict]):
    """
    Evaluates rag answers quality"""

    # embed everything

    model = get_eval_model()
    query_vec = model.encode([query])[0]
    answer_vec = model.encode([answer])[0]

    context_text = " ".join([c["content"] for c in context_chunks])
    context_vec = model.encode([context_text])[0]

    # metric 1: cosine similarity between query and answer
    relevance = cosine_similarity(query_vec, answer_vec)
    grounding = cosine_similarity(answer_vec, context_vec)

    return {
        "relevance_score": relevance,
        "grounding_score": grounding
    }
