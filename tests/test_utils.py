"""Tests for tokenization and frequency helpers."""

from __future__ import annotations

import pytest

from lsm_discovery._utils import category_frequency, tokenize, validate_turns


def test_tokenize_lowercases() -> None:
    assert tokenize("Hello WORLD") == ["hello", "world"]


def test_tokenize_strips_punctuation() -> None:
    assert tokenize("Hello, world!") == ["hello", "world"]


def test_tokenize_preserves_contractions() -> None:
    assert tokenize("I don't think it's right.") == ["i", "don't", "think", "it's", "right"]


def test_tokenize_empty_string() -> None:
    assert tokenize("") == []


def test_tokenize_multiple_spaces() -> None:
    assert tokenize("hello    world") == ["hello", "world"]


def test_category_frequency_proportion() -> None:
    tokens = ["the", "cat", "sat", "on", "the", "mat"]
    articles = frozenset({"a", "an", "the"})
    # 2 articles out of 6 tokens
    assert category_frequency(tokens, articles) == pytest.approx(2 / 6)


def test_category_frequency_empty_returns_zero() -> None:
    assert category_frequency([], frozenset({"the"})) == 0.0


def test_validate_turns_rejects_empty() -> None:
    with pytest.raises(ValueError, match="speaker"):
        validate_turns([])


def test_validate_turns_rejects_non_strings() -> None:
    with pytest.raises(ValueError, match="not a string"):
        validate_turns(["valid", 42])  # type: ignore[list-item]


def test_validate_turns_returns_list() -> None:
    out = validate_turns(["a", "b", "c"])
    assert out == ["a", "b", "c"]
