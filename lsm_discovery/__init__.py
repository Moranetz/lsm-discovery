"""lsm-discovery — Language Style Matching: how closely two people's small words match.

Open Python implementation of the Pennebaker LSM line of research:
- Niederhoffer & Pennebaker (2002) — the idea of style matching
- Ireland et al. (2011) — classical LSM formula, predictive validation
- Müller-Frommeyer et al. (2018) — rLSM (temporal reciprocity)
- Arnet et al. (2024) — sbLSM (sentence-by-sentence), not implemented yet

The Persuasion For Good replication (Wang et al., 2019, ACL) has not been run yet.
"""

from __future__ import annotations

from lsm_discovery.classical import classical_lsm
from lsm_discovery.function_words import CATEGORIES, FunctionWordCategory
from lsm_discovery.rlsm import rlsm
from lsm_discovery.sblsm import sblsm
from lsm_discovery.score import LSMResult, score

__version__ = "0.1.0"

__all__ = [
    "CATEGORIES",
    "FunctionWordCategory",
    "LSMResult",
    "classical_lsm",
    "rlsm",
    "sblsm",
    "score",
]
