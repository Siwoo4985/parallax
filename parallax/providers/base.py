"""Provider interface.

A *provider* wraps a single model behind one method: given a claim (and,
optionally, the rationales other panelists gave in a previous round), return an
:class:`~parallax.types.Attestation`. Everything provider-specific — auth,
retries, JSON coaxing — lives behind this boundary so the engine stays
model-agnostic.
"""

from __future__ import annotations

import abc

from ..types import Attestation, Claim

# The instruction every panelist receives. Kept here (not in each adapter) so
# the *protocol* is identical across providers — that is what makes divergence
# meaningful rather than an artifact of different prompts.
ATTESTATION_SYSTEM_PROMPT = """\
You are a panelist in an adversarial verification panel. You will be shown a \
single atomic claim. Judge ONLY that claim on its factual accuracy.

Respond with a compact JSON object and nothing else:
{
  "verdict": "support" | "refute" | "uncertain",
  "confidence": <float 0.0-1.0>,
  "rationale": "<one or two sentences>"
}

Rules:
- "support" = the claim is true. "refute" = the claim is false.
- "uncertain" = you genuinely cannot tell; do not guess to appear decisive.
- confidence is the probability YOUR verdict is correct. Be calibrated: reserve
  >0.9 for claims you could defend against an expert.
- Judge the claim as written. Do not answer a nearby easier question.
"""


class Provider(abc.ABC):
    """Base class for a single-model panelist."""

    #: Human-readable model id, e.g. "claude-sonnet-5". Used as ledger key.
    name: str = "unknown"
    #: Provider family, e.g. "anthropic", "openai", "mock".
    family: str = "unknown"

    @abc.abstractmethod
    def attest(
        self,
        claim: Claim,
        *,
        peer_rationales: list[str] | None = None,
        round: int = 0,
    ) -> Attestation:
        """Return this model's attestation for ``claim``.

        ``peer_rationales`` are anonymized rationales from other panelists in a
        prior round; when present the model is being asked to *reconsider* in
        light of dissent (the cross-examination round).
        """
        raise NotImplementedError

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"<{type(self).__name__} {self.family}:{self.name}>"


def build_user_prompt(
    claim: Claim,
    peer_rationales: list[str] | None = None,
) -> str:
    """Render the shared user-turn text for a claim (provider-independent)."""
    parts = []
    if claim.context:
        parts.append(f"Context: {claim.context}")
    parts.append(f"Claim: {claim.text}")
    if peer_rationales:
        joined = "\n".join(f"- {r}" for r in peer_rationales if r)
        parts.append(
            "Other panelists disagreed with each other. Their (anonymized) "
            "reasoning:\n" + joined + "\n\nReconsider the claim. You may keep "
            "or change your verdict; explain briefly."
        )
    return "\n\n".join(parts)
