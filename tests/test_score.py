"""Tests for the top-level public score() API."""

from __future__ import annotations

import pytest

from lsm_discovery import LSMResult, score


def test_score_default_method_is_rlsm() -> None:
    r = score(["We agree."], ["We do."])
    assert r.method == "rlsm"


def test_score_returns_lsm_result() -> None:
    r = score(["I think we should pick Tuesday."], ["Tuesday works for me."])
    assert isinstance(r, LSMResult)
    assert 0.0 <= r.score <= 1.0


def test_sblsm_refuses_instead_of_returning_classical() -> None:
    with pytest.raises(NotImplementedError, match="sbLSM"):
        score(["hello there"], ["hello back"], method="sblsm")


@pytest.mark.parametrize("method", ["classical", "rlsm"])
def test_all_methods_run(method) -> None:
    r = score(["hello there"], ["hello back"], method=method)
    assert isinstance(r, LSMResult)
    assert r.method == method
    assert 0.0 <= r.score <= 1.0


def test_unknown_method_raises() -> None:
    with pytest.raises(ValueError, match="Unknown method"):
        score(["hi"], ["hi"], method="invalid")  # type: ignore[arg-type]
