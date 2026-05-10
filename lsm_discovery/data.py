"""Loader for the Persuasion For Good corpus (Wang et al., 2019, ACL).

Available via ConvoKit:
    https://convokit.cornell.edu/documentation/persuasionforgood.html

This module provides a thin wrapper that pulls the corpus, iterates conversations
as PersuasiveDialogue objects with the persuader/persuadee turns separated and
the donation outcome attached, plus speaker-level metadata (Big Five, Moral
Foundations, demographics) for downstream regression analysis.

ConvoKit is an optional dependency. Install with:
    pip install lsm-discovery[data]
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class PersuasiveDialogue:
    """One conversation from the Persuasion For Good corpus.

    Attributes:
        conversation_id: Unique conversation identifier.
        persuader_turns: List of utterance strings spoken by the persuader, in order.
        persuadee_turns: List of utterance strings spoken by the persuadee, in order.
        donation_amount: Persuadee's actual donation in USD (None if missing).
        persuader_meta: Demographics, Big Five, Moral Foundations, etc. for persuader.
        persuadee_meta: Same for persuadee.
        is_annotated: True for the 300 conversations with per-sentence dialogue-act
            and sentiment annotations.
    """

    conversation_id: str
    persuader_turns: list[str] = field(default_factory=list)
    persuadee_turns: list[str] = field(default_factory=list)
    donation_amount: float | None = None
    persuader_meta: dict[str, Any] = field(default_factory=dict)
    persuadee_meta: dict[str, Any] = field(default_factory=dict)
    is_annotated: bool = False


def load_persuasion_for_good(
    download_only: bool = False,
) -> Iterator[PersuasiveDialogue]:
    """Iterate the Persuasion For Good corpus.

    Yields PersuasiveDialogue objects, one per conversation. Filters out
    conversations with no donation_amount on either side (extremely rare).

    Args:
        download_only: If True, downloads the corpus and yields nothing. Useful
            for warming the cache before running multiple analyses.

    Raises:
        ImportError: if convokit is not installed. Install with:
            pip install lsm-discovery[data]

    Example:
        >>> from lsm_discovery.data import load_persuasion_for_good
        >>> dialogues = list(load_persuasion_for_good())  # ~1,017 conversations
        >>> dialogues[0].persuader_turns[:1]
        ['Hi! What charity were you thinking about supporting today?']
    """
    try:
        from convokit import Corpus, download
    except ImportError as e:
        raise ImportError(
            "convokit is required to load Persuasion For Good. "
            "Install with: pip install lsm-discovery[data]"
        ) from e

    corpus_path = download("persuasion-for-good-corpus")
    if download_only:
        return

    corpus = Corpus(filename=corpus_path)

    for convo in corpus.iter_conversations():
        meta = convo.meta or {}
        donation_ee_raw = meta.get("donation_ee")
        try:
            donation_amount = float(donation_ee_raw) if donation_ee_raw is not None else None
        except (TypeError, ValueError):
            donation_amount = None

        # Each conversation has exactly two participants: ER (persuader) and EE
        # (persuadee). The "role" field on each utterance disambiguates.
        persuader_turns: list[str] = []
        persuadee_turns: list[str] = []
        persuader_speaker_id: str | None = meta.get("user_er")
        persuadee_speaker_id: str | None = meta.get("user_ee")

        for utt in convo.iter_utterances():
            text = (utt.text or "").strip()
            if not text:
                continue

            # Prefer explicit role metadata; fall back to speaker ID matching.
            role = (utt.meta or {}).get("role")
            if role == "persuader" or utt.speaker.id == persuader_speaker_id:
                persuader_turns.append(text)
            elif role == "persuadee" or utt.speaker.id == persuadee_speaker_id:
                persuadee_turns.append(text)
            # Else: speaker doesn't match; skip (defensive — shouldn't happen).

        if not persuader_turns or not persuadee_turns:
            continue  # Malformed conversation, skip

        # Speaker metadata: collect everything not explicitly system fields.
        persuader_meta_dict: dict[str, Any] = {}
        persuadee_meta_dict: dict[str, Any] = {}
        if persuader_speaker_id and persuader_speaker_id in corpus.speakers:
            persuader_meta_dict = dict(corpus.speakers[persuader_speaker_id].meta or {})
        if persuadee_speaker_id and persuadee_speaker_id in corpus.speakers:
            persuadee_meta_dict = dict(corpus.speakers[persuadee_speaker_id].meta or {})

        yield PersuasiveDialogue(
            conversation_id=convo.id,
            persuader_turns=persuader_turns,
            persuadee_turns=persuadee_turns,
            donation_amount=donation_amount,
            persuader_meta=persuader_meta_dict,
            persuadee_meta=persuadee_meta_dict,
            is_annotated=bool(meta.get("is_annotated", False)),
        )
