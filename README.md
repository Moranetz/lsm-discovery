# lsm-discovery

<img src="docs/match-77.jpg" width="440" alt="Two cross parrots on one perch, each saying YOU ARE NOT HEARING ME. The plate below reads MATCH .77.">

<sub>The end of a made-up argument. All four lines of it, in `tests/test_readme_example.py`, score 0.77 reply by reply.</sub>

People rarely choose words like "the", "to" and "we" on purpose, so researchers have used them to look for rapport. This Python tool compares two speakers' small words in two ways: over the whole conversation, and reply by reply.

The two ways can disagree. In the example here, two people settle on a Tuesday meeting. Taken as a whole they score 0.84, and reply by reply they score 0.51. Then I tried an argument I made up, where each side says "You are not hearing me" and neither will deal. Reply by reply, that scored 0.77.

So a high number says the sentences are built alike. It can't say whether the people like each other. An earlier version also counted some speakers as matching themselves, which could nearly double the result; that's fixed. I'd like to know whether calls that end in a sale score differently. Nobody has run that here yet.

The method is called Language Style Matching (LSM), from James Pennebaker's line of research.

```python
from lsm_discovery import classical_lsm, rlsm, score

a = ["I think we should pick the Tuesday slot.", "It works better with my schedule."]
b = ["Tuesday works for me too.", "I'll send the calendar invite this afternoon."]

classical_lsm(a, b)        # 0.84, whole-conversation frequencies compared once
rlsm(a, b)                 # 0.51, each turn compared with the reply that follows it
score(a, b).score          # 0.51, rlsm is the default method
```

The two lists have to take turns: a, b, a, b. If one person speaks twice in a row, join those lines into one turn first, or every reply after that is compared with the wrong line. Nothing warns you.

Over the whole exchange both speakers use similar amounts of each word class, so classical LSM is high. Turn by turn, each reply shares little with the line before it, so rLSM is low.

## Status

| Piece | State |
|---|---|
| Classical LSM (formula from Ireland et al., 2011) | Implemented, with tests for the formula and edge cases. |
| rLSM (Müller-Frommeyer, Frommeyer & Kauffeld, 2018) | Ported from the [authors' R code](https://github.com/LenaMullerFrommeyer/Introducing-rLSM), tested against hand-computed cases. Not yet checked against the R script's own output. |
| sbLSM (Arnet, Scherer & von Wangenheim, 2024) | `sblsm()` and `score(method="sblsm")` raise `NotImplementedError` until it is ported. |
| Persuasion For Good replication | The notebook in `notebooks/` is the plan, and every code cell in it is still commented out. |
| `score()` confidence interval and interpretation | Both stay empty until the replication exists. |
| PyPI release | The package is not on PyPI, so install it from source. |

## Install

```bash
git clone https://github.com/Moranetz/lsm-discovery
cd lsm-discovery
pip install -e ".[dev]"     # add ,data for the Persuasion For Good loader (ConvoKit)
```

Tested on Python 3.10 to 3.12. The core needs numpy and pandas.

## How it works

Nine function-word categories, from open lists cited in [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md): articles, prepositions, conjunctions, personal pronouns, impersonal pronouns, auxiliary verbs, high-frequency adverbs, negations, quantifiers. The LIWC lexicon is proprietary and is not included.

Per category, similarity is `1 − |freq_a − freq_b| / (freq_a + freq_b + 0.0001)`.

- **Classical** takes each speaker's frequencies over the whole conversation and averages the nine similarities.
- **rLSM** interleaves the turns, compares each turn with the next turn by the other speaker, and averages every pair-category score. As in the R reference, a category neither turn used, or one the first turn did not use, is left out. When one speaker has more turns, their extra turns follow their own turn and are skipped. Earlier versions scored those as a speaker matching themselves, which could nearly double the result.

## Verification

`pytest` runs 67 tests: the word lists, tokenizer, classical formula, rLSM's missing-value rules against hand-computed values, the same-speaker skip, `score()` dispatch, and conversations with nothing to compare, which raise an error instead of a number. `ruff check lsm_discovery tests` is clean. GitHub Actions runs both on Python 3.10, 3.11 and 3.12 on every push to main.

## Use on sales calls

This applies to discovery calls only as a hypothesis until the replication runs. The plan: score won and lost deals' transcripts with rLSM and compare. The practitioner side of that lives in [ae-playbook](https://github.com/Moranetz/ae-playbook) ([`discovery/framework.md`](https://github.com/Moranetz/ae-playbook/blob/main/discovery/framework.md)), and the question of whether rapport signals hold up in sales research at all lives in [closing-evidence-atlas](https://github.com/Moranetz/closing-evidence-atlas).

## Citing

```bibtex
@software{moranetz_lsm_discovery_2026,
  author = {Moranetz, Marion},
  title = {lsm-discovery: Open Python Implementation of Language Style Matching},
  year = {2026},
  url = {https://github.com/Moranetz/lsm-discovery},
}
```

The research it implements:

- Niederhoffer, K. G., & Pennebaker, J. W. (2002). Linguistic style matching in social interaction. *Journal of Language and Social Psychology, 21*(4), 337–360.
- Ireland, M. E., Slatcher, R. B., Eastwick, P. W., Scissors, L. E., Finkel, E. J., & Pennebaker, J. W. (2011). Language style matching predicts relationship initiation and stability. *Psychological Science, 22*(1), 39–44.
- Müller-Frommeyer, L. C., Frommeyer, N. A. M., & Kauffeld, S. (2018). Introducing rLSM: An integrated metric assessing temporal reciprocity in language style matching. *Behavior Research Methods, 51*, 1343–1359.
- Wang, X., Shi, W., Kim, R., Oh, Y., Yang, S., Zhang, J., & Yu, Z. (2019). Persuasion for Good: Towards a Personalized Persuasive Dialogue System for Social Good. *Proceedings of ACL 2019*, 5635–5649.

## License

The code is MIT licensed; see [LICENSE](LICENSE).

## Author

Marion Moranetz · [github.com/Moranetz](https://github.com/Moranetz) · [linkedin.com/in/moranetz](https://linkedin.com/in/moranetz)
