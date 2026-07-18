"""End-to-end engine behavior, staged with scripted mock panelists."""

from __future__ import annotations

import json

from parallax import Decision, Panel, Parallax, Verdict
from parallax.providers import MockProvider

TASK = "Water boils at 100 degrees Celsius at sea level."


def panel_scripted(*answers):
    """Build a panel where each provider is pinned to one (verdict, conf)."""
    providers = []
    for i, (verdict, conf) in enumerate(answers):
        providers.append(
            MockProvider(f"m{i}", script={TASK: (verdict, conf, f"scripted {i}")})
        )
    return Panel(providers)


def run(panel):
    return Parallax(panel).run(TASK, decompose=False).results[0]


def test_unanimous_support_accepts():
    res = run(panel_scripted(
        (Verdict.SUPPORT, 0.9), (Verdict.SUPPORT, 0.88), (Verdict.SUPPORT, 0.92)
    ))
    assert res.decision is Decision.ACCEPT
    assert res.verdict is Verdict.SUPPORT
    assert res.divergence == 0.0


def test_unanimous_refute_rejects():
    res = run(panel_scripted(
        (Verdict.REFUTE, 0.9), (Verdict.REFUTE, 0.9), (Verdict.REFUTE, 0.9)
    ))
    assert res.decision is Decision.REJECT
    assert res.verdict is Verdict.REFUTE


def test_three_way_split_escalates_to_human():
    res = run(panel_scripted(
        (Verdict.SUPPORT, 0.9), (Verdict.REFUTE, 0.9), (Verdict.UNCERTAIN, 0.9)
    ))
    assert res.decision is Decision.ESCALATE
    assert res.divergence > 0.75


def test_unanimous_uncertain_abstains():
    res = run(panel_scripted(
        (Verdict.UNCERTAIN, 0.3), (Verdict.UNCERTAIN, 0.2)
    ))
    assert res.decision is Decision.ABSTAIN
    assert res.verdict is Verdict.UNCERTAIN


def test_even_two_way_split_does_not_silently_accept():
    # A clean 50/50 conflict must never be reported as a confident answer.
    res = run(panel_scripted((Verdict.SUPPORT, 0.9), (Verdict.REFUTE, 0.9)))
    assert res.decision in {Decision.ABSTAIN, Decision.ESCALATE}
    assert res.confidence < 0.6


def test_cross_examination_round_is_recorded():
    # Between the thresholds → a second round should happen and be in the ledger.
    res = run(panel_scripted((Verdict.SUPPORT, 0.9), (Verdict.REFUTE, 0.7)))
    rounds = {a.round for a in res.attestations}
    assert rounds == {0, 1}


def test_ledger_is_json_serializable():
    ledger = Parallax(panel_scripted(
        (Verdict.SUPPORT, 0.9), (Verdict.SUPPORT, 0.8)
    )).run(TASK, decompose=False)
    blob = json.dumps(ledger.to_dict())
    restored = json.loads(blob)
    assert restored["task"] == TASK
    assert restored["results"][0]["decision"] == "accept"


def test_decomposition_splits_multiple_claims():
    ledger = Parallax(Panel([MockProvider("m0")])).run(
        "Paris is in France. The moon is made of cheese."
    )
    assert len(ledger.results) == 2
