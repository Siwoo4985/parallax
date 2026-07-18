"""Shared, defensive parsing of a model's JSON attestation.

Frontier models mostly return clean JSON, but not always: they wrap it in
```json fences, prepend "Sure! ", or emit `0.9` as a string. This module turns
whatever came back into a validated (verdict, confidence, rationale) triple, and
degrades to UNCERTAIN rather than raising — an unparseable panelist should lower
Parallax's confidence, not crash the run.
"""

from __future__ import annotations

import json
import re
from typing import Any

from ..types import Verdict

_JSON_OBJECT = re.compile(r"\{.*\}", re.DOTALL)
_VERDICT_WORD = re.compile(r"\b(support|refute|uncertain)\b", re.IGNORECASE)


def parse_attestation(text: str) -> tuple[Verdict, float, str]:
    """Best-effort extraction of an attestation from raw model output."""
    data = _extract_json(text)
    if data is not None:
        verdict = _coerce_verdict(data.get("verdict"))
        confidence = _coerce_confidence(data.get("confidence"))
        rationale = str(data.get("rationale", "")).strip()
        if verdict is not None:
            return verdict, confidence, rationale

    # No usable JSON — fall back to scanning prose, but distrust it.
    match = _VERDICT_WORD.search(text or "")
    if match:
        return Verdict(match.group(1).lower()), 0.3, (text or "").strip()[:280]
    return Verdict.UNCERTAIN, 0.0, "unparseable response"


def _extract_json(text: str) -> dict[str, Any] | None:
    if not text:
        return None
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        pass
    match = _JSON_OBJECT.search(text)
    if not match:
        return None
    try:
        obj = json.loads(match.group(0))
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        return None


def _coerce_verdict(value: Any) -> Verdict | None:
    if isinstance(value, str):
        try:
            return Verdict(value.strip().lower())
        except ValueError:
            match = _VERDICT_WORD.search(value)
            if match:
                return Verdict(match.group(1).lower())
    return None


def _coerce_confidence(value: Any) -> float:
    try:
        conf = float(value)
    except (TypeError, ValueError):
        return 0.3
    return max(0.0, min(1.0, conf))
