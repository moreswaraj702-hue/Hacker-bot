def classify_query(query: str) -> str:

    q = query.lower()

    # -------------------------------------------------
    # comparison queries
    # -------------------------------------------------

    comparison_keywords = [

        " vs ",
        "difference between",
        "compare",
        "comparison"
    ]

    if any(
        k in q
        for k in comparison_keywords
    ):

        return "comparison"

    # -------------------------------------------------
    # security queries
    # -------------------------------------------------

    security_keywords = [

        "attack",
        "exploit",
        "payload",
        "overflow",
        "injection",
        "xss",
        "phishing",
        "privilege escalation",
        "reverse shell",
        "buffer overflow",
        "sql injection"
    ]

    if any(
        k in q
        for k in security_keywords
    ):

        return "security"

    # -------------------------------------------------
    # explanation queries
    # -------------------------------------------------

    explanation_keywords = [

        "how",
        "why",
        "explain",
        "workflow",
        "process"
    ]

    if any(
        k in q
        for k in explanation_keywords
    ):

        return "explanation"

    # -------------------------------------------------
    # default
    # -------------------------------------------------

    return "definition"