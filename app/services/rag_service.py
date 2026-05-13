
from app.services.context_filter import filter_context
from app.services.query_rewriter import rewrite_query
from app.services.diversity import diversify_by_book
from app.services.embedding_service import search
from app.services.reranker import rerank
from app.services.context_compressor import compress_context
from app.services.cache_service import (get_cached_response,save_cached_response)
from app.services.topic_filter import filter_by_topic

from app.evaluation.evaluator import evaluate_answer
from app.evaluation.llm_judge import evaluate_with_llm

from app.services.query_classifier import classify_query
from app.services.prompt_builder import build_prompt

import requests
import json
import time


# =========================================================
# CONFIG
# =========================================================

SEMANTIC_TOP_K = 9
KEYWORD_TOP_K = 9

RERANK_TOP_K = 7

# STRICT_THRESHOLD = 0.60
# FALLBACK_THRESHOLD = 0.45

MAX_PER_BOOK = 3

MAX_CONTEXT_CHARS = 2500

ENABLE_LLM_JUDGE = True

# =========================================================
# DYNAMIC RETRIEVAL CONFIG
# =========================================================

RETRIEVAL_CONFIG = {

    "definition": {
        "semantic_k": 5,
        "keyword_k": 5,
        "rerank_k": 3,
        "strict_threshold": 0.62,
        "fallback_threshold": 0.48
    },

    "comparison": {
        "semantic_k": 10,
        "keyword_k": 10,
        "rerank_k": 6,
        "strict_threshold": 0.52,
        "fallback_threshold": 0.40
    },

    "explanation": {
        "semantic_k": 8,
        "keyword_k": 8,
        "rerank_k": 5,
        "strict_threshold": 0.56,
        "fallback_threshold": 0.43
    },

    "security": {
        "semantic_k": 9,
        "keyword_k": 9,
        "rerank_k": 5,
        "strict_threshold": 0.50,
        "fallback_threshold": 0.38
    }
}


# =========================================================
# LLM CALL
# =========================================================

# =========================================================
# GENERATION CONFIG
# =========================================================

GENERATION_CONFIG = {

    "definition": {

        "temperature": 0.1,

        "num_predict": 100
    },

    "comparison": {

        "temperature": 0.3,

        "num_predict": 160
    },

    "security": {

        "temperature": 0.4,

        "num_predict": 180
    },

    "explanation": {

        "temperature": 0.25,

        "num_predict": 140
    },

    "default": {

        "temperature": 0.2,

        "num_predict": 120
    }
}


# =========================================================
# OLLAMA STREAMING
# =========================================================

def call_ollama_stream(

    prompt,
    query_type="default",
    model="qwen2.5-coder:3b"
):

    # -------------------------------------------------
    # generation settings
    # -------------------------------------------------

    cfg = GENERATION_CONFIG.get(

        query_type,

        GENERATION_CONFIG["default"]
    )

    # -------------------------------------------------
    # retry loop
    # -------------------------------------------------

    response = None

    for attempt in range(3):

        try:

            response = requests.post(

                "http://localhost:11434/api/generate",

                json={

                    "model": model,

                    "prompt": prompt,

                    "stream": True,

                    "options": {

                        "temperature":
                            cfg["temperature"],

                        "num_predict":
                            cfg["num_predict"]
                    }
                },

                stream=True,

                timeout=30
            )

            response.raise_for_status()

            break

        except requests.exceptions.RequestException as e:

            print(
                f"[RETRY "
                f"{attempt + 1}/3] {e}"
            )

            if attempt == 2:

                return (
                    "Error: Could not "
                    "connect to local model."
                )

            time.sleep(1)

    # -------------------------------------------------
    # stream response
    # -------------------------------------------------

    full_text = ""

    for line in response.iter_lines():  # type: ignore

        if not line:
            continue

        try:

            data = json.loads(
                line.decode("utf-8")
            )

        except json.JSONDecodeError:

            continue

        if data.get("done"):

            break

        token = data.get(
            "response",
            ""
        )

        print(
            token,
            end="",
            flush=True
        )

        full_text += token

    print()

    return full_text.strip()

# =========================================================
# HELPERS
# =========================================================

def format_sources(results):

    seen = set()
    sources = []

    for r in results:

        src = (
            f"({r.get('book', 'unknown')}, "
            f"Page {r['page']}, "
            f"{r['heading']})"
        )

        if src not in seen:
            seen.add(src)
            sources.append(src)

    return "\n".join(sources)


def _flatten(items):

    flat = []

    for x in items:

        if isinstance(x, list):
            flat.extend(x)

        else:
            flat.append(x)

    return flat

# =========================================================
# RECIPROCAL RANK FUSION (RRF)
# =========================================================

