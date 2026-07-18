"""OpenAI-compatible panelist adapter.

Works with OpenAI directly and with any OpenAI-compatible endpoint — Groq,
Together, OpenRouter, vLLM, Ollama — by passing ``base_url``. That single knob
is how Parallax puts an *open-weights* model on the same panel as Claude and
GPT, so the disagreement signal spans providers *and* the open ecosystem.

The ``openai`` SDK is an optional dependency, imported lazily. Install with
``pip install "parallax-llm[openai]"``.
"""

from __future__ import annotations

import os
import time

from ..types import Attestation, Claim
from ._parse import parse_attestation
from .base import ATTESTATION_SYSTEM_PROMPT, Provider, build_user_prompt


class OpenAIProvider(Provider):
    family = "openai"

    def __init__(
        self,
        model: str = "gpt-4o",
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        family: str | None = None,
        max_tokens: int = 512,
        temperature: float = 0.0,
        client: object = None,
    ) -> None:
        self.name = model
        # A custom base_url usually means a non-OpenAI backend; label it so the
        # ledger records the true provider (e.g. "groq", "ollama").
        if family is not None:
            self.family = family
        elif base_url:
            self.family = "openai-compatible"
        self._max_tokens = max_tokens
        self._temperature = temperature
        if client is not None:
            self._client = client
            return
        try:
            import openai  # noqa: PLC0415 (lazy, optional dependency)
        except ImportError as exc:  # pragma: no cover - env dependent
            raise ImportError(
                "OpenAIProvider requires the 'openai' package. "
                'Install it with: pip install "parallax-llm[openai]"'
            ) from exc
        self._client = openai.OpenAI(
            api_key=api_key or os.environ.get("OPENAI_API_KEY"),
            base_url=base_url,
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
        resp = self._client.chat.completions.create(
            model=self.name,
            max_tokens=self._max_tokens,
            temperature=self._temperature,
            messages=[
                {"role": "system", "content": ATTESTATION_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        latency_ms = (time.perf_counter() - started) * 1000.0
        text = resp.choices[0].message.content or ""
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
