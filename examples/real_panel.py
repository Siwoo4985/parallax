"""A real cross-provider panel: Claude + GPT + an open model on Groq.

Requires keys:

    export ANTHROPIC_API_KEY=sk-ant-...
    export OPENAI_API_KEY=sk-...
    export GROQ_API_KEY=gsk-...          # optional third vantage point
    pip install "parallax-llm[all]"
    python examples/real_panel.py
"""

from __future__ import annotations

import os

from parallax import Panel, Parallax, Policy
from parallax.providers import AnthropicProvider, OpenAIProvider


def main() -> None:
    providers = [
        AnthropicProvider("claude-sonnet-5"),
        OpenAIProvider("gpt-4o"),
    ]
    if os.environ.get("GROQ_API_KEY"):
        providers.append(
            OpenAIProvider(
                "llama-3.3-70b-versatile",
                api_key=os.environ["GROQ_API_KEY"],
                base_url="https://api.groq.com/openai/v1",
                family="groq",
            )
        )

    engine = Parallax(Panel(providers), Policy(c_min=0.7))

    ledger = engine.run(
        "The James Webb Space Telescope orbits the Earth at an altitude of "
        "roughly 550 kilometers, the same as the Hubble Space Telescope."
    )
    # (It doesn't — JWST orbits the Sun-Earth L2 point, ~1.5 million km away.
    #  A good panel should refute or escalate. That's the point.)

    for r in ledger.results:
        print(f"[{r.decision.value}] {r.verdict.value} "
              f"conf={r.confidence:.2f} Δ={r.divergence:.2f}")
        print(f"  {r.claim.text}")
        for a in r.attestations:
            print(f"    {a.provider}:{a.model} (r{a.round}) "
                  f"{a.verdict.value}@{a.confidence:.2f} — {a.rationale[:80]}")


if __name__ == "__main__":
    main()
