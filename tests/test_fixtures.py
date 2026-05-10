"""Regression tests against the hand-computed conversation fixtures."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from lsm_discovery.classical import classical_lsm

FIXTURES = json.loads((Path(__file__).parent / "fixtures" / "synthetic_conversations.json").read_text())


def test_identical_speakers_fixture() -> None:
    f = FIXTURES["identical_speakers"]
    score = classical_lsm(f["speaker_a"], f["speaker_b"])
    assert score == pytest.approx(f["expected_classical_lsm"], rel=1e-6)


def test_near_match_fixture() -> None:
    f = FIXTURES["near_match_persuasion_for_good_style"]
    score = classical_lsm(f["speaker_a"], f["speaker_b"])
    assert f["expected_classical_lsm_min"] <= score <= f["expected_classical_lsm_max"], (
        f"score {score:.4f} outside [{f['expected_classical_lsm_min']}, {f['expected_classical_lsm_max']}]; "
        f"if this is intentional, update the fixture and document why."
    )


def test_max_mismatch_fixture() -> None:
    f = FIXTURES["max_mismatch"]
    score = classical_lsm(f["speaker_a"], f["speaker_b"])
    assert f["expected_classical_lsm_min"] <= score <= f["expected_classical_lsm_max"], (
        f"score {score:.4f} outside [{f['expected_classical_lsm_min']}, {f['expected_classical_lsm_max']}]; "
        f"see fixture rationale for derivation."
    )
