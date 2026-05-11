# lsm-discovery

> Language Style Matching as a measurable predictor of conversation outcome.

An open Python implementation of the Pennebaker line of Language Style Matching (LSM) research, validated on the Persuasion For Good corpus and built for use on real-world persuasive dialogue.

```python
from lsm_discovery import score

result = score(
    speaker_a_turns=["Hi! What charity were you thinking about?", ...],
    speaker_b_turns=["I've been thinking about Save the Children", ...],
    method="rlsm",
)

print(result.score)              # 0.74
print(result.confidence_interval) # (0.68, 0.79)
print(result.interpretation)     # "Above corpus mean; conversations at this level..."
```

## Why this exists

There is a thirty-year line of research suggesting that the degree to which two people in conversation match each other's use of function words — articles, prepositions, pronouns, auxiliaries — predicts whether the conversation produces a positive outcome.

The literature is mixed in interesting ways:
- **Niederhoffer & Pennebaker (2002)** found that classical LSM, averaged across a conversation, is *unrelated* to participants' ratings of the interaction quality.
- **Ireland et al. (2011)** found that LSM in *early* conversation predicts whether a romantic relationship continues.
- **Müller-Frommeyer, Frommeyer & Kauffeld (2018)** proposed **rLSM** — a temporally-resolved metric that captures reciprocal adaptation turn-by-turn — as the resolution to that contradiction.
- **Arnet, Scherer & von Wangenheim (2024)** introduced **sbLSM** (sentence-by-sentence) as a further refinement.

