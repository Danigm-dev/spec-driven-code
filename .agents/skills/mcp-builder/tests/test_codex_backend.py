# ABOUTME: Unit tests for the Codex evaluation backend helpers.
# ABOUTME: Verifies config generation and JSONL parsing without requiring live Codex or MCP access.
from __future__ import annotations

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from codex_backend import (
    build_bearer_token_env_var_name,
    build_codex_config_args,
    build_codex_process_env,
    build_output_schema,
    extract_last_agent_message,
    extract_tool_metrics,
    format_structured_response,
    parse_structured_output,
)


class CodexBackendTests(unittest.TestCase):
    def test_build_stdio_config_args_include_cwd_and_env(self) -> None:
        args = build_codex_config_args(
            {
                "transport": "stdio",
                "command": "python",
                "args": ["server.py", "--flag"],
                "env": {"API_KEY": "secret"},
                "working_dir": "/tmp/workspace",
            }
        )
        joined = " ".join(args)
        self.assertIn('mcp_servers.evaluation_target.command="python"', joined)
        self.assertIn('mcp_servers.evaluation_target.args=["server.py", "--flag"]', joined)
        self.assertIn('mcp_servers.evaluation_target.cwd="/tmp/workspace"', joined)
        self.assertIn('mcp_servers.evaluation_target.env={ API_KEY = "secret" }', joined)

    def test_build_http_config_args_include_url_and_bearer_env_var(self) -> None:
        args = build_codex_config_args(
            {
                "transport": "http",
                "url": "https://example.com/mcp",
                "headers": {"Authorization": "Bearer token"},
                "working_dir": "/tmp/workspace",
            }
        )
        joined = " ".join(args)
        self.assertIn('mcp_servers.evaluation_target.url="https://example.com/mcp"', joined)
        self.assertIn(
            f'mcp_servers.evaluation_target.bearer_token_env_var="{build_bearer_token_env_var_name("evaluation_target")}"',
            joined,
        )

    def test_build_http_process_env_extracts_bearer_token(self) -> None:
        env = build_codex_process_env(
            {
                "transport": "http",
                "headers": {"Authorization": "Bearer token"},
            }
        )
        self.assertEqual(env, {build_bearer_token_env_var_name("evaluation_target"): "token"})

    def test_extract_tool_metrics_from_jsonl(self) -> None:
        output = "\n".join(
            [
                '{"type":"item.started","item":{"type":"mcp_tool_call","tool_name":"search"}}',
                '{"type":"item.completed","item":{"type":"mcp_tool_call","tool_name":"search","duration_ms":1200}}',
                '{"type":"item.completed","item":{"type":"agent_message","text":"done"}}',
            ]
        )
        metrics = extract_tool_metrics(output)
        self.assertEqual(metrics["search"]["count"], 1)
        self.assertEqual(metrics["search"]["durations"], [1.2])

    def test_extract_last_agent_message_uses_completed_agent_message(self) -> None:
        output = "\n".join(
            [
                '{"type":"item.completed","item":{"type":"agent_message","text":"first"}}',
                '{"type":"item.completed","item":{"type":"agent_message","text":"second"}}',
            ]
        )
        self.assertEqual(extract_last_agent_message(output), "second")

    def test_output_schema_requires_response_summary_feedback(self) -> None:
        schema = build_output_schema()
        self.assertEqual(schema["required"], ["response", "summary", "feedback"])
        self.assertFalse(schema["additionalProperties"])

    def test_parse_structured_output_accepts_json_object(self) -> None:
        payload = parse_structured_output('{"response":"42","summary":"s","feedback":"f"}')
        self.assertEqual(payload, {"response": "42", "summary": "s", "feedback": "f"})

    def test_format_structured_response_wraps_tags_for_report_compat(self) -> None:
        rendered = format_structured_response({"response": "42", "summary": "s", "feedback": "f"})
        self.assertIn("<response>42</response>", rendered)
        self.assertIn("<summary>s</summary>", rendered)
        self.assertIn("<feedback>f</feedback>", rendered)


if __name__ == "__main__":
    unittest.main()
