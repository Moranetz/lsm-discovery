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
    text = text.replace("\u2019", "'")  # phones and transcripts write don\u2019t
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

    Raises ValueError if turns is empty, is a bare string, or contains non-strings.
    """
    if isinstance(turns, str):
        raise ValueError(f"{speaker_label} is one string. Pass a list of turns, such as [\"Hi there\"].")
    turns_list = list(turns)
    if not turns_list:
        raise ValueError(f"{speaker_label} produced no turns; need at least one.")
    for i, turn in enumerate(turns_list):
        if not isinstance(turn, str):
            raise ValueError(
                f"{speaker_label} turn {i} is not a string (got {type(turn).__name__})."
            )
    return turns_list


def require_function_words(turns: list[str], vocabulary: frozenset[str]) -> None:
    """Refuse a conversation where nobody uses any of the words being compared.

    Both speakers would sit at 0% in every category, which classical LSM scores as a perfect match.
    One speaker using none is a real mismatch and still gets a score.
    """
    if not any(token in vocabulary for turn in turns for token in tokenize(turn)):
        raise ValueError(
            "Neither speaker uses any of the words this compares, so there is nothing to score. "
            "The built-in lists are English."
        )
