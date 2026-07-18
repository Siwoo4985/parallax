"""``parallax`` command-line interface.

Runs out of the box with zero configuration: with no API keys set it spins up a
deterministic mock panel so you can see the protocol work offline. Set
``ANTHROPIC_API_KEY`` and/or ``OPENAI_API_KEY`` (or pass ``--provider``) to
convene a real cross-provider panel.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from . import __version__
from .adjudicate import Policy
from .engine import Parallax
from .panel import Panel
from .providers import MockProvider
from .types import Decision, ProvenanceLedger

_DECISION_GLYPH = {
    Decision.ACCEPT: "✓ ACCEPT",
    Decision.REJECT: "✗ REJECT",
    Decision.ABSTAIN: "~ ABSTAIN",
    Decision.ESCALATE: "! ESCALATE",
}


def build_panel(args: argparse.Namespace) -> Panel:
    """Assemble a panel from CLI flags and the environment."""
    providers: list = []
    if not args.mock:
        if os.environ.get("ANTHROPIC_API_KEY"):
            from .providers import AnthropicProvider

            providers.append(AnthropicProvider(args.anthropic_model))
        if os.environ.get("OPENAI_API_KEY"):
            from .providers import OpenAIProvider

            providers.append(OpenAIProvider(args.openai_model))

    if not providers:
        if not args.mock:
            print(
                "[parallax] no API keys found — using a mock panel. "
                "Set ANTHROPIC_API_KEY / OPENAI_API_KEY for a real panel.",
                file=sys.stderr,
            )
        providers = [
            MockProvider("mock-optimist", bias=0.25),
            MockProvider("mock-skeptic", bias=-0.25),
            MockProvider("mock-centrist"),
        ]
    return Panel(providers)


def render(ledger: ProvenanceLedger) -> str:
    lines = []
    lines.append(f"Task: {ledger.task}")
    lines.append(f"Panel: {', '.join(ledger.panel)}")
    lines.append(f"Protocol v{ledger.protocol_version} · "
                 f"mean confidence {ledger.mean_confidence:.2f}")
    lines.append("-" * 64)
    for r in ledger.results:
        glyph = _DECISION_GLYPH.get(r.decision, r.decision.value)
        lines.append(f"{glyph}  [{r.verdict.value}]  conf={r.confidence:.2f}  "
                     f"divergence={r.divergence:.2f}")
        lines.append(f"    claim: {r.claim.text}")
        for a in r.attestations:
            lines.append(
                f"      · {a.provider}:{a.model} (r{a.round}) "
                f"{a.verdict.value} @ {a.confidence:.2f}"
            )
        if r.decision is Decision.ESCALATE:
            lines.append("      >> models conflict — human review required")
        lines.append("")
    contested = ledger.contested_claims
    if contested:
        lines.append("Most contested claims:")
        for r in contested[:3]:
            lines.append(f"  - ({r.divergence:.2f}) {r.claim.text}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="parallax",
        description="A disagreement engine for LLMs.",
    )
    parser.add_argument("--version", action="version", version=f"parallax {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    verify = sub.add_parser("verify", help="run a task through the panel")
    verify.add_argument("task", help="the statement or task to verify")
    verify.add_argument("--json", action="store_true", help="emit the raw ledger as JSON")
    verify.add_argument("--mock", action="store_true", help="force the offline mock panel")
    verify.add_argument("--no-decompose", action="store_true",
                        help="treat the whole task as a single claim")
    verify.add_argument("--anthropic-model", default="claude-sonnet-5")
    verify.add_argument("--openai-model", default="gpt-4o")
    verify.add_argument("--tau-low", type=float, default=0.35)
    verify.add_argument("--tau-high", type=float, default=0.75)
    verify.add_argument("--c-min", type=float, default=0.60)
    verify.add_argument("--rounds", type=int, default=1,
                        help="max cross-examination rounds (0 disables)")

    args = parser.parse_args(argv)

    if args.command == "verify":
        panel = build_panel(args)
        policy = Policy(tau_low=args.tau_low, tau_high=args.tau_high, c_min=args.c_min)
        engine = Parallax(panel, policy, max_rounds=args.rounds)
        ledger = engine.run(args.task, decompose=not args.no_decompose)
        if args.json:
            print(json.dumps(ledger.to_dict(), indent=2))
        else:
            print(render(ledger))
        # Non-zero exit if anything needs a human — useful in CI/guardrail use.
        return 1 if ledger.escalations else 0

    parser.print_help()
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
