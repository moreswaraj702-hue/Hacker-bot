# =========================================================
# IMPORTS
# =========================================================

import fitz
import json
import os
import shutil

import pytesseract


# =========================================================
# TESSERACT DETECTION
# =========================================================

tesseract_path = shutil.which(
    "tesseract"
)

if tesseract_path:

    pytesseract.pytesseract.tesseract_cmd = (
        tesseract_path
    )


# =========================================================
# OCR AVAILABILITY
# =========================================================

try:

    pytesseract.get_tesseract_version()

    OCR_AVAILABLE = True

except Exception:

    OCR_AVAILABLE = False


# =========================================================
# OCR FUNCTION
# =========================================================

def extract_with_ocr(page):

    if not OCR_AVAILABLE:

        return ""

    try:

        print(
            f"[OCR] running on "
            f"page {page.number + 1}"
        )

        import numpy as np

        from PIL import Image

        # -------------------------------------------------
        # render page
        # -------------------------------------------------

        pix = page.get_pixmap(
            matrix=fitz.Matrix(1.5, 1.5)
        )

        # -------------------------------------------------
        # skip huge pages
        # -------------------------------------------------

        if (
            pix.width * pix.height
            > 5_000_000
        ):

            print(
                f"[OCR] skipped large "
                f"page {page.number + 1}"
            )

            return ""

        # -------------------------------------------------
        # convert image
        # -------------------------------------------------

        img = Image.fromarray(

            np.frombuffer(
                pix.samples,
                dtype=np.uint8
            ).reshape(
                pix.height,
                pix.width,
                -1
            )

        ).convert("L")

        # -------------------------------------------------
        # OCR extraction
        # -------------------------------------------------

        text = pytesseract.image_to_string(

            img,

            timeout=5,

            config=(
                "--oem 3 "
                "--psm 6"
            )
        )

        return text.strip()

    except RuntimeError:

        print(
            f"[OCR] timeout on "
            f"page {page.number + 1}"
        )

        return ""

    except Exception:

        print(
            f"[OCR] failed on "
            f"page {page.number + 1}"
        )

        return ""


# =========================================================
# MAIN PDF EXTRACTION
# =========================================================

def extract_pdf(pdf_path):

    doc = fitz.open(pdf_path)

    pages_data = []

    for page_num in range(len(doc)):

        page = doc[page_num]

        page_dict = {

            "page": page_num + 1,

            "text_blocks": [],

            "images": []
        }

        # -------------------------------------------------
        # TEXT EXTRACTION
        # -------------------------------------------------

        blocks = page.get_text("blocks")

        blocks = sorted(
            blocks,
            key=lambda b: (b[1], b[0])
        )

        texts = []

        for block in blocks:

            text = block[4].strip()

            if not text:
                continue

            texts.append(text)

            page_dict["text_blocks"].append({

                "bbox": block[:4],

                "text": text
            })

        page_text = " ".join(texts)

        word_count = len(
            page_text.split()
        )

        # -------------------------------------------------
        # OCR FALLBACK
        # -------------------------------------------------

        if (
            OCR_AVAILABLE
            and word_count < 20
            and len(texts) < 3
        ):

            ocr_text = extract_with_ocr(
                page
            )

            # only keep useful OCR
            if (

                ocr_text

                and

                len(
                    ocr_text.split()
                ) > word_count
            ):

                page_dict["text_blocks"].append({

                    "bbox": None,

                    "text": ocr_text
                })

        # -------------------------------------------------
        # IMAGE METADATA
        # -------------------------------------------------

        for img in page.get_images(
            full=True
        ):

            page_dict["images"].append({

                "xref": img[0],

                "ext": img[1]
            })

        pages_data.append(
            page_dict
        )

    doc.close()

    return pages_data


# =========================================================
# SAVE FUNCTION
# =========================================================

def save_data_as_json(
    data,
    path="data/raw/text/output.json"
):

    os.makedirs(
        os.path.dirname(path),
        exist_ok=True
    )

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    pdf_path = (
        "data/external/books/"
        "Network Basics for Hacker.pdf"
    )

    data = extract_pdf(
        pdf_path
    )

    save_data_as_json(data)

    print(
        f"[INFO] Extracted "
        f"{len(data)} pages"
    )

    print(
        data[0]["text_blocks"][:3]
    )