"""Top-level public API: ``score()`` returns an interpretable LSMResult."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

from lsm_discovery.classical import classical_lsm
from lsm_discovery.function_words import CATEGORIES, FunctionWordCategory
from lsm_discovery.rlsm import rlsm
from lsm_discovery.sblsm import sblsm

Method = Literal["classical", "rlsm", "sblsm"]


@dataclass(frozen=True)
class LSMResult:
    """The result of scoring a conversation for style matching.

    Attributes:
        score: The LSM score in [0, 1].
        method: Which method produced the score.
        confidence_interval: A (low, high) tuple. Currently a placeholder until
            we have empirical bootstrap CIs from the Persuasion For Good replication.
        interpretation: A human-readable sentence about what this score means
            relative to the corpus distribution. Empty until replication is run.
    """

    score: float
    method: Method
    confidence_interval: tuple[float, float] | None = None
    interpretation: str = ""


def score(
    speaker_a_turns: Iterable[str],
    speaker_b_turns: Iterable[str],
    method: Method = "rlsm",
    categories: tuple[FunctionWordCategory, ...] = CATEGORIES,
) -> LSMResult:
    """Score a two-party conversation for language style matching.

    Args:
        speaker_a_turns: Iterable of strings, each a turn by speaker A.
        speaker_b_turns: Same for speaker B.
        method: One of "classical", "rlsm", "sblsm". Defaults to "rlsm" — the
            currently-recommended methodology from Müller-Frommeyer et al. (2018).
        categories: Override the default function-word categories.

    Returns:
        An LSMResult with the score, method, and (eventually) interpretation.

    Example:
        >>> r = score(["Hi there!"], ["Hi! How are you?"], method="classical")
        >>> 0.0 <= r.score <= 1.0
        True
    """
    if method == "classical":
        s = classical_lsm(speaker_a_turns, speaker_b_turns, categories=categories)
    elif method == "rlsm":
        s = rlsm(speaker_a_turns, speaker_b_turns, categories=categories)
    elif method == "sblsm":
        s = sblsm(speaker_a_turns, speaker_b_turns, categories=categories)
    else:
        raise ValueError(f"Unknown method {method!r}. Choose one of classical, rlsm, sblsm.")

    return LSMResult(score=s, method=method)
