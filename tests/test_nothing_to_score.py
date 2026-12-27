"""Input with nothing to compare must not come back as a score."""

import pytest

from lsm_discovery import classical_lsm, rlsm
from lsm_discovery._utils import tokenize


@pytest.mark.parametrize("measure", [classical_lsm, rlsm])
@pytest.mark.parametrize(
    ("a", "b"),
    [
        ([""], [""]),
        (["Tuesday!"], ["Invite?"]),
        (["Je pense que nous devrions y aller"], ["Oui, nous pouvons le faire demain"]),
    ],
)
def test_no_words_to_compare_is_an_error(measure, a, b) -> None:
    with pytest.raises(ValueError, match="nothing to score"):
        measure(a, b)


@pytest.mark.parametrize("measure", [classical_lsm, rlsm])
def test_a_bare_string_is_an_error(measure) -> None:
    with pytest.raises(ValueError, match="list of turns"):
        measure("I think we should go", ["We should go now"])


def test_one_silent_speaker_is_a_mismatch_not_an_error() -> None:
    assert rlsm(["I think we should go."], ["Tuesday!"]) < 0.01


def test_rlsm_needs_a_reply_to_score() -> None:
    # Only the last turn has any of the words, and nobody answers it.
    with pytest.raises(ValueError, match="nothing to score"):
        rlsm(["Tuesday!"], ["It works for me."])


def test_curly_apostrophes_match_straight_ones() -> None:
    assert tokenize("I don\u2019t") == tokenize("I don't") == ["i", "don't"]
