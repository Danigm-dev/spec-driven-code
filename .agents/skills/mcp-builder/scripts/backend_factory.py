# ABOUTME: Selects the evaluation backend implementation for the MCP evaluation harness.
# ABOUTME: Keeps runtime-specific adapters isolated behind a tiny factory interface.
from __future__ import annotations

SUPPORTED_BACKENDS = ("anthropic", "codex", "opencode")


def create_backend(name: str, model: str):
    if name == "anthropic":
        from anthropic_backend import AnthropicBackend

        return AnthropicBackend(model)
    if name == "codex":
        from codex_backend import CodexBackend

        return CodexBackend(model)
    if name == "opencode":
        from opencode_backend import OpenCodeBackend

        return OpenCodeBackend(model)
    raise ValueError(
        f"Unsupported evaluation backend: {name}. Supported backends: {', '.join(SUPPORTED_BACKENDS)}"
    )
