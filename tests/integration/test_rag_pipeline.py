import pytest

pytestmark = pytest.mark.integration

pytest.importorskip("faiss")
pytest.importorskip("rank_bm25")
pytest.importorskip("sentence_transformers")

@pytest.mark.integration
def test_rag_pipeline_runs():
    from app.core.pipeline import RAGPipeline

    pipeline = RAGPipeline("data/processed/refined_chunks.jsonl")

    result = pipeline.ask("What is TCP?")

    assert isinstance(result, dict)
    assert "answer" in result