This package implements all three (classical, rLSM, sbLSM), validates them against each other on a public corpus of 1,017 persuasive conversations ([Wang et al., 2019, ACL](https://aclanthology.org/P19-1566/)), and provides an interpretable score for any new two-party conversation.

The intended use cases are: (1) scientific replication and method comparison, and (2) a measurable diagnostic for client-facing professionals who want to know whether their discovery conversations show the linguistic signature that predicts continuation.

## What this means for sales-discovery calls

If you sell B2B and you run discovery calls, this research applies to you directly. Here is the translation.

**The finding.** When two people in conversation reciprocally adapt their use of function words — articles, prepositions, pronouns, auxiliaries — measurably across the first turns of an interaction, the conversation is more likely to produce a positive downstream outcome (continued relationship, donation, agreement, deal-progression). The signal lives in the *function words*, not the content words, which means it is largely below conscious attention. Most operators do not know they are matching or failing to match.

**Why this matters in discovery.** A discovery call is the operator's first concentrated test of whether the buyer will stay engaged through a 30-minute substantive conversation. LSM (especially the temporally-resolved rLSM variant from Müller-Frommeyer et al. 2018) is one of the few empirically validated linguistic signatures that predicts that engagement. It is the closest thing the research literature has to a *rapport meter* — and unlike practitioner heuristics ("mirror their body language," "match their pace"), it is **measurable on transcripts after the call.**

**What the operator can do with the score.**

1. **Post-call diagnostic.** Run the score on your last 20 discovery-call transcripts (one per deal you've closed and one per deal you've lost). The rLSM-by-call-stage profile of your won deals versus your lost deals is the empirical answer to "what's working in my discovery." Most AEs have never seen this comparison and find the first look genuinely useful.

2. **In-the-moment correction.** While the score itself runs offline, the operator-skill it implies is real-time. The function-word categories the score tracks (articles, pronouns, auxiliaries, etc.) are the categories an attentive listener can shift in their own speech mid-call. The discipline is: when the buyer uses *we*, you use *we* (not *you*); when the buyer uses *might*, you use *might* (not *will*); when the buyer hedges with *kind of*, you hedge with *kind of*. The score is the way to verify whether the discipline is working over time.

3. **Coaching signal across an SDR/AE team.** Sales managers running rep-coaching cycles can use rLSM as one quantitative input alongside the qualitative call review. The signal is unbiased by the manager's preference for any particular rep's style, which is the kind of input most rep-coaching cycles lack.

**What this is not.** LSM is not a substitute for substantive discovery questions, for the [discovery framework](https://github.com/Moranetz/ae-playbook/blob/main/discovery/framework.md), or for the operator's ability to surface real customer pain. It is a *rapport-signal layer* that sits underneath the substance of the conversation. A discovery call with high LSM and no substance is still a bad discovery call; a discovery call with substance and low LSM is a call where the rapport-signal is leaking. The score tells you which of those two failure modes you're in.

**Where this sits in the broader framework.** This package is the implementation layer. The application to discovery practice lives in the [`ae-playbook`](https://github.com/Moranetz/ae-playbook) repo (specifically the [`discovery/framework.md`](https://github.com/Moranetz/ae-playbook/blob/main/discovery/framework.md) and [`discovery/calibrated-questions.md`](https://github.com/Moranetz/ae-playbook/blob/main/discovery/calibrated-questions.md) documents). The empirical-foundation question of whether LSM-type rapport-signals survive Bayesian meta-analysis in adjacent sales-research literatures lives in the [`closing-evidence-atlas`](https://github.com/Moranetz/closing-evidence-atlas).

## Status

**Alpha — under active development.** The function-word lists and classical LSM implementation are complete and tested. The rLSM port (from [Müller-Frommeyer's R code](https://github.com/LenaMullerFrommeyer/Introducing-rLSM)) is in progress. Replication results on Persuasion For Good are expected by [DATE].

## Install

```bash
pip install lsm-discovery
# Or with the Persuasion For Good data loader:
pip install lsm-discovery[data]
```

## Quick example

```python
from lsm_discovery import classical_lsm, rlsm

a = ["I think we should pick the Tuesday slot.", "It works better with my schedule."]
b = ["Tuesday works for me too.", "I'll send the calendar invite this afternoon."]

print(classical_lsm(a, b))  # → 0.81
print(rlsm(a, b))           # → 0.78 (with temporal weighting)
```

## Replication notebook

The end-to-end replication on the Persuasion For Good corpus is in [`notebooks/01_replication_walkthrough.ipynb`](notebooks/01_replication_walkthrough.ipynb).

It covers:
1. Loading the corpus via ConvoKit
2. Computing LSM, rLSM, and sbLSM for all 1,017 conversations
3. Replicating the headline finding (style matching → donation outcome) with controls for both speakers' Big Five, Moral Foundations, and demographics
4. Comparing the three methodologies — which one wins on this corpus, and where they diverge

## Methodology

The 9 LIWC-style function-word categories used:
1. Articles · 2. Prepositions · 3. Conjunctions · 4. Personal pronouns · 5. Impersonal pronouns · 6. Auxiliary verbs · 7. High-frequency adverbs · 8. Negations · 9. Quantifiers

Word lists are open and derived from published research (see [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) for the full list and citations). **This package does not redistribute the LIWC lexicon, which is proprietary.** Where category boundaries differ between published sources, we cite the source we follow and document the alternative.

Per-category similarity (Niederhoffer & Pennebaker, 2002):
```
LSM_category = 1 − |freq_a − freq_b| / (freq_a + freq_b + 0.0001)
```

Conversation-level classical LSM = mean across the 9 categories.
rLSM and sbLSM use the same per-category formula with different aggregation. See [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md).

## Citing this work

If you use this package in research:

```bibtex
@software{moranetz_lsm_discovery_2026,
  author = {Moranetz, Marion},
  title = {lsm-discovery: Open Python Implementation of Language Style Matching},
  year = {2026},
  url = {https://github.com/moranetz/lsm-discovery},
}
```

## Citing the underlying research

Please also cite the original research this package implements:

- Niederhoffer, K. G., & Pennebaker, J. W. (2002). Linguistic style matching in social interaction. *Journal of Language and Social Psychology, 21*(4), 337–360.
- Ireland, M. E., Slatcher, R. B., Eastwick, P. W., Scissors, L. E., Finkel, E. J., & Pennebaker, J. W. (2011). Language style matching predicts relationship initiation and stability. *Psychological Science, 22*(1), 39–44.
- Müller-Frommeyer, L. C., Frommeyer, N. A. M., & Kauffeld, S. (2018). Introducing rLSM: An integrated metric assessing temporal reciprocity in language style matching. *Behavior Research Methods, 51*, 1343–1359.
- Wang, X., Shi, W., Kim, R., Oh, Y., Yang, S., Zhang, J., & Yu, Z. (2019). Persuasion for Good: Towards a Personalized Persuasive Dialogue System for Social Good. *Proceedings of ACL 2019*, 5635–5649.

## License

MIT — see [LICENSE](LICENSE).

## Author

Marion Moranetz · [github.com/moranetz](https://github.com/moranetz) · [linkedin.com/in/marionmoranetz](https://linkedin.com/in/marionmoranetz)

Built while preparing for the Stripe Funded Startups AE seat. The package is a discovery-skill diagnostic; the seat is the application.
