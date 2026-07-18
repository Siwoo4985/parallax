# Contributing to Parallax

Thanks for considering it. Parallax is young, which means high-leverage
contributions are still lying on the ground. This guide gets you productive fast.

## Setup

```bash
git clone https://github.com/Siwoo4985/parallax
cd parallax
uv venv && source .venv/bin/activate     # or: python -m venv .venv && source .venv/bin/activate
uv pip install -e ".[dev]"               # core + pytest + ruff, no provider SDKs needed
python -m pytest -q                      # runs entirely offline on the mock panel
ruff check .
```

The whole test suite runs without an API key or network — the mock panel is
deterministic. If your change can't be tested against the mock panel, that's
usually a sign the logic should be pushed down into a pure function that can be.

## Good first contributions

- **A new provider adapter** (Gemini, Mistral, Cohere, Bedrock, Vertex…). This
  is the single most valuable thing you can add — every new provider is another
  vantage point. Template below.
- **Adversarial test cases** — claims where you expect a specific decision
  (especially `ESCALATE`) and can script a mock panel to prove it.
- **Roadmap items** — see [ROADMAP.md](ROADMAP.md); comment on an issue to claim.

## Writing a provider adapter

Subclass `Provider` and implement one method. Reuse the shared prompt and parser
so your model is judged on the *same* protocol as every other panelist.

```python
from parallax.providers.base import Provider, ATTESTATION_SYSTEM_PROMPT, build_user_prompt
from parallax.providers._parse import parse_attestation
from parallax.types import Attestation, Claim

class MyProvider(Provider):
    family = "myvendor"

    def __init__(self, model: str, *, client=None):
        self.name = model
        self._client = client or _make_client()   # import the SDK lazily!

    def attest(self, claim: Claim, *, peer_rationales=None, round: int = 0) -> Attestation:
        text = self._client.complete(
            system=ATTESTATION_SYSTEM_PROMPT,
            user=build_user_prompt(claim, peer_rationales),
        )
        verdict, confidence, rationale = parse_attestation(text)
        return Attestation(
            claim_id=claim.id, model=self.name, provider=self.family,
            verdict=verdict, confidence=confidence, rationale=rationale, round=round,
        )
```

Rules for adapters:

1. **Import the SDK lazily** (inside `__init__`/`attest`), never at module top
   level — the core must stay installable with zero dependencies.
2. **Do not change the prompt.** Divergence must reflect the model, not phrasing.
3. **Never raise on a bad response.** `parse_attestation` degrades to
   `uncertain @ 0.0`; keep it that way.
4. Add it to `providers/__init__.py`'s lazy `__getattr__` and cover it with a
   test that injects a fake `client`.

## Style & PR expectations

- `ruff check .` clean; keep line length ≤ 100.
- New behavior comes with a test that runs on the mock panel.
- Keep the layering in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): `types`
  imports nothing third-party; the engine imports no provider SDKs.
- One focused change per PR. Explain the *why*, not just the *what*.

## Conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
