# ABOUTME: Tests runtime detection and structured trigger parsing for the skill-creator CLI adapter.
# ABOUTME: Guards Codex, OpenCode, and Kilo trigger-eval behavior against regressions.
from __future__ import annotations

import os
from pathlib import Path
import unittest
from unittest.mock import patch

from scripts.cli_adapter import detect_runtime_backend, output_shows_trigger


class CliAdapterTests(unittest.TestCase):
    def test_detect_runtime_backend_prefers_codex_env(self) -> None:
        with patch.dict(os.environ, {"CODEX_THREAD_ID": "thread-123"}, clear=True):
            self.assertEqual(detect_runtime_backend(), "codex")

    def test_codex_trigger_uses_structured_command_execution(self) -> None:
        skill_dir = Path("/tmp/demo/.agents/skills/probe-skill")
        skill_file = skill_dir / "SKILL.md"
        output = "\n".join(
            [
                '{"type":"thread.started","thread_id":"abc"}',
                '{"type":"item.completed","item":{"type":"command_execution","command":"/bin/bash -lc \\"sed -n \'1,220p\' /tmp/demo/.agents/skills/probe-skill/SKILL.md\\"","aggregated_output":"..."}}',
            ]
        )
        self.assertTrue(
            output_shows_trigger(
                output,
                backend="codex",
                skill_name="probe-skill",
                skill_dir=skill_dir,
                skill_file=skill_file,
            )
        )

    def test_opencode_trigger_uses_skill_tool_event(self) -> None:
        skill_dir = Path("/tmp/demo/.agents/skills/probe-skill")
        skill_file = skill_dir / "SKILL.md"
        output = (
            '{"type":"tool_use","part":{"tool":"skill","state":{"input":{"name":"probe-skill"},'
            '"metadata":{"name":"probe-skill","dir":"/tmp/demo/.agents/skills/probe-skill"}}}}'
        )
        self.assertTrue(
            output_shows_trigger(
                output,
                backend="opencode",
                skill_name="probe-skill",
                skill_dir=skill_dir,
                skill_file=skill_file,
            )
        )

    def test_kilo_trigger_uses_skill_tool_event(self) -> None:
        skill_dir = Path("/tmp/demo/.agents/skills/probe-skill")
        skill_file = skill_dir / "SKILL.md"
        output = (
            '{"type":"tool_use","part":{"tool":"skill","state":{"input":{"name":"probe-skill"},'
            '"metadata":{"name":"probe-skill","dir":"/tmp/demo/.agents/skills/probe-skill"}}}}'
        )
        self.assertTrue(
            output_shows_trigger(
                output,
                backend="kilo",
                skill_name="probe-skill",
                skill_dir=skill_dir,
                skill_file=skill_file,
            )
        )


if __name__ == "__main__":
    unittest.main()
