"""Adjudication policy — mapping a divergence report to a decision.

This is deliberately a small, transparent, *configurable* rule set rather than a
learned black box: in high-stakes use you must be able to explain why Parallax
accepted, abstained, or escalated a claim. Every decision records the policy
label that produced it.

Thresholds (all overridable per run):

* ``tau_low``   — at or below this divergence the panel is "aligned".
* ``tau_high``  — at or above this divergence models actively conflict → escalate.
* ``c_min``     — minimum calibrated confidence required to commit to a verdict.
"""

from __future__ import annotations

from dataclasses import dataclass

from .divergence import DivergenceReport
from .types import Decision, Verdict


@dataclass(frozen=True)
class Policy:
    tau_low: float = 0.35
    tau_high: float = 0.75
    c_min: float = 0.60

    def __post_init__(self) -> None:
        if not 0.0 <= self.tau_low <= self.tau_high <= 1.0:
            raise ValueError("require 0 <= tau_low <= tau_high <= 1")
        if not 0.0 <= self.c_min <= 1.0:
            raise ValueError("c_min must be in [0, 1]")


def adjudicate(
    report: DivergenceReport,
    policy: Policy,
    *,
    cross_examined: bool = False,
) -> tuple[Decision, str, list[str]]:
    """Return ``(decision, policy_label, notes)`` for a scored claim."""
    d = report.divergence
    c = report.calibrated_confidence
    notes: list[str] = []
    suffix = "+xexam" if cross_examined else ""

    # The panel's shared position is "we don't know."
    if report.verdict is Verdict.UNCERTAIN:
        notes.append("panel majority is uncertain")
        return Decision.ABSTAIN, f"unanimous-uncertain{suffix}", notes

    # Active, high conviction conflict — the signal Parallax exists to surface.
    if d >= policy.tau_high:
        notes.append(
            f"divergence {d:.2f} >= tau_high {policy.tau_high:.2f}: "
            "models conflict; routing to human review"
        )
        return Decision.ESCALATE, f"high-divergence{suffix}", notes

    # Aligned and confident enough to commit.
    if d <= policy.tau_low and c >= policy.c_min:
        decision = Decision.ACCEPT if report.verdict is Verdict.SUPPORT else Decision.REJECT
        notes.append(
            f"aligned (d={d:.2f} <= {policy.tau_low:.2f}) and "
            f"confident (C={c:.2f} >= {policy.c_min:.2f})"
        )
        return decision, f"aligned-confident{suffix}", notes

    # Everything else: not confident enough, or a middling split.
    reason = (
        f"low calibrated confidence (C={c:.2f} < {policy.c_min:.2f})"
        if c < policy.c_min
        else f"unresolved divergence (d={d:.2f})"
    )
    notes.append(reason)
    return Decision.ABSTAIN, f"insufficient-support{suffix}", notes


def needs_cross_examination(report: DivergenceReport, policy: Policy) -> bool:
    """A middling split (between the two thresholds) is worth a second round."""
    return policy.tau_low < report.divergence < policy.tau_high