def reciprocal_rank_fusion(
    semantic_results,
    bm25_results,
    k=60
):
    """
    Merge semantic + BM25 retrieval using RRF.

    Higher ranked chunks receive higher scores.
    """

    scores = {}

    # -------------------------------------------------
    # semantic rankings
    # -------------------------------------------------

    for rank, chunk in enumerate(semantic_results):

        chunk_id = chunk.get("chunk_id")

        if chunk_id not in scores:

            scores[chunk_id] = {
                "score": 0,
                "chunk": chunk
            }

        scores[chunk_id]["score"] += 1 / (k + rank + 1)

        # diagnostic score
        scores[chunk_id]["chunk"]["hybrid_score"] = (
            scores[chunk_id]["score"]
        )

    # -------------------------------------------------
    # bm25 rankings
    # -------------------------------------------------

    for rank, chunk in enumerate(bm25_results):

        chunk_id = chunk.get("chunk_id")

        if chunk_id not in scores:

            scores[chunk_id] = {
                "score": 0,
                "chunk": chunk
            }

        scores[chunk_id]["score"] += 1 / (k + rank + 1)

        # diagnostic score
        scores[chunk_id]["chunk"]["hybrid_score"] = (
            scores[chunk_id]["score"]
        )

    # -------------------------------------------------
    # sort fused results
    # -------------------------------------------------

    fused = sorted(
        scores.values(),
        key=lambda x: x["score"],
        reverse=True
    )

    return [x["chunk"] for x in fused]




# =========================================================
# MAIN RAG PIPELINE
# =========================================================

