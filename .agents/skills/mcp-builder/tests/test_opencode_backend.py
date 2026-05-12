# ABOUTME: Unit tests for the OpenCode evaluation backend helpers.
# ABOUTME: Verifies temporary config generation and JSON event parsing without requiring live OpenCode access.
from __future__ import annotations

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from opencode_backend import (
    build_local_command,
    build_opencode_config,
    extract_structured_output,
    extract_tool_metrics,
    format_structured_response,
    parse_structured_output,
)


class OpenCodeBackendTests(unittest.TestCase):
    def test_build_opencode_config_for_stdio(self) -> None:
        config = build_opencode_config(
            {
                "transport": "stdio",
                "command": "python3",
                "args": ["server.py"],
                "env": {"API_KEY": "secret"},
                "working_dir": "/tmp/workspace",
            }
        )
        server = config["mcp"]["evaluation_target"]
        self.assertEqual(server["type"], "local")
        self.assertEqual(server["command"][0:2], ["bash", "-lc"])
        self.assertEqual(config["permission"]["bash"], "deny")

    def test_build_local_command_wraps_cwd_and_env(self) -> None:
        command = build_local_command(
            {
                "command": "python3",
                "args": ["server.py"],
                "env": {"API_KEY": "secret"},
                "working_dir": "/tmp/workspace",
            }
        )
        self.assertEqual(command[0:2], ["bash", "-lc"])
        self.assertIn("cd /tmp/workspace", command[2])
        self.assertIn("API_KEY=secret", command[2])
        self.assertIn("exec python3 server.py", command[2])

    def test_parse_structured_output_accepts_fenced_json(self) -> None:
        payload = parse_structured_output('```json\n{"response":"42","summary":"s","feedback":"f"}\n```')
        self.assertEqual(payload, {"response": "42", "summary": "s", "feedback": "f"})

    def test_extract_structured_output_reads_text_event(self) -> None:
        output = '\n'.join([
            '{"type":"step_start","part":{"type":"step-start"}}',
            '{"type":"text","part":{"type":"text","text":"```json\\n{\\"response\\":\\"42\\",\\"summary\\":\\"s\\",\\"feedback\\":\\"f\\"}\\n```"}}',
        ])
        payload = extract_structured_output(output)
        self.assertEqual(payload, {"response": "42", "summary": "s", "feedback": "f"})

    def test_extract_tool_metrics_reads_tool_use_events(self) -> None:
        output = '{"type":"tool_use","part":{"tool":"evaluation_target_smoke_answer","state":{"time":{"start":1000,"end":1600}}}}'
        metrics = extract_tool_metrics(output)
        self.assertEqual(metrics["evaluation_target_smoke_answer"]["count"], 1)
        self.assertEqual(metrics["evaluation_target_smoke_answer"]["durations"], [0.6])

    def test_format_structured_response_wraps_tags(self) -> None:
        rendered = format_structured_response({"response": "42", "summary": "s", "feedback": "f"})
        self.assertIn("<response>42</response>", rendered)


if __name__ == "__main__":
    unittest.main()
