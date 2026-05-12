# ABOUTME: Anthropic-only backend adapter for the bundled MCP evaluation harness.
# ABOUTME: Isolates vendor-specific message creation so the skill stays CLI-agnostic elsewhere.
from __future__ import annotations

class AnthropicBackend:
    """Thin wrapper around the Anthropic Messages API used by the harness."""

    def __init__(self, model: str):
        from anthropic import Anthropic

        self.client = Anthropic()
        self.model = model or "claude-3-7-sonnet-20250219"

    def create_message(self, *, system: str, messages: list[dict], tools: list[dict]):
        return self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=system,
            messages=messages,
            tools=tools,
        )
