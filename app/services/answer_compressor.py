import re


def compress_answer(text: str) -> str:

    # remove excessive blank lines
    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text
    )

    # remove repeated bullets
    lines = []

    seen = set()

    for line in text.splitlines():

        normalized = line.strip().lower()

        if normalized in seen:
            continue

        seen.add(normalized)

        lines.append(line)

    text = "\n".join(lines)

    # trim whitespace
    return text.strip()
