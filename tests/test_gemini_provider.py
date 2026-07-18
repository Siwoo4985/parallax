"""Tests for the Gemini provider adapter using a fake client (no network)."""

from __future__ import annotations

from parallax.providers import GeminiProvider
from parallax.types import Attestation, Claim, Verdict


def _fake_client(response_text: str):
    """Create a minimal fake google-generativeai client that returns response_text."""

    class FakeResponse:
        def __init__(self, text: str):
            self.text = text

    class FakeModel:
        def __init__(self, text: str):
            self._text = text

        def generate_content(self, contents, generation_config=None):  # noqa: ARG002
            return FakeResponse(self._text)

    return FakeModel(response_text)


class TestGeminiProvider:
    """Verify GeminiProvider works with an injected fake client."""

    def test_supports_valid_json_response(self):
        provider = GeminiProvider(
            model="gemini-1.5-pro",
            client=_fake_client(
                '{"verdict": "support", "confidence": 0.92, "rationale": "clear evidence"}'
            ),
        )
        claim = Claim(id="c1", text="Water boils at 100°C at sea level.")
        result = provider.attest(claim)

        assert isinstance(result, Attestation)
        assert result.claim_id == "c1"
        assert result.model == "gemini-1.5-pro"
        assert result.provider == "gemini"
        assert result.verdict is Verdict.SUPPORT
        assert result.confidence == 0.92
        assert result.rationale == "clear evidence"
        assert result.round == 0
        assert result.latency_ms is not None
        assert result.latency_ms >= 0

    def test_refute_verdict(self):
        provider = GeminiProvider(
            model="gemini-1.5-flash",
            client=_fake_client(
                '{"verdict": "refute", "confidence": 0.85, "rationale": "incorrect claim"}'
            ),
        )
        claim = Claim(id="c2", text="The moon is made of cheese.")
        result = provider.attest(claim)

        assert result.verdict is Verdict.REFUTE
        assert result.confidence == 0.85
        assert result.rationale == "incorrect claim"

    def test_uncertain_verdict(self):
        provider = GeminiProvider(
            model="gemini-1.5-pro",
            client=_fake_client(
                '{"verdict": "uncertain", "confidence": 0.15, "rationale": "insufficient info"}'
            ),
        )
        claim = Claim(id="c3", text="Unknown fact about obscure topic.")
        result = provider.attest(claim)

        assert result.verdict is Verdict.UNCERTAIN
        assert result.confidence == 0.15

    def test_parses_markdown_wrapped_json(self):
        """Models often wrap JSON in ```json fences."""
        provider = GeminiProvider(
            model="gemini-1.5-pro",
            client=_fake_client(
                '```json\n{"verdict": "support", "confidence": 0.88, "rationale": "wrapped"}\n```'
            ),
        )
        claim = Claim(id="c4", text="Test claim.")
        result = provider.attest(claim)

        assert result.verdict is Verdict.SUPPORT
        assert result.confidence == 0.88

    def test_cross_examination_round(self):
        provider = GeminiProvider(
            model="gemini-1.5-pro",
            client=_fake_client(
                '{"verdict": "support", "confidence": 0.9, "rationale": "reconsidered"}'
            ),
        )
        claim = Claim(id="c5", text="Test claim with peer input.")
        result = provider.attest(claim, peer_rationales=["other panelist doubted it"], round=1)

        assert result.round == 1
        assert result.verdict is Verdict.SUPPORT

    def test_raw_response_stored(self):
        raw = '{"verdict": "support", "confidence": 0.99, "rationale": "definitely true"}'
        provider = GeminiProvider(model="gemini-1.5-pro", client=_fake_client(raw))
        claim = Claim(id="c6", text="Test.")
        result = provider.attest(claim)

        assert result.raw is not None
        assert result.raw["text"] == raw