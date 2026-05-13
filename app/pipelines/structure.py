import re  # regex for pattern matching

def classify_block(text):
    """
    Assign semantic label to a text block.
    """

    text = text.strip()

    # ---- Rule 1: Chapter titles like "1. Network Basics"
    if re.match(r'^\d+\.\s+[A-Z]', text):
        return "Title"

    # ---- Rule 2: Ends with question mark → likely heading
    # Example: "What is a White Hat Hacker?"
    if text.endswith("?"):
        return "Heading"

    # ---- Rule 3: Title Case (Most Words Capitalized)
    # Example: "Our Actions and Activities in Ukraine"
    words = text.split()
    capitalized_ratio = sum(1 for w in words if w[0].isupper()) / max(len(words), 1)

    if capitalized_ratio > 0.6 and len(words) < 12:
        return "Heading"

    # ---- Rule 4: ALL CAPS → heading
    if text.isupper() and len(words) < 10:
        return "Heading"

    # ---- Rule 5: Bullet points
    if re.match(r'^[-•*]', text):
        return "ListItem"

    # ---- Rule 6: Short text fallback
    if len(words) <= 4:
        return "Heading"

    return "NarrativeText"

def is_noise(text):
    """
    Detect useless / low-value text blocks.
    """

    text_lower = text.lower().strip()

    words = text.split()

    # -------------------------------------------------
    # EMPTY / VERY SHORT
    # -------------------------------------------------

    if len(words) < 3:
        return True

    # -------------------------------------------------
    # COPYRIGHT / PUBLISHER
    # -------------------------------------------------

    noise_patterns = [

        "copyright",
        "all rights reserved",
        "no part of this book",
        "library of congress",
        "publisher",
        "published by",
        "isbn",
        "printed in",
        "cover design",
        "proofreader",
        "copyeditor",
        "typeset by",
        "compositor",
        "indexer",
        "trademark",
        "production editor",
        "developmental editor",
        "technical reviewer",
        "distributed by",
        "published simultaneously",
        "permissions department",
        "no starch press",
    ]

    for pattern in noise_patterns:

        if pattern in text_lower:
            return True

    # -------------------------------------------------
    # URL / EMAIL HEAVY
    # -------------------------------------------------

    if text_lower.count("http") > 1:
        return True

    if text_lower.count("@") > 1:
        return True

    # -------------------------------------------------
    # OCR GARBAGE
    # -------------------------------------------------

    if re.search(r"[\[\]\$\@\#]{2,}", text):
        return True

    if re.search(r"[A-Za-z0-9]{1,2}\$[A-Za-z0-9]{1,2}", text):
        return True

    # -------------------------------------------------
    # TOO MANY SYMBOLS
    # -------------------------------------------------

    symbol_ratio = sum(
        1 for c in text
        if not c.isalnum() and not c.isspace()
    ) / max(len(text), 1)

    if symbol_ratio > 0.35:
        return True

    # -------------------------------------------------
    # PAGE NUMBER FRAGMENTS
    # -------------------------------------------------

    if re.fullmatch(r"\d+", text.strip()):
        return True

    # -------------------------------------------------
    # BROKEN FRAGMENTS
    # -------------------------------------------------

    if len(words) < 6 and text.endswith("."):
        return True

    # -------------------------------------------------
    # TOO MANY SINGLE LETTER TOKENS
    # -------------------------------------------------

    single_char_ratio = sum(
        1 for w in words
        if len(w) == 1
    ) / max(len(words), 1)

    if single_char_ratio > 0.4:
        return True

    return False

def is_toc_line(text):
    """
    Detect TOC patterns even when merged into one block.
    """

    # ---- pattern 1: "1. Title 13"
    if re.search(r'\d+\.\s+[A-Za-z].*\d+', text):
        return True

    # ---- pattern 2: "a. Something 14 b. Something 15"
    if re.search(r'[a-z]\.\s+[A-Za-z].*\d+', text):
        return True

    # ---- pattern 3: roman numerals "i. Prelude 10"
    if re.search(r'\b[i,v,x]+\.\s+[A-Za-z].*\d+', text):
        return True

    return False

def is_corrupted(text):

    text = text.strip()

    # too many weird chars
    weird = sum(
        1 for c in text
        if not c.isalnum()
        and c not in " .,!?():;/%-_"
    )

    ratio = weird / max(len(text), 1)

    if ratio > 0.15:
        return True

    # OCR uppercase corruption
    if re.search(r'[A-Z]{3,}[\\$&@#]{1,}', text):
        return True

    # broken encoded text
    if "â" in text or "�" in text:
        return True

    # random OCR garbage
    if re.search(r'\([A-Z0-9$&\\]{6,}', text):
        return True

    return False


def structure_data(cleaned_data):
    """
    Convert cleaned blocks into structured semantic data.
    Also removes Table of Contents section properly.
    """

    structured = []  # final structured dataset

    in_toc_section = False  # flag to track if we are inside TOC

    # ---- Loop through each page
    for page in cleaned_data:
        page_number = page['page']

        # ---- Loop through each block
        for block in page['text_blocks']:
            text = block['text']
            bbox = block['bbox']

            # ---- Skip empty text
            if not text:
                continue

            # ---- Detect start of TOC
            if text.lower() == "table of contents":
                in_toc_section = True
                continue  # skip the TOC heading itself

            # ---- If inside TOC → skip everything until real content starts
            if in_toc_section:

                # exit TOC only when real paragraph appears
                if not is_toc_line(text) and len(text.split()) > 8:
                    in_toc_section = False
                else:
                    continue  # still inside TOC → skip

            # ---- Remove TOC-like lines (extra safety)
            if is_toc_line(text):
                continue

            # ---- Remove noise (copyright, fragments)
            if is_noise(text):
                continue

            # ---- Remove corrupted text
            if is_corrupted(text):
                continue

            # ---- Classify block
            block_type = classify_block(text)

            # ---- Append structured record
            structured.append({
                'type': block_type,
                'text': text,
                'page': page_number,
                'bbox': bbox,
                'book': page.get("book", "unknown")
            })

    return structured