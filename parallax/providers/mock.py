"""Deterministic, offline providers for tests, demos, and CI.

`MockProvider` needs no API key and no network. It is deterministic (seeded by
model name + claim text) so runs are reproducible, and it accepts a `script` to
stage specific agreement/disagreement scenarios — which is how the test suite
exercises the divergence and adjudication logic without spending a token.
"""

from __future__ import annotations

import hashlib

from ..types import Attestation, Claim, Verdict
from .base import Provider

# A scripted answer: verdict, confidence, rationale.
ScriptEntry = tuple[Verdict, float, str]


def _seed(*parts: str) -> int:
    h = hashlib.sha256("::".join(parts).encode("utf-8")).hexdigest()
    return int(h[:8], 16)


class MockProvider(Provider):
    """A fake panelist with reproducible behavior.

    Parameters
    ----------
    name, family:
        Ledger identifiers.
    script:
        Optional mapping from claim id *or* claim text to a fixed answer. Use
        this to stage a scenario ("model A supports, model B refutes").
    bias:
        Nudges the deterministic fallback toward SUPPORT (>0) or REFUTE (<0),
        letting you simulate a systematically optimistic or skeptical model.
    """

    def __init__(
        self,
        name: str,
        family: str = "mock",
        *,
        script: dict[str, ScriptEntry] | None = None,
        bias: float = 0.0,
    ) -> None:
        self.name = name
        self.family = family
        self._script = script or {}
        self._bias = bias

    def attest(
        self,
        claim: Claim,
        *,
        peer_rationales: list[str] | None = None,
        round: int = 0,
    ) -> Attestation:
        entry = self._script.get(claim.id) or self._script.get(claim.text)
        if entry is not None:
            verdict, confidence, rationale = entry
        else:
            verdict, confidence, rationale = self._deterministic(claim)

        # In a cross-examination round, a mock model drifts slightly toward the
        # majority to exercise the "dissent resolves" branch, unless scripted.
        if round > 0 and entry is None and peer_rationales:
            confidence = min(1.0, confidence + 0.1)

        return Attestation(
            claim_id=claim.id,
            model=self.name,
            provider=self.family,
            verdict=verdict,
            confidence=confidence,
            rationale=rationale,
            round=round,
            latency_ms=0.0,
        )

    def _deterministic(self, claim: Claim) -> ScriptEntry:
        seed = _seed(self.name, claim.text)
        roll = (seed % 1000) / 1000.0  # in [0, 1)
        roll = max(0.0, min(1.0, roll + self._bias))
        if roll < 0.45:
            verdict = Verdict.SUPPORT
        elif roll < 0.85:
            verdict = Verdict.REFUTE
        else:
            verdict = Verdict.UNCERTAIN
        confidence = 0.5 + ((seed >> 8) % 500) / 1000.0  # [0.5, 1.0)
        return verdict, round(confidence, 3), f"deterministic mock ({self.name})"
