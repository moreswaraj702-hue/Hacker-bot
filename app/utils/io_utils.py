import json
import os


# =========================================================
# JSON
# =========================================================

def save_json(data, path):
    """
    Save standard JSON file.
    """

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
            indent=2,
            ensure_ascii=False
        )


def load_json(path):
    """
    Load standard JSON file.
    """

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


# =========================================================
# JSONL
# =========================================================

def save_jsonl(data, path):
    """
    Save JSONL file
    (one JSON object per line).
    """

    os.makedirs(
        os.path.dirname(path),
        exist_ok=True
    )

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        for item in data:

            json.dump(
                item,
                f,
                ensure_ascii=False
            )

            f.write("\n")


def load_jsonl(path):
    """
    Load JSONL file.
    """

    records = []

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            line = line.strip()

            if line:
                records.append(
                    json.loads(line)
                )

    return records