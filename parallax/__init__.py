"""Parallax — a disagreement engine for LLMs.

When frontier models from different providers disagree about a claim, that
disagreement is signal. Parallax runs a claim through a cross-provider *panel*,
scores how much the models diverge, and returns a calibrated answer — or
abstains and escalates to a human — with a full provenance ledger.

Quick start
-----------
>>> from parallax import Parallax, Panel
>>> from parallax.providers import MockProvider
>>> panel = Panel([MockProvider("model-a"), MockProvider("model-b", bias=-0.3)])
>>> ledger = Parallax(panel).run("The Eiffel Tower is in Berlin.")
>>> ledger.results[0].decision.value in {"accept", "reject", "abstain", "escalate"}
True
"""

from __future__ import annotations

from .adjudicate import Policy
from .divergence import DivergenceReport, score
from .engine import PROTOCOL_VERSION, Parallax
from .panel import Panel
from .types import (
    Attestation,
    Claim,
    ClaimResult,
    Decision,
    ProvenanceLedger,
    Verdict,
)

__version__ = "0.1.0"

__all__ = [
    "Parallax",
    "Panel",
    "Policy",
    "score",
    "DivergenceReport",
    "Attestation",
    "Claim",
    "ClaimResult",
    "Decision",
    "ProvenanceLedger",
    "Verdict",
    "PROTOCOL_VERSION",
    "__version__",
]
