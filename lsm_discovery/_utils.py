"""Internal helpers: tokenization, frequency counting, validation."""

from __future__ import annotations

import re
from collections.abc import Iterable

# Match word-like sequences including contractions (e.g., "don't", "it's", "i'd").
# We deliberately keep apostrophes inside words rather than splitting them out,
# because contractions are themselves load-bearing function words for LSM.
_WORD_RE = re.compile(r"[a-z]+(?:'[a-z]+)?", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    """Lowercase + extract word-like tokens, preserving contractions.

    >>> tokenize("I don't think it's that simple.")
    ['i', "don't", 'think', "it's", 'that', 'simple']
    """
    return [m.group(0).lower() for m in _WORD_RE.finditer(text)]


def category_frequency(tokens: Iterable[str], category_words: frozenset[str]) -> float:
    """Return the proportion of tokens that fall into the given category.

    Returns 0.0 for an empty token stream — the per-category LSM formula adds a
    small epsilon to the denominator so this is safe.
    """
    tokens_list = list(tokens)
    if not tokens_list:
        return 0.0
    hits = sum(1 for t in tokens_list if t in category_words)
    return hits / len(tokens_list)


def validate_turns(turns: Iterable[str], speaker_label: str = "speaker") -> list[str]:
    """Validate and normalize a list of conversation turns.

    Raises ValueError if turns is empty or contains non-strings.
    """
    turns_list = list(turns)
    if not turns_list:
        raise ValueError(f"{speaker_label} produced no turns; need at least one.")
    for i, turn in enumerate(turns_list):
        if not isinstance(turn, str):
            raise ValueError(
                f"{speaker_label} turn {i} is not a string (got {type(turn).__name__})."
            )
    return turns_list
