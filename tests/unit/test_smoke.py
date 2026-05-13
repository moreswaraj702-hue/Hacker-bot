import pytest
import sys
import types

pytestmark = pytest.mark.unit

def test_smoke_pipeline(monkeypatch):

    # ---- stub faiss BEFORE importing pipeline
    faiss_module = types.ModuleType("faiss")
    setattr(faiss_module, "normalize_L2", lambda x: None)
    setattr(faiss_module, "IndexFlatIP", lambda d: types.SimpleNamespace(add=lambda x: None))
    sys.modules["faiss"] = faiss_module

    # ---- import after stub
    from app.core.pipeline import RAGPipeline

    # ---- mock heavy internals
    monkeypatch.setattr(
        "app.core.pipeline.load_index",
        lambda path: (None, [])  # no FAISS, no chunks
    )

    monkeypatch.setattr(
        "app.core.pipeline.BM25Retriever",
        lambda chunks: None
    )

    monkeypatch.setattr(
        "app.core.pipeline.answer_query",
        lambda q, i, c, b: {
            "answer": "test",
            "metrics": {},
            "llm_judge": {},
            "quality": "good"
        }
    )

    pipeline = RAGPipeline("dummy_path")  # safe now
    result = pipeline.ask("test")

    assert result["answer"] == "test"