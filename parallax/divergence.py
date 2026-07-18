"""Divergence scoring — turning a set of attestations into a single, calibrated
signal.

The central idea of Parallax lives here. Given several panelists' attestations
about one claim, we compute:

* the **divergence index** ``d`` in ``[0, 1]`` — normalized Shannon entropy over
  the *confidence-weighted* verdict distribution. ``0`` = unanimous, ``1`` =
  maximally split. Confidence weighting matters: a low-confidence dissent should
  not look the same as a high-conviction one.
* the **majority verdict** and its confidence-weighted support (``agreement``).
* the **calibrated confidence** ``C = conf_majority * (1 - d)`` — Parallax's own
  number, deliberately *lower* than any single overconfident model when the
  panel is split.

Unanimous uncertainty (everyone says "uncertain") correctly yields ``d = 0`` but
low ``C``: the panel agrees, and what it agrees on is that it does not know.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .types import Attestation, Verdict

# Weight floor so a zero-confidence vote still registers as *a* vote and does not
# vanish from the distribution entirely.
_MIN_MASS = 1e-3
_ALL_VERDICTS = (Verdict.SUPPORT, Verdict.REFUTE, Verdict.UNCERTAIN)
_MAX_ENTROPY = math.log(len(_ALL_VERDICTS))


@dataclass(frozen=True)
class DivergenceReport:
    verdict: Verdict
    agreement: float          # confidence-weighted share of the majority verdict
    divergence: float         # normalized entropy, [0, 1]
    calibrated_confidence: float
    confidence_dispersion: float  # stdev of raw self-reported confidences
    mass: dict[str, float]    # confidence mass per verdict (for the ledger)


def score(attestations: list[Attestation]) -> DivergenceReport:
    """Compute the divergence report for one claim's attestations."""
    if not attestations:
        raise ValueError("cannot score an empty attestation set")

    mass: dict[Verdict, float] = {v: 0.0 for v in _ALL_VERDICTS}
    for a in attestations:
        mass[a.verdict] += max(a.confidence, _MIN_MASS)

    total = sum(mass.values())
    probs = {v: m / total for v, m in mass.items()}

    divergence = _normalized_entropy(probs.values())

    majority = max(mass, key=lambda v: mass[v])
    agreement = mass[majority] / total

    majority_confs = [a.confidence for a in attestations if a.verdict is majority]
    conf_majority = sum(majority_confs) / len(majority_confs) if majority_confs else 0.0
    calibrated = _clamp(conf_majority * (1.0 - divergence))

    return DivergenceReport(
        verdict=majority,
        agreement=agreement,
        divergence=divergence,
        calibrated_confidence=calibrated,
        confidence_dispersion=_stdev([a.confidence for a in attestations]),
        mass={v.value: round(m, 4) for v, m in mass.items()},
    )


def _normalized_entropy(probs) -> float:
    h = 0.0
    for p in probs:
        if p > 0.0:
            h -= p * math.log(p)
    return _clamp(h / _MAX_ENTROPY)


def _stdev(values: list[float]) -> float:
    n = len(values)
    if n < 2:
        return 0.0
    mean = sum(values) / n
    var = sum((x - mean) ** 2 for x in values) / n
    return math.sqrt(var)


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))
