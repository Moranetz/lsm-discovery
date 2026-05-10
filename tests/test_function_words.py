"""Tests for the function-word category lists."""

from __future__ import annotations

import pytest

from lsm_discovery.function_words import (
    ARTICLES,
    AUXILIARY_VERBS,
    CATEGORIES,
    NEGATIONS,
    PERSONAL_PRONOUNS,
    FunctionWordCategory,
    get_category,
)


def test_nine_categories() -> None:
    """The LSM literature uses exactly 9 function-word categories."""
    assert len(CATEGORIES) == 9


def test_categories_have_unique_names() -> None:
    names = [c.name for c in CATEGORIES]
    assert len(names) == len(set(names))


def test_articles_complete() -> None:
    """Articles should be exactly the three English articles."""
    assert ARTICLES.words == frozenset({"a", "an", "the"})


def test_personal_pronouns_includes_first_person() -> None:
    for p in ("i", "me", "my", "myself", "we", "us"):
        assert PERSONAL_PRONOUNS.contains(p)


def test_auxiliary_verbs_includes_modals_and_contractions() -> None:
    for w in ("is", "are", "have", "can", "would", "i'm", "won't", "isn't"):
        assert AUXILIARY_VERBS.contains(w), f"missing aux: {w}"


def test_negations_includes_n_t_contractions() -> None:
    for w in ("not", "never", "isn't", "won't", "don't"):
        assert NEGATIONS.contains(w)


def test_contains_is_case_insensitive() -> None:
    assert ARTICLES.contains("THE")
    assert ARTICLES.contains("The")
    assert ARTICLES.contains("the")


def test_get_category_by_name() -> None:
    assert get_category("articles") is ARTICLES
    with pytest.raises(KeyError):
        get_category("nonexistent")


def test_categories_are_frozensets() -> None:
    for cat in CATEGORIES:
        assert isinstance(cat, FunctionWordCategory)
        assert isinstance(cat.words, frozenset)
        assert cat.source  # source citation must be present
