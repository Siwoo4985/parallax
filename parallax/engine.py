"""The Parallax engine — orchestrates the full protocol end to end.

Pipeline for each run:

1. **Decompose** the task into atomic claims.
2. **Attest** — every panelist independently judges each claim (round 0).
3. **Score** divergence.
4. **Cross-examine** — if the panel is split (but not hopelessly), show each
   panelist the anonymized dissent and let it revise (round 1).
5. **Adjudicate** — accept / reject / abstain / escalate per the policy.
6. **Ledger** — record everything.

The output is a :class:`~parallax.types.ProvenanceLedger`: the answer *and* its
receipts.
"""

from __future__ import annotations

from .adjudicate import Policy, adjudicate, needs_cross_examination
from .decompose import Decomposer, atomic_claims, single_claim
from .divergence import score
from .panel import Panel
from .types import ClaimResult, ProvenanceLedger

PROTOCOL_VERSION = "0.1"


class Parallax:
    def __init__(
        self,
        panel: Panel,
        policy: Policy | None = None,
        *,
        max_rounds: int = 1,
        decomposer: Decomposer | None = None,
    ) -> None:
        if max_rounds < 0:
            raise ValueError("max_rounds must be >= 0")
        self.panel = panel
        self.policy = policy or Policy()
        self.max_rounds = max_rounds
        self.decomposer = decomposer

    def run(self, task: str, *, decompose: bool = True) -> ProvenanceLedger:
        claims = (
            atomic_claims(task, decomposer=self.decomposer)
            if decompose
            else single_claim(task)
        )
        results = [self._resolve_claim(c) for c in claims]
        return ProvenanceLedger(
            task=task,
            results=results,
            panel=self.panel.members,
            protocol_version=PROTOCOL_VERSION,
            meta={
                "policy": {
                    "tau_low": self.policy.tau_low,
                    "tau_high": self.policy.tau_high,
                    "c_min": self.policy.c_min,
                },
                "max_rounds": self.max_rounds,
            },
        )

    def _resolve_claim(self, claim) -> ClaimResult:
        attestations = self.panel.attest(claim, round=0)
        report = score(attestations)
        cross_examined = False

        if self.max_rounds > 0 and needs_cross_examination(report, self.policy):
            peer_rationales = [a.rationale for a in attestations if a.rationale]
            revised = self.panel.attest(
                claim, peer_rationales=peer_rationales, round=1
            )
            attestations = attestations + revised
            report = score(revised)  # decide on the post-deliberation round
            cross_examined = True

        decision, policy_label, notes = adjudicate(
            report, self.policy, cross_examined=cross_examined
        )
        notes.append(f"verdict mass: {report.mass}")

        return ClaimResult(
            claim=claim,
            attestations=attestations,
            decision=decision,
            verdict=report.verdict,
            confidence=report.calibrated_confidence,
            divergence=report.divergence,
            policy=policy_label,
            notes=notes,
        )
