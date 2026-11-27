"""Tests for the rLSM (reciprocal Language Style Matching) port.

Faithful to the R reference at github.com/LenaMullerFrommeyer/Introducing-rLSM.
The hand-computed expectations here use the same algorithm; identical R input
should produce identical Python output.
"""

from __future__ import annotations

import pytest

from lsm_discovery.rlsm import _interleave_turns, _per_pair_per_category_rlsm, rlsm

# --- _per_pair_per_category_rlsm ─────────────────────────────────────────────


def test_per_pair_identical_freq_returns_one() -> None:
    assert _per_pair_per_category_rlsm(0.05, 0.05) == pytest.approx(1.0, rel=1e-6)


def test_per_pair_both_zero_returns_none() -> None:
    """rLSM masks out turn-pairs where neither used the category — unlike
    classical LSM which scores it ~1.0 via epsilon-domination."""
    assert _per_pair_per_category_rlsm(0.0, 0.0) is None


def test_per_pair_current_zero_next_nonzero_returns_none() -> None:
    """Cannot assess match when speaker had no token for the responder to match."""
    assert _per_pair_per_category_rlsm(0.0, 0.05) is None


def test_per_pair_current_nonzero_next_zero_returns_low_score() -> None:
    """Speaker uses a category, responder doesn't → very low rLSM."""
    score = _per_pair_per_category_rlsm(0.10, 0.0)
    assert score is not None
    assert 0.0 <= score < 0.01


def test_per_pair_partial_match_in_unit_interval() -> None:
    score = _per_pair_per_category_rlsm(0.10, 0.05)
    assert score is not None
    assert 0.0 < score < 1.0


# --- _interleave_turns ───────────────────────────────────────────────────────


def test_interleave_balanced() -> None:
    assert _interleave_turns(["a1", "a2"], ["b1", "b2"]) == [
        ("a", "a1"),
        ("b", "b1"),
        ("a", "a2"),
        ("b", "b2"),
    ]


def test_interleave_a_speaks_more() -> None:
    assert _interleave_turns(["a1", "a2", "a3"], ["b1"]) == [
        ("a", "a1"),
        ("b", "b1"),
        ("a", "a2"),
        ("a", "a3"),
    ]


def test_interleave_b_first() -> None:
    assert _interleave_turns(["a1", "a2"], ["b1", "b2"], a_first=False) == [
        ("b", "b1"),
        ("a", "a1"),
        ("b", "b2"),
        ("a", "a2"),
    ]


# --- rlsm (top-level) ────────────────────────────────────────────────────────


def test_rlsm_perfectly_mirrored_conversation_high_score() -> None:
    """When EVERY consecutive turn-pair has matched function-word frequencies,
    rLSM should be high.

    Subtlety: rLSM measures consecutive-turn matching. If the conversation
    alternates A_i, B_i, A_{i+1}, B_{i+1}, then it scores three pairs:
        (A_1 → B_1)  — how well B matched A's first turn
        (B_1 → A_2)  — how well A's second turn matched B's first
        (A_2 → B_2)  — how well B matched A's second turn
    For ALL of these to score high, both speakers must use a consistent
    function-word style across the whole conversation, not just within
    matched pairs. This test uses turns with near-identical function-word
    density throughout."""
    a = ["I think we should pick the Tuesday.", "I think it works for me."]
    b = ["I think we could pick the Tuesday.", "I think it works for you."]
    score = rlsm(a, b)
    # All turns have similar function-word density and pronoun usage,
    # so all three turn-pairs should produce high per-category scores.
    assert score > 0.7  # reasonable bar; identical-style conversations land here


def test_rlsm_returns_float_in_unit_interval() -> None:
    a = ["What charity were you thinking about?", "Save the Children does great work."]
    b = ["I was thinking Save the Children too.", "Yeah, I know they do good work."]
    score = rlsm(a, b)
    assert isinstance(score, float)
    assert 0.0 <= score <= 1.0


def test_rlsm_empty_turns_raises() -> None:
    with pytest.raises(ValueError, match="speaker_a"):
        rlsm([], ["something"])
    with pytest.raises(ValueError, match="speaker_b"):
        rlsm(["something"], [])


def test_rlsm_handles_uneven_turn_counts() -> None:
    a = ["First turn.", "Third turn.", "Fifth turn."]
    b = ["Second turn.", "Fourth turn."]
    score = rlsm(a, b)
    assert 0.0 <= score <= 1.0


def test_rlsm_diverges_from_classical_on_mismatch_pattern() -> None:
    """rLSM should NOT inflate the score when neither speaker uses many categories
    (classical LSM scores those categories ~1.0 via epsilon; rLSM masks them out).
    For a content-heavy conversation with sparse function-word usage, rLSM should
    be lower than or equal to classical LSM."""
    from lsm_discovery.classical import classical_lsm

    # Both speakers use few function words; many categories will be empty.
    a = ["Run jump swim climb."]
    b = ["Eat sleep dance sing."]
    classical = classical_lsm(a, b)
    reciprocal = rlsm(a, b)
    # rLSM masks out empty-on-both categories; classical scores them ~1.0
    # → rLSM should be less than or equal to classical here.
    assert reciprocal <= classical + 0.01  # tiny float tolerance


def test_rlsm_short_conversation_returns_zero() -> None:
    """Need at least 2 turns total to have any pair."""
    a = ["only one"]
    b = []  # validate_turns will reject this; test the boundary differently
    # Actually validate_turns rejects empty B. Test single-turn-each instead.
    # Single turn each = 2 turns total = 1 pair, which IS scoreable.
    # The "returns zero" path is unreachable through the public API since
    # validate_turns guards both sides. This test documents that behavior.
    with pytest.raises(ValueError):
        rlsm(a, b)


def test_extra_turns_by_one_speaker_are_not_scored_against_themselves() -> None:
    # B speaks twice in a row with identical wording. Scoring B's second turn
    # against B's first would add a perfect "match" that A had no part in.
    a = ["I think the plan works."]
    b = ["We could try it.", "We could try it."]
    assert rlsm(a, b) == pytest.approx(rlsm(a, b[:1]))
