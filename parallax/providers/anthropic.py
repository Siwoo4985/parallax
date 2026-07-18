"""Anthropic (Claude) panelist adapter.

The ``anthropic`` SDK is an *optional* dependency, imported lazily so that the
core package installs and runs (with mock providers) without it. Install with
``pip install "parallax-llm[anthropic]"``.
"""

from __future__ import annotations

import os
import time

from ..types import Attestation, Claim
from ._parse import parse_attestation
from .base import ATTESTATION_SYSTEM_PROMPT, Provider, build_user_prompt


class AnthropicProvider(Provider):
    family = "anthropic"

    def __init__(
        self,
        model: str = "claude-sonnet-5",
        *,
        api_key: str | None = None,
        max_tokens: int = 512,
        temperature: float = 0.0,
        client: object = None,
    ) -> None:
        self.name = model
        self._max_tokens = max_tokens
        self._temperature = temperature
        if client is not None:
            self._client = client
            return
        try:
            import anthropic  # noqa: PLC0415 (lazy, optional dependency)
        except ImportError as exc:  # pragma: no cover - env dependent
            raise ImportError(
                "AnthropicProvider requires the 'anthropic' package. "
                'Install it with: pip install "parallax-llm[anthropic]"'
            ) from exc
        self._client = anthropic.Anthropic(
            api_key=api_key or os.environ.get("ANTHROPIC_API_KEY")
        )

    def attest(
        self,
        claim: Claim,
        *,
        peer_rationales: list[str] | None = None,
        round: int = 0,
    ) -> Attestation:
        prompt = build_user_prompt(claim, peer_rationales)
        started = time.perf_counter()
        resp = self._client.messages.create(
            model=self.name,
            max_tokens=self._max_tokens,
            temperature=self._temperature,
            system=ATTESTATION_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        latency_ms = (time.perf_counter() - started) * 1000.0
        text = "".join(
            block.text for block in resp.content if getattr(block, "type", None) == "text"
        )
        verdict, confidence, rationale = parse_attestation(text)
        return Attestation(
            claim_id=claim.id,
            model=self.name,
            provider=self.family,
            verdict=verdict,
            confidence=confidence,
            rationale=rationale,
            round=round,
            latency_ms=latency_ms,
            raw={"text": text},
        )
