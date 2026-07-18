"""Quickstart — runs offline with the mock panel (no API key required).

    python examples/quickstart.py
"""

from __future__ import annotations

from parallax import Panel, Parallax
from parallax.providers import MockProvider


def main() -> None:
    # Three "vantage points" with different dispositions.
    panel = Panel([
        MockProvider("mock-optimist", bias=0.25),
        MockProvider("mock-skeptic", bias=-0.25),
        MockProvider("mock-centrist"),
    ])

    ledger = Parallax(panel).run(
        "The speed of light is constant in a vacuum. "
        "Sound travels faster than light. "
        "Photosynthesis converts sunlight into chemical energy."
    )

    print(f"Task decomposed into {len(ledger.results)} claims.\n")
    for r in ledger.results:
        print(f"[{r.decision.value:8}] conf={r.confidence:.2f} "
              f"Δ={r.divergence:.2f}  {r.claim.text}")

    print("\nMost contested:")
    for r in ledger.contested_claims[:3]:
        print(f"  Δ={r.divergence:.2f}  {r.claim.text}")


if __name__ == "__main__":
    main()
