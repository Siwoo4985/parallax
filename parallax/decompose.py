"""Claim decomposition — splitting a task into atomic, independently checkable
propositions.

Verification is only meaningful at the level of atomic claims: "Paris is the
capital of France and has 20 million residents" is one sentence but two claims,
and a panel should be able to accept the first while refuting the second.

The default decomposer is a dependency-free heuristic (sentence + clause
splitting) so Parallax runs offline. For higher-quality decomposition you can
pass any ``Callable[[str], list[str]]`` — including one backed by an LLM — via
``decomposer=``.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from .types import Claim

Decomposer = Callable[[str], list[str]]

# Split on sentence terminators and common list separators, keeping it simple
# and language-tolerant rather than clever.
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|[\n\r]+|(?:^|\s)[-*•]\s+")
_CONJUNCTION_SPLIT = re.compile(r"\s+;\s+")
_TRIVIAL = re.compile(r"^\W*$")


def atomic_claims(
    task: str,
    *,
    decomposer: Decomposer | None = None,
    max_claims: int = 12,
) -> list[Claim]:
    """Break ``task`` into a list of :class:`Claim` objects.

    If ``decomposer`` is given it is trusted to return claim strings; otherwise
    the built-in heuristic splitter is used.
    """
    task = (task or "").strip()
    if not task:
        return []

    raw = decomposer(task) if decomposer else _heuristic_split(task)
    claims: list[Claim] = []
    for i, text in enumerate(raw[:max_claims], start=1):
        text = text.strip()
        if not text or _TRIVIAL.match(text):
            continue
        claims.append(Claim(id=f"c{i}", text=text, context=task if len(raw) > 1 else ""))

    # A task with no separable structure is itself a single claim.
    if not claims:
        claims.append(Claim(id="c1", text=task))
    return claims


def single_claim(task: str) -> list[Claim]:
    """Treat the whole task as one claim (skip decomposition)."""
    return [Claim(id="c1", text=task.strip())]


def _heuristic_split(task: str) -> list[str]:
    pieces: list[str] = []
    for sentence in _SENTENCE_SPLIT.split(task):
        if sentence is None:
            continue
        for clause in _CONJUNCTION_SPLIT.split(sentence):
            clause = clause.strip()
            if clause and not _TRIVIAL.match(clause):
                pieces.append(clause)
    return pieces or [task]
