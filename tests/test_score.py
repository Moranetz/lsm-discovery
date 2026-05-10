"""Tests for the top-level public score() API."""

from __future__ import annotations

import pytest

from lsm_discovery import LSMResult, score


def test_score_default_method_is_rlsm() -> None:
    r = score(["hi"], ["hi"])
    assert r.method == "rlsm"


def test_score_returns_lsm_result() -> None:
    r = score(["I think we should pick Tuesday."], ["Tuesday works for me."])
    assert isinstance(r, LSMResult)
    assert 0.0 <= r.score <= 1.0


@pytest.mark.parametrize("method", ["classical", "rlsm", "sblsm"])
def test_all_methods_run(method) -> None:
    r = score(["hello there"], ["hello back"], method=method)
    assert isinstance(r, LSMResult)
    assert r.method == method
    assert 0.0 <= r.score <= 1.0


def test_unknown_method_raises() -> None:
    with pytest.raises(ValueError, match="Unknown method"):
        score(["hi"], ["hi"], method="invalid")  # type: ignore[arg-type]
