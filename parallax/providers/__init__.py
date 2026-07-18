"""Provider adapters: one class per model family, one interface.

Real providers import their SDKs lazily, so importing this package never
requires ``anthropic``, ``openai``, or ``google-generativeai`` to be installed.
"""

from __future__ import annotations

from .base import Provider
from .mock import MockProvider

__all__ = [
    "Provider",
    "MockProvider",
    "AnthropicProvider",
    "OpenAIProvider",
    "GeminiProvider",
]


def __getattr__(name: str):  # noqa: D401 - lazy attribute loader
    """Lazily expose SDK-backed providers without importing their SDKs eagerly."""
    if name == "AnthropicProvider":
        from .anthropic import AnthropicProvider

        return AnthropicProvider
    if name == "OpenAIProvider":
        from .openai import OpenAIProvider

        return OpenAIProvider
    if name == "GeminiProvider":
        from .gemini import GeminiProvider

        return GeminiProvider
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
