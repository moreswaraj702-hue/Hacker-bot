def build_prompt(query_type, context_text, query):

    # =========================================================
    # BASE RULES
    # =========================================================

    base_rules = """

You are a retrieval-grounded cybersecurity assistant.

RULES:

1. Use retrieved context as the primary source.

2. Never invent technical facts.

3. If context is insufficient:
   say:
   "Not enough information in retrieved context."

   Then provide ONLY a short high-level explanation.

4. Focus ONLY on the exact concept asked.

5. Ignore unrelated or noisy retrieved text.

6. Rewrite fragmented retrieval text into clean technical language.

7. Keep answers concise, technical, and grounded.

8. Avoid generic filler explanations.

9. Do not mention retrieval systems or context processing.

10. Prefer direct technical definitions over broad discussion.

"""

    # =========================================================
    # QUERY DETECTION
    # =========================================================

    query_lower = query.lower()

    comparison_keywords = [
        " vs ",
        "difference between",
        "compare",
        "comparison"
    ]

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

    is_comparison = any(
        k in query_lower
        for k in comparison_keywords
    )

    is_security = any(
        k in query_lower
        for k in security_keywords
    )

    # =========================================================
    # RESPONSE FORMAT
    # =========================================================

    # ---------------------------------------------------------
    # comparison queries
    # ---------------------------------------------------------

    if is_comparison:

        format_block = """

Comparison Overview:
(concise high-level comparison)

Critical Differences:

| Feature | Concept 1 | Concept 2 |
|---|---|---|
| Primary Purpose | | |
| Architecture | | |
| Connection Behavior | | |
| Detection Capability | | |
| Prevention Capability | | |
| Reliability | | |
| Speed | | |
| Security Impact | | |
| Common Use Cases | | |

Rules:
- emphasize operational differences clearly
- avoid repeating identical wording
- focus on behavior and functionality
- keep comparison concise and technical

"""

    # ---------------------------------------------------------
    # security queries
    # ---------------------------------------------------------

    elif query_type == "security" or is_security:

        format_block = """

Definition:
(clear technical definition)

Mechanism:
(how the attack or vulnerability works technically)

Exploitation Flow:
(step-by-step attack process)

Impact:
(security consequences or risks)

Example:
(real-world example if relevant)

Rules:
- explain technical behavior clearly
- focus on attack mechanics
- avoid broad cybersecurity discussion
- keep explanation grounded in retrieved context

"""

    # ---------------------------------------------------------
    # definition queries
    # ---------------------------------------------------------

    elif query_type == "definition":

        format_block = """

Definition:
(clear technical definition)

Explanation:
(concise technical explanation)

"""

    # ---------------------------------------------------------
    # explanation queries
    # ---------------------------------------------------------

    elif query_type == "explanation":

        format_block = """

Explanation:
(step-by-step technical explanation)

Mechanism:
(how it works technically)

Example:
(real-world example if relevant)

"""

    # ---------------------------------------------------------
    # default
    # ---------------------------------------------------------

    else:

        format_block = """

Explanation:

"""

    # =========================================================
    # FINAL PROMPT
    # =========================================================

    return f"""

You are a networking and cybersecurity expert.

Context:
{context_text}

Question:
{query}

Instructions:
{base_rules}

Response Format:
{format_block}

Answer:

"""