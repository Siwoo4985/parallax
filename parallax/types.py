"""Core data types for the Parallax Protocol.

Everything Parallax produces is JSON-serializable so that a *provenance ledger*
can be stored, diffed, audited, and replayed. There are no third-party
dependencies here on purpose: the type layer is the stable contract that
providers and policies are written against.
"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Verdict(str, Enum):
    """A panelist's stance on a single atomic claim."""

    SUPPORT = "support"
    REFUTE = "refute"
    UNCERTAIN = "uncertain"

    @property
    def is_committal(self) -> bool:
        return self is not Verdict.UNCERTAIN


class Decision(str, Enum):
    """The engine's final resolution for a claim, after applying policy."""

    ACCEPT = "accept"            # panel agreed with sufficient confidence
    REJECT = "reject"            # panel agreed the claim is false
    ABSTAIN = "abstain"          # too much divergence / too little confidence
    ESCALATE = "escalate"        # abstain *and* flag for a human reviewer


@dataclass(frozen=True)
class Claim:
    """An atomic, independently checkable proposition."""

    id: str
    text: str
    # Free-form context carried from the original task (source sentence, etc.).
    context: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Attestation:
    """One model's answer about one claim.

    This is the atomic unit of evidence in Parallax. `confidence` is the
    model's *self-reported* probability that its verdict is correct; Parallax
    never trusts it blindly — it is only one input to calibration.
    """

    claim_id: str
    model: str
    provider: str
    verdict: Verdict
    confidence: float
    rationale: str = ""
    # Round 0 = independent; round 1+ = post cross-examination.
    round: int = 0
    latency_ms: float | None = None
    raw: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(
                f"confidence must be in [0, 1], got {self.confidence!r}"
            )

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["verdict"] = self.verdict.value
        return d


@dataclass
class ClaimResult:
    """The adjudicated outcome for a single claim, with full evidence."""

    claim: Claim
    attestations: list[Attestation]
    decision: Decision
    verdict: Verdict
    # Calibrated confidence in [0, 1] — Parallax's number, not any one model's.
    confidence: float
    # Normalized divergence index in [0, 1]: 0 = unanimous, 1 = maximally split.
    divergence: float
    policy: str
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "claim": self.claim.to_dict(),
            "attestations": [a.to_dict() for a in self.attestations],
            "decision": self.decision.value,
            "verdict": self.verdict.value,
            "confidence": round(self.confidence, 4),
            "divergence": round(self.divergence, 4),
            "policy": self.policy,
            "notes": self.notes,
        }


@dataclass
class ProvenanceLedger:
    """The complete, auditable record of a Parallax run.

    A ledger answers, for every claim: which models attested, what each said,
    how much they diverged, what Parallax decided, and why. It is the artifact
    you keep — not the prose answer.
    """

    task: str
    results: list[ClaimResult]
    panel: list[str]
    protocol_version: str
    created_at: float = field(default_factory=time.time)
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def escalations(self) -> list[ClaimResult]:
        return [r for r in self.results if r.decision is Decision.ESCALATE]

    @property
    def mean_confidence(self) -> float:
        if not self.results:
            return 0.0
        return sum(r.confidence for r in self.results) / len(self.results)

    @property
    def contested_claims(self) -> list[ClaimResult]:
        """Claims where the panel meaningfully split — Parallax's headline output."""
        return sorted(
            (r for r in self.results if r.divergence > 0.0),
            key=lambda r: r.divergence,
            reverse=True,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "task": self.task,
            "protocol_version": self.protocol_version,
            "created_at": self.created_at,
            "panel": self.panel,
            "mean_confidence": round(self.mean_confidence, 4),
            "results": [r.to_dict() for r in self.results],
            "meta": self.meta,
        }
