# Methodology

This document records the methodological choices in `lsm-discovery` and the reasoning behind them. If you change a methodology decision, update both the code AND this document — the package's credibility rests on these decisions being defensible to a behavioral-science reviewer.

---

## The 9 function-word categories

| # | Category | Source | Notes |
|---|---|---|---|
| 1 | Articles | English grammar; canonical closed class. Pennebaker & King (1999). | The three articles (a, an, the). No ambiguity. |
| 2 | Prepositions | Penn Treebank POS-tag IN definitions; cross-checked Pennebaker & King (1999). | Some words (e.g., "as", "after") overlap with conjunctions — this is intentional per the original LSM literature. |
| 3 | Conjunctions | English grammar; coordinating + subordinating. | Overlap with prepositions for some words. |
| 4 | Personal pronouns | English personal pronouns + possessives + reflexives. | Pennebaker has occasionally split this into 1st/2nd/3rd person sub-categories; we keep them together for compatibility with the 2002 baseline. Includes contractions ("i'm", "we'll"), which also count as auxiliary verbs, because each holds one of both. They still shorten a turn by a word, so "I'm glad" and "I am glad" don't score exactly alike. |
| 5 | Impersonal pronouns | Pennebaker & King (1999). | Includes demonstratives, indefinites, interrogatives, and "it's", "that's", "what's" and "who's". |
| 6 | Auxiliary verbs | Penn Treebank POS-tag MD definitions. | Includes contractions ("i'm", "won't"). |
| 7 | High-frequency adverbs | Brown Corpus + COCA frequency rankings. | The loosest category. Pennebaker & King (1999) called this "common adverbs" without enumerating. We make a deliberate cut at high-frequency. |
| 8 | Negations | Pennebaker & King (1999). | Includes n't contractions; double-counts with auxiliary verbs for those. |
| 9 | Quantifiers | Penn Treebank POS-tag DT/CD definitions. | Includes cardinal numerals 1–10 and basic ordinals. |

**Why these particular 9:** they are the nine function-word categories in Table 1 of Ireland et al. (2011), which come from LIWC. The LIWC dictionary is proprietary, so we cannot redistribute their exact word lists. Our category boundaries match LIWC's stated definitions, but our membership lists are independently sourced from the references above. Where reasonable people would disagree on edge cases (e.g., is "back" an adverb or a noun?), we err on inclusion if the word appears in published LSM research and exclusion otherwise.

**Override:** if you have a LIWC license, you can pass your own `categories` tuple to `classical_lsm()`, `rlsm()`, and `score()` to use the proprietary lists instead.

---

## Per-category similarity formula

From Ireland et al. (2011), p. 40:

```
LSM_c = 1 − |freq_c(speaker_a) − freq_c(speaker_b)| / (freq_c(speaker_a) + freq_c(speaker_b) + 0.0001)
```

Where `freq_c(speaker)` is the proportion of speaker's tokens that fall into category `c`.

The +0.0001 is from the same paper. It prevents divide-by-zero when neither speaker uses any words from the category. The paper adds it to percentages (5 for 5%) and this code adds it to proportions (0.05), so here it weighs slightly more when a category is rare. **Do not change this constant** without flagging it explicitly — replication studies depend on it.

---

## Conversation-level aggregation

### Classical LSM (Ireland et al., 2011)

```
LSM_conversation = mean over c in {1..9} of LSM_c
```

This is the "averaged across the whole conversation" metric. Niederhoffer & Pennebaker found it does NOT predict participant ratings of interaction quality.

### rLSM (Müller-Frommeyer et al., 2018)

Reciprocal LSM operates turn-by-turn. For each turn pair (A_t, B_{t+1}) where speaker B follows speaker A, compute the per-category similarity for that pair, then average across all turn pairs and categories.

The motivation: Niederhoffer & Pennebaker's null result and Ireland et al.'s positive result are both true; the resolution is that averaged LSM washes out temporal dynamics that turn-pair LSM preserves.

