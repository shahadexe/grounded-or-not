import re

from .text import quantities, terms

ABBREVIATION = re.compile(r"\b(?:e\.g\.|i\.e\.|etc\.|mr\.|mrs\.|dr\.|vs\.)", re.I)
PLEASANTRIES = {"happy to help", "thanks", "thank you", "you're welcome", "hello"}


def sentences(text: str, keep_end: bool = False) -> list[str]:
    # Mask periods without changing offsets, so quotes use the original text.
    masked = ABBREVIATION.sub(lambda m: m[0].replace(".", "_"), text)
    chunks = []
    start = 0
    for boundary in re.finditer(r"[.!?]+(?=\s|$)|\n+", masked):
        end = boundary.end() if keep_end else boundary.start()
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start = boundary.end()
    if text[start:].strip():
        chunks.append(text[start:].strip())
    return chunks


def clauses(sentence: str) -> list[str]:
    pieces = []
    for part in re.split(r"\s*;\s*|,?\s+but\s+", sentence, flags=re.I):
        halves = re.split(r",\s+and\s+", part, flags=re.I)
        current = halves[0]
        for next_half in halves[1:]:
            if all(len(terms(half)) + len(quantities(half)) >= 3 for half in (current, next_half)):
                pieces.append(current.strip())
                current = next_half
            else:
                current += ", and " + next_half
        if current.strip():
            pieces.append(current.strip())
    return pieces


def split_claims(answer: str) -> list[str]:
    return [claim for sentence in sentences(answer) for claim in clauses(sentence)]
