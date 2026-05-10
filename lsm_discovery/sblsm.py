"""Sentence-by-sentence Language Style Matching (Arnet, Scherer & von Wangenheim, 2024).

sbLSM is a refinement of LSM that operates on sentence boundaries rather than turn
boundaries. The motivation is that turns can be long and heterogeneous; matching at
the sentence level captures finer-grained reciprocal adaptation.

REFERENCE PAPER:
    Arnet, S., Scherer, A., & von Wangenheim, F. (2024). Reading Between the Lines:
    A Refined Methodology for Measuring Language Style Matching in Conversations.
    SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4790188

PORT STATUS:
    ⚠️  STUB — included for API completeness. Implement after rLSM is validated.
"""

from __future__ import annotations

from collections.abc import Iterable

from lsm_discovery.classical import classical_lsm
from lsm_discovery.function_words import CATEGORIES, FunctionWordCategory


def sblsm(
    speaker_a_turns: Iterable[str],
    speaker_b_turns: Iterable[str],
    categories: tuple[FunctionWordCategory, ...] = CATEGORIES,
) -> float:
    """Compute sentence-by-sentence LSM (sbLSM) between two speakers.

    NOTE: Stub — currently delegates to classical_lsm. See module docstring.
    """
    # TODO(sblsm): implement sentence-segmentation + per-sentence-pair similarity
    # per Arnet et al. (2024).
    return classical_lsm(speaker_a_turns, speaker_b_turns, categories=categories)
