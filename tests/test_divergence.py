"""Divergence scoring is the mathematical core — test its edges directly."""

from __future__ import annotations

import math

from parallax.divergence import score
from parallax.types import Attestation, Verdict


def att(model: str, verdict: Verdict, conf: float) -> Attestation:
    return Attestation(
        claim_id="c1", model=model, provider="test", verdict=verdict, confidence=conf
    )


def test_unanimous_support_is_zero_divergence_high_confidence():
    report = score([
        att("a", Verdict.SUPPORT, 0.9),
        att("b", Verdict.SUPPORT, 0.8),
        att("c", Verdict.SUPPORT, 0.85),
    ])
    assert report.verdict is Verdict.SUPPORT
    assert report.divergence == 0.0
    assert report.calibrated_confidence > 0.8


def test_even_split_is_maximal_divergence():
    report = score([
        att("a", Verdict.SUPPORT, 0.9),
        att("b", Verdict.REFUTE, 0.9),
    ])
    # Two equal, opposite, equally-confident votes → high entropy.
    assert report.divergence > 0.6
    # Calibrated confidence must be dragged well below either model's 0.9.
    assert report.calibrated_confidence < 0.5


def test_confidence_weighting_dampens_a_timid_dissent():
    strong = score([
        att("a", Verdict.SUPPORT, 0.95),
        att("b", Verdict.REFUTE, 0.95),
    ])
    timid = score([
        att("a", Verdict.SUPPORT, 0.95),
        att("b", Verdict.REFUTE, 0.10),
    ])
    # A low-confidence dissent should register as *less* divergence than an
    # equally-loud one.
    assert timid.divergence < strong.divergence
    assert timid.verdict is Verdict.SUPPORT


def test_unanimous_uncertainty_is_low_divergence_low_confidence():
    report = score([
        att("a", Verdict.UNCERTAIN, 0.2),
        att("b", Verdict.UNCERTAIN, 0.1),
    ])
    assert report.verdict is Verdict.UNCERTAIN
    assert report.divergence == 0.0        # they agree...
    assert report.calibrated_confidence < 0.3  # ...that they don't know


def test_divergence_is_bounded():
    report = score([
        att("a", Verdict.SUPPORT, 0.5),
        att("b", Verdict.REFUTE, 0.5),
        att("c", Verdict.UNCERTAIN, 0.5),
    ])
    assert 0.0 <= report.divergence <= 1.0
    # Perfect three-way split approaches the theoretical maximum.
    assert report.divergence == 1.0 or math.isclose(report.divergence, 1.0, abs_tol=1e-9)
