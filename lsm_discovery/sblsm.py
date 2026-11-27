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

from lsm_discovery.function_words import CATEGORIES, FunctionWordCategory


def sblsm(
    speaker_a_turns: Iterable[str],
    speaker_b_turns: Iterable[str],
    categories: tuple[FunctionWordCategory, ...] = CATEGORIES,
) -> float:
    """Compute sentence-by-sentence LSM (sbLSM) between two speakers.

    Not implemented yet. An earlier version returned classical_lsm() here, which
    labelled classical scores as sbLSM. It raises until the Arnet et al. (2024)
    sentence-pair method is ported.

    Raises:
        NotImplementedError: always.
    """
    raise NotImplementedError(
        "sbLSM (Arnet et al., 2024) is not implemented yet. Use method='classical' or 'rlsm'."
    )
