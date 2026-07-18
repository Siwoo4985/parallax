"""The panel — a set of providers queried in parallel about one claim.

A resilient panel treats a failing provider as an *abstaining* panelist, not a
fatal error: if Claude times out, the run continues with GPT and the open model,
and the ledger records that Claude did not answer. This keeps a multi-provider
system from being only as reliable as its flakiest vendor.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed

from .providers.base import Provider
from .types import Attestation, Claim, Verdict


class Panel:
    def __init__(self, providers: list[Provider], *, max_workers: int | None = None):
        if not providers:
            raise ValueError("a panel needs at least one provider")
        self.providers = list(providers)
        self._max_workers = max_workers or len(self.providers)

    @property
    def members(self) -> list[str]:
        return [f"{p.family}:{p.name}" for p in self.providers]

    def attest(
        self,
        claim: Claim,
        *,
        peer_rationales: list[str] | None = None,
        round: int = 0,
    ) -> list[Attestation]:
        """Query every panelist about ``claim`` concurrently."""
        results: list[Attestation] = []
        with ThreadPoolExecutor(max_workers=self._max_workers) as pool:
            futures = {
                pool.submit(
                    self._safe_attest, p, claim, peer_rationales, round
                ): p
                for p in self.providers
            }
            for future in as_completed(futures):
                results.append(future.result())
        # Deterministic ordering (providers finish out of order under threads).
        order = {id(p): i for i, p in enumerate(self.providers)}
        results.sort(key=lambda a: order.get(_provider_key(a, self.providers), 0))
        return results

    @staticmethod
    def _safe_attest(
        provider: Provider,
        claim: Claim,
        peer_rationales: list[str] | None,
        round: int,
    ) -> Attestation:
        try:
            return provider.attest(
                claim, peer_rationales=peer_rationales, round=round
            )
        except Exception as exc:  # noqa: BLE001 - a bad panelist must not kill the run
            return Attestation(
                claim_id=claim.id,
                model=provider.name,
                provider=provider.family,
                verdict=Verdict.UNCERTAIN,
                confidence=0.0,
                rationale=f"provider error: {type(exc).__name__}: {exc}",
                round=round,
            )


def _provider_key(att: Attestation, providers: list[Provider]) -> int:
    for p in providers:
        if p.name == att.model and p.family == att.provider:
            return id(p)
    return 0
