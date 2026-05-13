import re


# =========================================================
# NORMAL TEXT CLEANING
# =========================================================
def clean_block(text: str) -> str:
    """
    Clean text block with precision.
    """

    text = text.strip()

    # ---- remove broken unicode artifacts
    text = re.sub(r'[^\x20-\x7E]+', ' ', text)

    # ---- Remove page markers like "1 | P a g e"
    text = re.sub(r'\d+\s*\|\s*P\s*a\s*g\s*e', '', text)

    
    # ---- Remove version info
    text = re.sub(r'Version\s*\d+\.\d+', '', text)

    # ---- Remove copyright lines
    text = re.sub(r'All rights reserved.*', '', text, flags=re.IGNORECASE)

    # ---- Remove trailing page numbers ONLY if standalone
    # avoids removing meaningful numbers inside text
    text = re.sub(r'(?<=\D)\s+\d{1,3}$', '', text)

    # ---- Fix spaced letters: "P a g e" → "Page"
    text = re.sub(
        r'(\b\w\s){2,}\w\b',
        lambda m: m.group(0).replace(" ", ""),
        text
    )

    # ---- Normalize whitespace
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


# =========================================================
# OCR TEXT CLEANING
# =========================================================
def clean_ocr_text(text: str) -> str:
    """
    Clean noisy OCR output while preserving technical content.
    """

    # -------------------------------------------------
    # NORMALIZE WHITESPACE
    # -------------------------------------------------

    text = re.sub(r'\s+', ' ', text)

        # ---- fix broken OCR spacing
    text = re.sub(
        r'(?<=\b[A-Za-z])\s(?=[A-Za-z]\b)',
        '',
        text
    )

    # -------------------------------------------------
    # FIX HYPHENATED WORDS
    # -------------------------------------------------

    text = re.sub(r'-\s+', '', text)

    # -------------------------------------------------
    # REMOVE REPEATED SYMBOLS
    # -------------------------------------------------

    text = re.sub(r'[._\-]{2,}', ' ', text)

    # -------------------------------------------------
    # FIX PUNCTUATION SPACING
    # -------------------------------------------------

    text = re.sub(r'\s+([.,!?])', r'\1', text)

    # -------------------------------------------------
    # REMOVE BROKEN OCR GARBAGE
    # -------------------------------------------------

    text = re.sub(
        r'[\[\]\$\@\#]{2,}',
        ' ',
        text
    )

    # -------------------------------------------------
    # REMOVE CORRUPTED ENCODING FRAGMENTS
    # -------------------------------------------------

    text = re.sub(
        r'[^\x20-\x7E]+',
        ' ',
        text
    )

    # -------------------------------------------------
    # REMOVE EXCESSIVE SYMBOL LINES
    # -------------------------------------------------

    symbol_ratio = sum(
        1 for c in text
        if not c.isalnum() and not c.isspace()
    ) / max(len(text), 1)

    if symbol_ratio > 0.35:
        return ""

    # -------------------------------------------------
    # REMOVE VERY SHORT GARBAGE
    # -------------------------------------------------

    if len(text.split()) < 4:
        return ""

    # -------------------------------------------------
    # REMOVE PAGE NUMBER FRAGMENTS
    # -------------------------------------------------

    if re.fullmatch(r"\d+", text.strip()):
        return ""

    # -------------------------------------------------
    # FINAL NORMALIZATION
    # -------------------------------------------------

    text = re.sub(r'\s+', ' ', text).strip()

    return text


# =========================================================
# MAIN CLEANING PIPELINE
# =========================================================
def clean_data(raw_data: list) -> list:
    """
    Clean entire dataset while preserving structure.
    Handles both normal text + OCR text.
    """

    cleaned_pages = []

    for page in raw_data:
        new_blocks = []

        for block in page["text_blocks"]:

            text = block["text"]

            # ---- OCR detection (bbox = None)
            if block["bbox"] is None:
                cleaned_text = clean_ocr_text(text)

            else:
                cleaned_text = clean_block(text)

            # ---- skip empty or noise
            if cleaned_text:
                new_blocks.append({
                    "bbox": block["bbox"],
                    "text": cleaned_text
                })

        cleaned_pages.append({
        "page": page["page"],
        "text_blocks": new_blocks,
        "images": page["images"],
        "book": page.get("book", "unknown")  # ✅ FIX
        })
    return cleaned_pages