def answer_query(query, index, chunks, bm25):

    # -----------------------------------------------------
    # QUERY REWRITE
    # -----------------------------------------------------

    rewritten_query = rewrite_query(query)
    
    cached = get_cached_response(query)

    if cached:

        print("[CACHE HIT]")

        return cached

    query_type = classify_query(rewritten_query)

    retrieval_cfg = RETRIEVAL_CONFIG.get(
        query_type,
        RETRIEVAL_CONFIG["definition"])
    
    retrieval_start = time.time()

    # -----------------------------------------------------
    # RETRIEVAL
    # -----------------------------------------------------

    semantic_results = search(
        rewritten_query,
        index,
        chunks,
        top_k=retrieval_cfg["semantic_k"]
    )

    keyword_results = bm25.search(
        rewritten_query,
        top_k=retrieval_cfg["keyword_k"]
    )

    combined_results = reciprocal_rank_fusion(
        semantic_results,
        keyword_results
    )

    combined_results = filter_by_topic(
    rewritten_query,
    combined_results,
    min_overlap=1
    )

    # -----------------------------------------------------
    # ADAPTIVE RERANKING
    # -----------------------------------------------------

    simple_query = (

        len(query.split()) <= 4

        and

        not any(

            k in query.lower()

            for k in [

                "vs",
                "compare",
                "difference",

                "attack",
                "exploit",
                "overflow",
                "injection",

                "privilege escalation",
                "reverse shell",

                "xss",
                "sql injection"
            ]
        )
    )

    # -----------------------------------------------------
    # fast path
    # -----------------------------------------------------

    if simple_query:

        results = combined_results[
            :retrieval_cfg["rerank_k"]
        ]

    # -----------------------------------------------------
    # full rerank path
    # -----------------------------------------------------

    else:

        results = rerank(
            rewritten_query,
            combined_results,
            top_n=retrieval_cfg["rerank_k"]
        )
    # -----------------------------------------------------
    # STRICT FILTER
    # -----------------------------------------------------

    results = filter_context(
        rewritten_query,
        results,
        threshold=retrieval_cfg["strict_threshold"]
    )

    # -----------------------------------------------------
    # WEAK RETRIEVAL RECOVERY
    # -----------------------------------------------------

    if len(results) < 2:

        print("[WARNING] Weak retrieval context")

        fallback = filter_context(
            rewritten_query,
            combined_results,
            threshold=retrieval_cfg["fallback_threshold"]
        )

        fallback = rerank(
            rewritten_query,
            fallback,
            top_n=6
        )

        fallback = [
            r for r in fallback
            if r not in results
        ]

        results.extend(fallback)

    # -----------------------------------------------------
    # FINAL GUARD
    # -----------------------------------------------------

    if not results:

        return {
            "answer": "Not enough information in context.",
            "sources": "",
            "chunks": [],
            "metrics": {
                "relevance_score": 0.0,
                "grounding_score": 0.0,
                "latency": 0
            },
            "llm_judge": {},
            "quality": "low"
        }

    # -----------------------------------------------------
    # DIVERSITY
    # -----------------------------------------------------

    results = diversify_by_book(
        results,
        max_per_book=MAX_PER_BOOK,
        top_k=retrieval_cfg["rerank_k"]
    )
    retrieval_latency = round(time.time() - retrieval_start, 2)
    print(f"[RETRIEVAL LATENCY] {retrieval_latency}s")

    # -----------------------------------------------------
    # CONTEXT COMPRESSION
    # -----------------------------------------------------

    results = compress_context(
        query,
        results,
        max_sentences=3
    )

    # -----------------------------------------------------
    # FINAL CONTEXT ORDERING
    # -----------------------------------------------------

    # At this stage:
    # - RRF already merged retrieval signals
    # - reranker already optimized relevance
    # - filter_context already removed weak chunks
    #
    # Avoid excessive heuristic re-ranking here.
    # Preserve semantic ranking stability.

    results = sorted(

        results,

        key=lambda x: (

            x.get(
                "rerank_score",
                0
            ),

            x.get(
                "hybrid_score",
                0
            )

        ),

        reverse=True
    )

    # -----------------------------------------------------
    # CONTEXT BUDGETING
    # -----------------------------------------------------

    final_results = []
    current_size = 0

    for r in results:

        chunk_size = len(r["content"][:600])

        if current_size + chunk_size > MAX_CONTEXT_CHARS:
            break

        final_results.append(r)

        current_size += chunk_size

    results = final_results

    # -----------------------------------------------------
    # RETRIEVAL DIAGNOSTICS
    # -----------------------------------------------------

    print("\n[RETRIEVAL RESULTS]\n")

    for i, r in enumerate(results, 1):

        print(
            f"{i}. "
            f"[Hybrid: {r.get('hybrid_score', 0):.3f}] "
            f"{r.get('book', 'unknown')} | "
            f"Page {r.get('page')} | "
            f"{r.get('heading', '')}"
            )

    # -----------------------------------------------------
    # CONTEXT BUILDING
    # -----------------------------------------------------

    context_text = "\n\n--------------------\n\n".join([
        (
            f"[SOURCE: {r['book']} | "
            f"PAGE: {r['page']} | "
            f"SECTION: {r['heading']}]\n"
            f"{r['content']}"
        )
        for r in results
    ])

    sources_text = format_sources(results)

    

    # -----------------------------------------------------
    # PROMPT BUILDING
    # -----------------------------------------------------

    prompt = build_prompt(
        query_type=query_type,
        context_text=context_text,
        query=query
    )

    # -----------------------------------------------------
    # GENERATION
    # -----------------------------------------------------

    start = time.time()

    answer = call_ollama_stream(
    prompt,
    query_type=query_type
)

    latency = round(time.time() - start, 2)

    # -----------------------------------------------------
    # MODEL FAILURE
    # -----------------------------------------------------

    if answer.startswith("Error:"):

        return {
            "answer": answer,
            "sources": "",
            "chunks": [],
            "metrics": {
                "latency": latency
            },
            "llm_judge": {},
            "quality": "low"
        }

    # -----------------------------------------------------
    # EVALUATION
    # -----------------------------------------------------

    metrics = evaluate_answer(
        rewritten_query,
        answer,
        results
    )

    metrics["latency"] = latency

    # -----------------------------------------------------
    # LLM JUDGE
    # -----------------------------------------------------

    if ENABLE_LLM_JUDGE:

        try:

            llm_judge = evaluate_with_llm(
                rewritten_query,
                answer,
                results
            )

        except Exception:

            llm_judge = {
                "correctness": 0,
                "grounded": False,
                "hallucination": True,
                "explanation": "Judge failed"
            }

    else:

        llm_judge = {
            "correctness": 0,
            "grounded": False,
            "hallucination": False,
            "explanation": "LLM judge disabled"
        }

    # -----------------------------------------------------
    # QUALITY
    # -----------------------------------------------------

    score = llm_judge.get("correctness", 0)

    if score >= 8:
        quality = "high"

    elif score >= 5:
        quality = "medium"

    else:
        quality = "low"

    # debug info for monitoring and analysis
    debug = {
    "query_type": query_type,
    "retrieval_latency": retrieval_latency,
    "retrieved_count": len(combined_results),
    "final_context_count": len(results),
    "cache_hit": False,

    "retrieved_headings": [
        r.get("heading", "")
        for r in results
    ],

    "retrieved_books": [
        r.get("book", "")
        for r in results
    ]}


    # -----------------------------------------------------
    # RETURN
    # -----------------------------------------------------
    response = {
        "answer": answer,
        "sources": sources_text,
        "chunks": results,
        "metrics": metrics,
        "llm_judge": llm_judge,
        "quality": quality,
        "debug": debug,
    }

    save_cached_response(
        query,
        response
    )


    return response