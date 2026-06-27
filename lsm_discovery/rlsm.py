"""Reciprocal Language Style Matching (Müller-Frommeyer, Frommeyer & Kauffeld, 2018).

rLSM captures temporal reciprocity in language style matching. Where classical LSM
averages function-word frequencies across an entire conversation, rLSM scores each
turn against the immediately preceding turn from the other speaker — capturing
turn-by-turn alignment as the conversation unfolds.

This is the metric the authors propose to resolve the apparent contradiction between
Niederhoffer & Pennebaker (2002) (classical LSM does NOT predict interaction quality)
and Ireland et al. (2011) (LSM in EARLY conversation DOES predict relationship
continuation). Their answer: averaged LSM is the wrong unit. Temporal reciprocity is.

PORT NOTES (from the R reference at github.com/LenaMullerFrommeyer/Introducing-rLSM):

The R algorithm operates on a data frame where each row is one TURN by one speaker,
and turns alternate between speakers A and B. For each row, it computes a per-category
similarity to the NEXT row (i.e., how much the next speaker matched THIS speaker),
with three special cases:

  1. If both this turn AND next turn have ZERO usage of the category → score is NA
     (excluded from averaging — reflects the position that "neither used it" is not
     a meaningful match signal at the turn level, in contrast to classical LSM which
     scores it ~1.0 via epsilon-domination).

  2. If THIS turn has zero but NEXT turn has >0 → score is NA (match cannot be
     assessed; the speaker had no token for the next speaker to match).

  3. If THIS turn has >0 → score is the standard 1 - |a - b| / (a + b + 0.0001).

Final conversation-level rLSM = mean across all per-turn-pair, per-category scores
(excluding NaN). This handles uneven occupancy across categories naturally.

This is a faithful Python port of the R script; identical inputs should produce
identical outputs to four decimal places. See tests/test_rlsm.py for validation
against hand-computed examples.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from typing import NamedTuple

from lsm_discovery._utils import category_frequency, tokenize, validate_turns
from lsm_discovery.function_words import CATEGORIES, FunctionWordCategory

EPSILON = 0.0001


class _Turn(NamedTuple):
    """One turn by one speaker, with per-category frequencies pre-computed."""

    speaker: str  # "a" or "b"
    text: str
    category_frequencies: dict[str, float]


def _interleave_turns(
    speaker_a_turns: list[str],
    speaker_b_turns: list[str],
    a_first: bool = True,
) -> list[tuple[str, str]]:
    """Interleave two speakers' turns into ordered (speaker_label, text) pairs.

    rLSM operates on the ordered conversation; this helper converts two parallel
    lists into the actual interleaved sequence the R algorithm needs.

    >>> _interleave_turns(["a1", "a2"], ["b1", "b2"])
    [('a', 'a1'), ('b', 'b1'), ('a', 'a2'), ('b', 'b2')]

    >>> _interleave_turns(["a1"], ["b1", "b2"])
    [('a', 'a1'), ('b', 'b1'), ('b', 'b2')]
    """
    out: list[tuple[str, str]] = []
    a_remaining = list(speaker_a_turns)
    b_remaining = list(speaker_b_turns)
    a_idx = b_idx = 0

    while a_idx < len(a_remaining) or b_idx < len(b_remaining):
        if a_first:
            if a_idx < len(a_remaining):
                out.append(("a", a_remaining[a_idx]))
                a_idx += 1
            if b_idx < len(b_remaining):
                out.append(("b", b_remaining[b_idx]))
                b_idx += 1
        else:
            if b_idx < len(b_remaining):
                out.append(("b", b_remaining[b_idx]))
                b_idx += 1
            if a_idx < len(a_remaining):
                out.append(("a", a_remaining[a_idx]))
                a_idx += 1
    return out


def _per_pair_per_category_rlsm(
    freq_current: float,
    freq_next: float,
    epsilon: float = EPSILON,
) -> float | None:
    """Per-(turn-pair, category) rLSM, with R's missing-value handling.

    Returns None (=> NaN, excluded from averaging) if:
      - both current and next have zero usage of the category, OR
      - current has zero but next has >0 (cannot assess match)

    Returns the standard 1 − |a − b| / (a + b + epsilon) otherwise.

    >>> _per_pair_per_category_rlsm(0.05, 0.05)
    1.0
    >>> _per_pair_per_category_rlsm(0.0, 0.0) is None
    True
    >>> _per_pair_per_category_rlsm(0.0, 0.05) is None
    True
    >>> _per_pair_per_category_rlsm(0.10, 0.05) > 0.0
    True
    """
    if freq_current == 0.0 and freq_next == 0.0:
        return None
    if freq_current == 0.0 and freq_next > 0.0:
        return None
    return 1.0 - abs(freq_current - freq_next) / (freq_current + freq_next + epsilon)


def rlsm(
    speaker_a_turns: Iterable[str],
    speaker_b_turns: Iterable[str],
    categories: tuple[FunctionWordCategory, ...] = CATEGORIES,
    a_first: bool = True,
) -> float:
    """Compute reciprocal LSM (rLSM) between two speakers.

    Args:
        speaker_a_turns: Iterable of strings, each a turn by speaker A. Order matters.
        speaker_b_turns: Same for speaker B. Order matters.
        categories: Tuple of FunctionWordCategory to use.
        a_first: If True (default), speaker A speaks first. If False, B speaks first.

    Returns:
        A single rLSM score in [0, 1]. Returns 0.0 for conversations too short to
        score (need at least 2 turns total).

    Raises:
        ValueError: if either speaker has no turns.

    Example:
        >>> a = ["I think we should pick the Tuesday slot."]
        >>> b = ["Tuesday works for me too."]
        >>> 0.0 <= rlsm(a, b) <= 1.0
        True
    """
    a_turns = validate_turns(speaker_a_turns, "speaker_a_turns")
    b_turns = validate_turns(speaker_b_turns, "speaker_b_turns")

    interleaved = _interleave_turns(a_turns, b_turns, a_first=a_first)

    # Need at least two turns total to have any pair
    if len(interleaved) < 2:
        return 0.0

    # Pre-compute per-category frequencies for each turn (keeping the speaker
    # label so we can restrict scoring to genuine cross-speaker reciprocity).
    speakers: list[str] = []
    turn_freqs: list[dict[str, float]] = []
    for speaker, text in interleaved:
        tokens = tokenize(text)
        freqs = {cat.name: category_frequency(tokens, cat.words) for cat in categories}
        speakers.append(speaker)
        turn_freqs.append(freqs)

    # For each consecutive turn-pair, for each category, compute per-pair rLSM
    # and accumulate (skipping NaN per the R algorithm's missing-value rules).
    scores: list[float] = []
    for i in range(len(turn_freqs) - 1):
        # rLSM measures how the *other* speaker matched the preceding turn. When
        # turn counts are uneven the interleaving can leave consecutive turns by
        # the same speaker; those are not reciprocity and must not be scored.
        if speakers[i] == speakers[i + 1]:
            continue
        current_freqs = turn_freqs[i]
        next_freqs = turn_freqs[i + 1]
        for cat in categories:
            score = _per_pair_per_category_rlsm(
                current_freqs[cat.name],
                next_freqs[cat.name],
            )
            if score is not None:
                scores.append(score)

    if not scores:
        # Every category was masked out (no turn-pair had any function-word
        # occupancy on the current side). Return 0.0 as the conservative default.
        return 0.0

    mean_score = sum(scores) / len(scores)
    # Floating-point safety
    if math.isnan(mean_score):
        return 0.0
    return mean_score
