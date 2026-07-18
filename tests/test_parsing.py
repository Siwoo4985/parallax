"""The response parser must be hard to break — models return messy JSON."""

from __future__ import annotations

import pytest

from parallax.providers._parse import parse_attestation
from parallax.types import Verdict


@pytest.mark.parametrize("text,expected", [
    ('{"verdict": "support", "confidence": 0.9, "rationale": "ok"}', Verdict.SUPPORT),
    ('```json\n{"verdict":"refute","confidence":0.7}\n```', Verdict.REFUTE),
    ('Sure! {"verdict": "uncertain", "confidence": 0.2}', Verdict.UNCERTAIN),
    ('The claim seems to REFUTE the evidence.', Verdict.REFUTE),
])
def test_parses_varied_shapes(text, expected):
    verdict, conf, _ = parse_attestation(text)
    assert verdict is expected
    assert 0.0 <= conf <= 1.0


def test_confidence_is_clamped():
    _, conf, _ = parse_attestation('{"verdict":"support","confidence":9.9}')
    assert conf == 1.0


def test_garbage_degrades_to_uncertain_not_crash():
    verdict, conf, _ = parse_attestation("¯\\_(ツ)_/¯")
    assert verdict is Verdict.UNCERTAIN
    assert conf == 0.0


def test_string_confidence_is_coerced():
    _, conf, _ = parse_attestation('{"verdict":"support","confidence":"0.75"}')
    assert conf == 0.75
