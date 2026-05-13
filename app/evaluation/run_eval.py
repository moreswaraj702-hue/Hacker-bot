import json
import os

from sentence_transformers import (
    SentenceTransformer
)

from sklearn.metrics.pairwise import (
    cosine_similarity
)

from app.core.pipeline import (
    RAGPipeline
)


# =========================================================
# SAVE JSONL
# =========================================================

def save_jsonl(data, path):

    os.makedirs(
        os.path.dirname(path),
        exist_ok=True
    )

    with open(
        path,
        "a",
        encoding="utf-8"
    ) as f:

        for item in data:

            f.write(

                json.dumps(
                    item,
                    default=str,
                    ensure_ascii=False
                )

                + "\n"
            )


# =========================================================
# REFERENCE SIMILARITY
# =========================================================

def compute_reference_score(
    model,
    expected,
    answer
):

    if not expected or not answer:

        return 0.0

    expected_vec = model.encode(
        [expected],
        normalize_embeddings=True
    )

    answer_vec = model.encode(
        [answer],
        normalize_embeddings=True
    )

    score = cosine_similarity(
        expected_vec,
        answer_vec
    )[0][0]

    return float(score)


# =========================================================
# MAIN EVALUATION
# =========================================================

def run():

    # -------------------------------------------------
    # initialize pipeline
    # -------------------------------------------------

    pipeline = RAGPipeline(
        "data/processed/refined_chunks.jsonl"
    )

    # -------------------------------------------------
    # lightweight eval model
    # -------------------------------------------------

    eval_model = SentenceTransformer(
        "BAAI/bge-small-en-v1.5"
    )

    # -------------------------------------------------
    # load dataset
    # -------------------------------------------------

    with open(
        "data/eval/test_set.json",
        encoding="utf-8"
    ) as f:

        dataset = json.load(f)

    results = []

    infra_failures = 0

    # -------------------------------------------------
    # warmup
    # -------------------------------------------------

    print("[INFO] Warming up model...")

    try:

        pipeline.ask(
            "What is TCP/IP?"
        )

    except Exception as e:

        print(
            f"[WARNING] Warmup failed: {e}"
        )

    # -------------------------------------------------
    # reset trace file
    # -------------------------------------------------

    trace_path = (
        "data/eval/eval_traces.jsonl"
    )

    open(
        trace_path,
        "w",
        encoding="utf-8"
    ).close()

    # -------------------------------------------------
    # evaluation loop
    # -------------------------------------------------

    for item in dataset:

        query = item["query"]

        expected = item.get(
            "expected",
            ""
        )

        print(f"\n[QUERY] {query}")

        result = pipeline.ask(query)

        # -------------------------------------------------
        # infra/model failure handling
        # -------------------------------------------------

        answer_text = result.get(
            "answer",
            ""
        ).lower()

        if (
            "error" in answer_text
            or
            "could not connect" in answer_text
        ):

            infra_failures += 1

            print(
                "[SKIPPED] "
                "Model connection failure"
            )

            continue

        # -------------------------------------------------
        # reference similarity
        # -------------------------------------------------

        reference_score = (
            compute_reference_score(
                eval_model,
                expected,
                result["answer"]
            )
        )

        # -------------------------------------------------
        # summary result
        # -------------------------------------------------

        summary_result = {

            "query": query,

            "answer": result["answer"],

            "reference_score":
                reference_score,

            "metrics": result[
                "metrics"
            ],

            "llm_judge": result[
                "llm_judge"
            ],

            "quality": result[
                "quality"
            ]
        }

        results.append(
            summary_result
        )

        # -------------------------------------------------
        # detailed trace
        # -------------------------------------------------

        trace = {

            "query": query,

            "expected": expected,

            "answer": result[
                "answer"
            ],

            "reference_score":
                reference_score,

            "sources": result.get(
                "sources",
                ""
            ),

            "chunks": [

                {
                    "book": c.get(
                        "book",
                        ""
                    ),

                    "page": c.get(
                        "page",
                        ""
                    ),

                    "heading": c.get(
                        "heading",
                        ""
                    ),

                    "hybrid_score": c.get(
                        "hybrid_score",
                        0
                    )
                }

                for c in result.get(
                    "chunks",
                    []
                )
            ],

            "metrics": result[
                "metrics"
            ],

            "llm_judge": result[
                "llm_judge"
            ],

            "quality": result[
                "quality"
            ],

            "debug": result.get(
                "debug",
                {}
            )
        }

        save_jsonl(
            [trace],
            trace_path
        )

    # -------------------------------------------------
    # save summary results
    # -------------------------------------------------

    with open(
        "data/eval/results.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            results,
            f,
            indent=2,
            ensure_ascii=False
        )

    # -------------------------------------------------
    # infra summary
    # -------------------------------------------------

    print(
        f"\n[INFRA FAILURES] "
        f"{infra_failures}"
    )

    return results


# =========================================================
# ENTRY
# =========================================================

if __name__ == "__main__":

    run()