**Reference implementation:** [Müller-Frommeyer's R script](https://github.com/LenaMullerFrommeyer/Introducing-rLSM). The Python implementation in `lsm_discovery/rlsm.py` is being ported from that R script. Cross-validation: a port is considered faithful when it produces identical scores to the R reference on the 5 synthetic conversations in `tests/fixtures/`.

### sbLSM (Arnet et al., 2024)

Sentence-by-sentence LSM. Same per-category formula, but operating on sentence boundaries rather than turn boundaries. Useful when turns are long and heterogeneous.

---

## What gets tokenized

We use a simple regex tokenizer (`lsm_discovery._utils.tokenize`) that:
- Lowercases all input
- Extracts word-like sequences including contractions (`don't`, `it's`, `i'd`)
- Strips punctuation

We deliberately do NOT use spaCy or NLTK's full pipeline because:
1. The LSM literature treats function words as a closed-class lookup, not a POS-tagged structure
2. Tokenization decisions should be transparent and reproducible across operating systems
3. The dependency footprint matters for a package this small

If you need POS-tagged tokenization (for example, to disambiguate "back" the adverb from "back" the noun), you can plug in your own tokenizer by computing token streams manually and constructing the per-category frequencies yourself before calling `per_category_lsm()`.

---

## Validation against the corpus

The replication on the Persuasion For Good corpus is planned in `notebooks/01_replication_walkthrough.ipynb` and hasn't been run. The analysis plan:

1. Compute classical_lsm, rlsm, sblsm for all 1,017 conversations
2. For each method, fit:
   ```
   donation_amount ~ lsm_method
                   + persuader_big5 (5 covariates)
                   + persuadee_big5 (5 covariates)
                   + persuader_demographics
                   + persuadee_demographics
                   + n_turns
   ```
3. Report effect of LSM controlling for everything else
4. Compare methods on (a) point estimate, (b) variance explained, (c) prediction accuracy on a held-out 20% test set
5. Honest write-up of negative findings if any method does NOT predict donation

**This plan isn't registered anywhere yet.** It should be deposited at OSF before running the regressions, to avoid p-hacking. Pre-register at https://osf.io/registrations/ before computing any donation regressions.

---

## What this package is NOT

- It is not a wrapper around an LLM. The whole point is to measure a peer-reviewed psycholinguistic effect, not to ask Claude what it thinks of the conversation.
- It is not a rewrite of LIWC. We use open word lists. Don't extend this package by pasting LIWC entries into the function-word lists.
- It is not a generator for "more matched" messages. The risk of using LSM as a generator (rather than a diagnostic) is documented in our own behavioral research — optimizing for matching collapses under its own pressure as recipients learn the pattern.

---

## References

- Niederhoffer, K. G., & Pennebaker, J. W. (2002). Linguistic style matching in social interaction. *Journal of Language and Social Psychology, 21*(4), 337–360.
- Pennebaker, J. W., & King, L. A. (1999). Linguistic styles: Language use as an individual difference. *Journal of Personality and Social Psychology, 77*(6), 1296–1312.
- Ireland, M. E., Slatcher, R. B., Eastwick, P. W., Scissors, L. E., Finkel, E. J., & Pennebaker, J. W. (2011). Language style matching predicts relationship initiation and stability. *Psychological Science, 22*(1), 39–44.
- Müller-Frommeyer, L. C., Frommeyer, N. A. M., & Kauffeld, S. (2018). Introducing rLSM: An integrated metric assessing temporal reciprocity in language style matching. *Behavior Research Methods, 51*, 1343–1359.
- Arnet, S., Scherer, A., & von Wangenheim, F. (2024). Reading Between the Lines: A Refined Methodology for Measuring Language Style Matching in Conversations. SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4790188
- Wang, X., Shi, W., Kim, R., Oh, Y., Yang, S., Zhang, J., & Yu, Z. (2019). Persuasion for Good: Towards a Personalized Persuasive Dialogue System for Social Good. *Proceedings of ACL 2019*, 5635–5649.
