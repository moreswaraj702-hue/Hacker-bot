import json
from statistics import mean


def safe_mean(values):
    """
    Return mean safely.
    """
    return mean(values) if values else 0


def summarize(path="data/eval/results.json"):

    # -------------------------------------------------
    # LOAD RESULTS
    # -------------------------------------------------

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not data:
        print("No evaluation data found.")
        return

    # -------------------------------------------------
    # COLLECT METRICS
    # -------------------------------------------------

    relevance = [
        d.get("metrics", {}).get("relevance_score", 0)
        for d in data
    ]

    grounding = [
        d.get("metrics", {}).get("grounding_score", 0)
        for d in data
    ]

    latency = [
        d.get("metrics", {}).get("latency", 0)
        for d in data
    ]

    correctness = [
        d.get("llm_judge", {}).get("correctness", 0)
        for d in data
    ]

    # -------------------------------------------------
    # COUNTS
    # -------------------------------------------------

    total = len(data)

    good_answers = sum(
        1 for d in data
        if d.get("llm_judge", {}).get("correctness", 0) >= 6
    )

    failed_evals = sum(
        1 for d in data
        if not d.get("llm_judge")
    )

    # -------------------------------------------------
    # SUMMARY
    # -------------------------------------------------

    print("\n===== EVALUATION SUMMARY =====")

    print(f"Total Queries:      {total}")

    print("\n--- Retrieval Quality ---")

    print(f"Avg Relevance:      {safe_mean(relevance):.2f}")

    print(f"Avg Grounding:      {safe_mean(grounding):.2f}")

    print("\n--- LLM Quality ---")

    print(f"Avg Correctness:    {safe_mean(correctness):.2f}")

    print(f"Good Answers:       {good_answers}/{total} "
          f"({(good_answers / total) * 100:.1f}%)")

    print(f"Failed Evaluations: {failed_evals}")

    print("\n--- System ---")

    print(f"Avg Latency:        {safe_mean(latency):.2f}s")

    # -------------------------------------------------
    # WORST CASES
    # -------------------------------------------------

    print("\n===== WORST CASES =====")

    sorted_data = sorted(
        data,
        key=lambda x: x.get(
            "llm_judge",
            {}
        ).get("correctness", 0)
    )

    for d in sorted_data[:3]:

        print("\n---")

        print(f"Query:        {d.get('query', 'N/A')}")

        print(
            f"Correctness:  "
            f"{d.get('llm_judge', {}).get('correctness', 0)}"
        )

        print(
            f"Grounding:    "
            f"{d.get('metrics', {}).get('grounding_score', 0):.2f}"
        )

        print(
            f"Latency:      "
            f"{d.get('metrics', {}).get('latency', 0):.2f}s"
        )


if __name__ == "__main__":
    summarize()