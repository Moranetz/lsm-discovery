"""Classical Language Style Matching, with the formula from Ireland et al. (2011).

Niederhoffer & Pennebaker (2002) introduced the idea of linguistic style matching.

Per-category formula:
    LSM_c = 1 − |freq_a − freq_b| / (freq_a + freq_b + 0.0001)

Conversation-level LSM = mean across all 9 function-word categories.

The +0.0001 epsilon prevents divide-by-zero when neither speaker uses any words
in the category. It is from Ireland et al. (2011).

Note that this metric averages out temporal dynamics; if you want a measure that
captures turn-by-turn reciprocal adaptation, use ``lsm_discovery.rlsm`` instead.
"""

from __future__ import annotations

from collections.abc import Iterable

from lsm_discovery._utils import (
    category_frequency,
    require_function_words,
    tokenize,
    validate_turns,
)
from lsm_discovery.function_words import CATEGORIES, FunctionWordCategory

EPSILON = 0.0001  # From Ireland et al. (2011), prevents div-by-zero


def per_category_lsm(
    freq_a: float,
    freq_b: float,
    epsilon: float = EPSILON,
) -> float:
    """Per-category LSM: 1 − |a − b| / (a + b + epsilon).

    >>> per_category_lsm(0.05, 0.05)
    1.0
    >>> per_category_lsm(0.10, 0.00)  # doctest: +ELLIPSIS
    0.000999...
    """
    return 1.0 - abs(freq_a - freq_b) / (freq_a + freq_b + epsilon)


def classical_lsm(
    speaker_a_turns: Iterable[str],
    speaker_b_turns: Iterable[str],
    categories: tuple[FunctionWordCategory, ...] = CATEGORIES,
) -> float:
    """Compute classical conversation-level LSM between two speakers.

    Args:
        speaker_a_turns: Iterable of strings, each one a turn (utterance) by speaker A.
        speaker_b_turns: Same for speaker B.
        categories: Tuple of FunctionWordCategory to use. Defaults to the 9 LIWC-style
            categories from Ireland et al. (2011). Pass your own to use a
            different lexicon (e.g., LIWC if you have a license).

    Returns:
        A single LSM score in [0, 1]. Higher means more matched style.

    Raises:
        ValueError: if either speaker has no turns, or neither uses any of the words compared.

    Example:
        >>> a = ["I think we should pick the Tuesday slot."]
        >>> b = ["Tuesday works for me too."]
        >>> 0.0 <= classical_lsm(a, b) <= 1.0
        True
    """
    a_turns = validate_turns(speaker_a_turns, "speaker_a_turns")
    b_turns = validate_turns(speaker_b_turns, "speaker_b_turns")
    vocabulary = frozenset().union(*(cat.words for cat in categories))
    require_function_words(a_turns + b_turns, vocabulary)

    a_tokens = [t for turn in a_turns for t in tokenize(turn)]
    b_tokens = [t for turn in b_turns for t in tokenize(turn)]

    per_category_scores = [
        per_category_lsm(
            category_frequency(a_tokens, cat.words),
            category_frequency(b_tokens, cat.words),
        )
        for cat in categories
    ]
    return sum(per_category_scores) / len(per_category_scores)
