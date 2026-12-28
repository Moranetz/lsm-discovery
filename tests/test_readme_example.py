"""The scores quoted in the README, recomputed."""

import pytest

from lsm_discovery import classical_lsm, rlsm

MEETING = (
    ["I think we should pick the Tuesday slot.", "It works better with my schedule."],
    ["Tuesday works for me too.", "I'll send the calendar invite this afternoon."],
)
STANDOFF = (
    ["I would never buy this from you.", "You are not hearing me."],
    ["I would never sell this to you.", "You are not hearing me."],
)


def test_readme_scores() -> None:
    assert classical_lsm(*MEETING) == pytest.approx(0.84, abs=0.005)
    assert rlsm(*MEETING) == pytest.approx(0.51, abs=0.005)
    assert rlsm(*STANDOFF) == pytest.approx(0.77, abs=0.005)


def test_a_contraction_still_holds_its_pronoun() -> None:
    from lsm_discovery.function_words import AUXILIARY_VERBS, IMPERSONAL_PRONOUNS, PERSONAL_PRONOUNS

    pronouns = PERSONAL_PRONOUNS.words | IMPERSONAL_PRONOUNS.words
    assert {w for w in AUXILIARY_VERBS.words if "'" in w and not w.endswith("n't")} <= pronouns
