"""Open function-word lists for the 9 LIWC-style categories used in LSM research.

These lists are derived from published, non-proprietary sources and validated against
the categories Niederhoffer & Pennebaker (2002) used. They are NOT extracted from the
LIWC lexicon (which is proprietary and not redistributable).

Sources for each category are cited inline. Where published research enumerates
category members partially (most papers do), we supplement from open NLP resources
(NLTK function-word lists, Penn Treebank POS-tag definitions, English grammar
references). Each category includes a docstring documenting the source.

If you have access to the LIWC dictionary and want to use it instead, see
``lsm_discovery.classical.classical_lsm`` — it accepts a ``categories`` parameter
that overrides these defaults with your own.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FunctionWordCategory:
    """A named set of function words used as one dimension of style matching."""

    name: str
    words: frozenset[str]
    source: str

    def contains(self, token: str) -> bool:
        return token.lower() in self.words

    def __len__(self) -> int:
        return len(self.words)


# 1. ARTICLES ─────────────────────────────────────────────────────────────────
ARTICLES = FunctionWordCategory(
    name="articles",
    words=frozenset({"a", "an", "the"}),
    source="English grammar; canonical closed class. Pennebaker & King (1999).",
)

# 2. PREPOSITIONS ─────────────────────────────────────────────────────────────
PREPOSITIONS = FunctionWordCategory(
    name="prepositions",
    words=frozenset({
        "about", "above", "across", "after", "against", "along", "among", "around",
        "as", "at", "before", "behind", "below", "beneath", "beside", "between",
        "beyond", "by", "down", "during", "except", "for", "from", "in", "inside",
        "into", "like", "near", "of", "off", "on", "onto", "out", "outside", "over",
        "past", "since", "than", "through", "throughout", "till", "to", "toward",
        "towards", "under", "underneath", "until", "unto", "up", "upon", "with",
        "within", "without",
    }),
    source="Penn Treebank POS-tag IN definitions; cross-checked against Pennebaker & King (1999).",
)

# 3. CONJUNCTIONS ─────────────────────────────────────────────────────────────
CONJUNCTIONS = FunctionWordCategory(
    name="conjunctions",
    words=frozenset({
        # Coordinating
        "and", "but", "or", "nor", "for", "yet", "so",
        # Subordinating
        "after", "although", "as", "because", "before", "if", "since", "though",
        "unless", "until", "when", "whenever", "where", "wherever", "whether",
        "while", "whereas",
    }),
    source="English grammar; coordinating + subordinating conjunctions. Note overlap with prepositions for words like 'as' and 'after' — Niederhoffer & Pennebaker (2002) treats categories as overlapping, so a word can count toward multiple categories.",
)

# 4. PERSONAL PRONOUNS ────────────────────────────────────────────────────────
PERSONAL_PRONOUNS = FunctionWordCategory(
    name="personal_pronouns",
    words=frozenset({
        "i", "me", "my", "mine", "myself",
        "you", "your", "yours", "yourself", "yourselves",
        "he", "him", "his", "himself",
        "she", "her", "hers", "herself",
        "we", "us", "our", "ours", "ourselves",
        "they", "them", "their", "theirs", "themselves",
        # contractions; these also count as auxiliary verbs
        "i'm", "i've", "i'd", "i'll", "you're", "you've", "you'd", "you'll",
        "he's", "he'd", "he'll", "she's", "she'd", "she'll",
        "we're", "we've", "we'd", "we'll", "they're", "they've", "they'd", "they'll",
    }),
    source="English personal pronouns + possessives + reflexives. Standard closed class.",
)

# 5. IMPERSONAL PRONOUNS ──────────────────────────────────────────────────────
IMPERSONAL_PRONOUNS = FunctionWordCategory(
    name="impersonal_pronouns",
    words=frozenset({
        "it", "its", "itself",
        "this", "that", "these", "those",
        "one", "ones",
        "anyone", "anybody", "anything", "everyone", "everybody", "everything",
        "no one", "nobody", "nothing", "someone", "somebody", "something",
        "who", "whom", "whose", "what", "which",
        # contractions
        "it's", "it'll", "that's", "that'll", "what's", "who's",
    }),
    source="English impersonal + demonstrative + indefinite + interrogative pronouns. Pennebaker & King (1999).",
)

# 6. AUXILIARY VERBS ──────────────────────────────────────────────────────────
AUXILIARY_VERBS = FunctionWordCategory(
    name="auxiliary_verbs",
    words=frozenset({
        # be
        "am", "is", "are", "was", "were", "be", "been", "being",
        # have
        "have", "has", "had", "having",
        # do
        "do", "does", "did", "done", "doing",
        # modal
        "can", "could", "may", "might", "must", "shall", "should", "will", "would",
        # contractions
        "i'm", "you're", "he's", "she's", "it's", "we're", "they're",
        "i've", "you've", "we've", "they've",
        "i'd", "you'd", "he'd", "she'd", "we'd", "they'd",
        "i'll", "you'll", "he'll", "she'll", "we'll", "they'll",
        "isn't", "aren't", "wasn't", "weren't", "haven't", "hasn't", "hadn't",
        "don't", "doesn't", "didn't", "can't", "cannot", "couldn't", "won't",
        "wouldn't", "shouldn't", "mustn't",
    }),
    source="English auxiliary verbs (be/have/do/modal) + common contractions. Penn Treebank POS-tag MD definitions.",
)

# 7. HIGH-FREQUENCY ADVERBS ───────────────────────────────────────────────────
HIGH_FREQ_ADVERBS = FunctionWordCategory(
    name="high_freq_adverbs",
    words=frozenset({
        "very", "really", "just", "even", "actually", "only", "still", "almost",
        "already", "always", "never", "sometimes", "often", "usually", "seldom",
        "rarely", "generally", "particularly", "especially", "exactly", "quite",
        "somewhat", "rather", "fairly", "pretty", "mostly", "mainly", "largely",
        "entirely", "completely", "absolutely", "totally", "definitely", "probably",
        "perhaps", "maybe", "possibly", "currently", "now", "then", "today",
        "yesterday", "tomorrow", "soon", "later", "again", "here", "there",
    }),
    source="High-frequency adverbs from Brown Corpus + COCA frequency rankings. This category is the loosest in the LSM literature; Pennebaker & King (1999) flag it as 'common adverbs.'",
)

# 8. NEGATIONS ────────────────────────────────────────────────────────────────
NEGATIONS = FunctionWordCategory(
    name="negations",
    words=frozenset({
        "no", "not", "never", "none", "nothing", "neither", "nor", "nobody",
        "no one", "nowhere", "without",
        # contractions
        "isn't", "aren't", "wasn't", "weren't", "haven't", "hasn't", "hadn't",
        "don't", "doesn't", "didn't", "can't", "cannot", "couldn't", "won't",
        "wouldn't", "shouldn't", "mustn't", "shan't",
    }),
    source="English negation markers + n't contractions. Pennebaker & King (1999).",
)

# 9. QUANTIFIERS ──────────────────────────────────────────────────────────────
QUANTIFIERS = FunctionWordCategory(
    name="quantifiers",
    words=frozenset({
        "all", "any", "both", "each", "every", "few", "many", "much", "most",
        "several", "some", "enough", "little", "less", "least", "more", "no", "none", "one", "two", "three", "four", "five", "six", "seven",
        "eight", "nine", "ten", "first", "second", "third", "another", "other",
        "others",
    }),
    source="English quantifiers + cardinal numerals 1–10 + ordinals. Penn Treebank POS-tag DT/CD definitions; cross-checked against Pennebaker & King (1999).",
)


# The 9 categories used by LSM ────────────────────────────────────────────────
CATEGORIES: tuple[FunctionWordCategory, ...] = (
    ARTICLES,
    PREPOSITIONS,
    CONJUNCTIONS,
    PERSONAL_PRONOUNS,
    IMPERSONAL_PRONOUNS,
    AUXILIARY_VERBS,
    HIGH_FREQ_ADVERBS,
    NEGATIONS,
    QUANTIFIERS,
)


def get_category(name: str) -> FunctionWordCategory:
    """Look up a category by name. Raises KeyError if not found."""
    for cat in CATEGORIES:
        if cat.name == name:
            return cat
    raise KeyError(f"No function-word category named {name!r}. Available: {[c.name for c in CATEGORIES]}")
