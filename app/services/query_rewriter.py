import re


# =========================================================
# ACRONYM EXPANSION
# =========================================================

ACRONYM_MAP = {

    "tcp": "Transmission Control Protocol",
    "udp": "User Datagram Protocol",
    "tcp/ip": "Transmission Control Protocol Internet Protocol",
    "dns": "Domain Name System",
    "arp": "Address Resolution Protocol",
    "xss": "Cross Site Scripting",
    "ids": "Intrusion Detection System",
    "ips": "Intrusion Prevention System",
    "mitm": "Man In The Middle"
}


# =========================================================
# SECURITY SEMANTIC HINTS
# =========================================================

SECURITY_HINTS = {

    "phishing":
        "social engineering credential theft email fraud",

    "encryption":
        "cryptography ciphertext plaintext decryption",

    "hashing":
        "cryptographic hash digest integrity",

    "sql injection":
        "database query manipulation attack",

    "buffer overflow":
        "memory corruption stack overflow",

    "reverse shell":
        "remote command execution payload"
}

QUERY_EXPANSIONS = {

    "ids vs ips":
        """
        intrusion detection system
        intrusion prevention system
        network monitoring
        packet inspection
        active blocking
        passive detection
        network security architecture
        """,

    "tcp vs udp":
        """
        transmission control protocol
        user datagram protocol
        reliability
        packet delivery
        connection oriented
        connectionless
        networking behavior
        """,

    "tcp/ip":
        """
        internet protocol suite
        networking layers
        packet communication
        internet protocols
        transport layer
        network layer
        """
}


# =========================================================
# QUERY REWRITE
# =========================================================

def rewrite_query(query: str) -> str:
    """
    Rewrite query for stronger retrieval.
    """

    q = query.lower().strip()

    q = re.sub(r"\s+", " ", q)

    expanded_terms = []

    # -------------------------------------------------
    # manual query expansions
    # -------------------------------------------------

    for key, expansion in QUERY_EXPANSIONS.items():

        if key in q:

            expanded_terms.append(expansion)

    # -------------------------------------------------
    # acronym expansion
    # -------------------------------------------------

    for acronym, expansion in ACRONYM_MAP.items():

        pattern = rf"(?<!\w){re.escape(acronym)}(?!\w)"

        if re.search(pattern, q):

            expanded_terms.append(expansion)

    # -------------------------------------------------
    # semantic security enrichment
    # -------------------------------------------------

    for term, hint in SECURITY_HINTS.items():

        if term in q:

            expanded_terms.append(hint)

    # -------------------------------------------------
    # comparison queries
    # -------------------------------------------------

    comparison_patterns = [
        " vs ",
        "difference between",
        "compare",
        "comparison"
    ]

    is_comparison = any(
        p in q
        for p in comparison_patterns
    )

    if is_comparison:

        q = q.replace(" vs ", " versus ")

        expanded_terms.append(
            "differences mechanisms use cases advantages limitations"
        )

    # -------------------------------------------------
    # short queries
    # -------------------------------------------------

    if len(q.split()) <= 3:

        expanded_terms.append(
            "technical definition explanation"
        )

    # -------------------------------------------------
    # final rewritten query
    # -------------------------------------------------

    if expanded_terms:

        q = q + " " + " ".join(expanded_terms)

    return q.strip()