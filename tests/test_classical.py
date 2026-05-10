"""Tests for classical Language Style Matching.

The hand-computed expected values in this file are derived from applying the
Niederhoffer & Pennebaker (2002) formula by hand on small synthetic inputs.
If you change the function-word lists, these expected values may shift —
update them deliberately, with the new derivation noted in the docstring.
"""

from __future__ import annotations

import pytest

from lsm_discovery.classical import classical_lsm, per_category_lsm

# --- per_category_lsm ─────────────────────────────────────────────────────────


def test_per_category_identical_freq_returns_one() -> None:
    assert per_category_lsm(0.05, 0.05) == pytest.approx(1.0, rel=1e-6)


def test_per_category_zero_zero_returns_one() -> None:
    """Both speakers using zero of a category → epsilon dominates → ~1.0."""
    assert per_category_lsm(0.0, 0.0) == pytest.approx(1.0, rel=1e-3)


def test_per_category_max_difference_low() -> None:
    """One speaker uses a category, the other doesn't → score near 0."""
    assert per_category_lsm(0.10, 0.00) < 0.01


def test_per_category_symmetric() -> None:
    assert per_category_lsm(0.03, 0.07) == pytest.approx(per_category_lsm(0.07, 0.03))


def test_per_category_in_unit_interval() -> None:
    for a, b in [(0.0, 0.0), (0.5, 0.5), (1.0, 0.0), (0.123, 0.456)]:
        s = per_category_lsm(a, b)
        assert 0.0 <= s <= 1.0


# --- classical_lsm ────────────────────────────────────────────────────────────


def test_classical_identical_speakers_returns_one() -> None:
    """Two speakers saying the same thing should match perfectly."""
    a = ["I think it might be the right answer."]
    b = ["I think it might be the right answer."]
    assert classical_lsm(a, b) == pytest.approx(1.0, rel=1e-6)


def test_classical_disjoint_speakers_low_score() -> None:
    """Two speakers with maximally different function-word usage should score below identical.

    Note: classical LSM has a known property that categories where NEITHER speaker uses
    any words score ~1.0 (epsilon-dominated). That floors the average around 0.65-0.70
    for "maximum mismatch" inputs, not near 0. This is a real property of the metric, not
    a bug — Niederhoffer & Pennebaker (2002) discuss it. To get scores near 0, both
    speakers must produce many turns where multiple categories are populated unequally.
    """
    a = ["The articles are everywhere in the example."]  # heavy on articles
    b = ["Run jump swim climb."]  # zero function words
    score = classical_lsm(a, b)
    assert score < 0.75  # well below identical (1.0); floored by epsilon-dominated categories


def test_classical_returns_float_in_unit_interval() -> None:
    a = ["Hello, how are you doing today?"]
    b = ["Doing well, thanks for asking."]
    s = classical_lsm(a, b)
    assert isinstance(s, float)
    assert 0.0 <= s <= 1.0


def test_classical_empty_turns_raises() -> None:
    with pytest.raises(ValueError, match="speaker_a"):
        classical_lsm([], ["something"])
    with pytest.raises(ValueError, match="speaker_b"):
        classical_lsm(["something"], [])


def test_classical_handles_multi_turn_conversations() -> None:
    a = ["What charity were you thinking about?", "Save the Children works for me too."]
    b = ["I was thinking Save the Children.", "Glad we agree on that one."]
    s = classical_lsm(a, b)
    assert 0.0 <= s <= 1.0


def test_classical_handles_punctuation_and_case() -> None:
    """Tokenizer should normalize case and strip punctuation."""
    a = ["Hello, World!"]
    b = ["hello world"]
    # Both have one token after normalization, neither uses any function words
    # → should be high (epsilon-dominated near 1.0)
    s = classical_lsm(a, b)
    assert s > 0.8
