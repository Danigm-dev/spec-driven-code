# ABOUTME: Runs MCP evaluations through OpenCode using a temporary opencode.json config.
# ABOUTME: Parses OpenCode JSON events to recover MCP tool metrics and the final structured answer.
from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
from typing import Any


class OpenCodeBackend:
    """Evaluate MCP tasks through `opencode run` with a temporary config."""

    name = "opencode"

    def __init__(self, model: str | None):
        self.model = model

    def evaluate_task(
        self,
        *,
        question: str,
        system_prompt: str,
        server_config: dict[str, Any],
    ) -> dict[str, Any]:
        with tempfile.TemporaryDirectory(prefix="mcp-builder-opencode-") as tmp_dir:
            workspace = Path(tmp_dir)
            config_path = workspace / "opencode.json"
            config_path.write_text(
                json.dumps(build_opencode_config(server_config), indent=2),
                encoding="utf-8",
            )

            prompt = (
                f"{system_prompt}\n\n"
                "Use the configured MCP tools whenever they help answer the task.\n"
                "Do not inspect local files, environment variables, generated config files, or server implementation code to derive the answer.\n"
                "Do not use shell commands or file-reading tools as a substitute for MCP tool usage.\n"
                "Return exactly one JSON object with string fields response, summary, and feedback.\n\n"
                f"Task:\n{question}\n"
            )

            cmd = [
                "opencode",
                "run",
                "--format",
                "json",
                "--dir",
                str(workspace),
                prompt,
            ]
            if self.model:
                cmd.extend(["-m", self.model])

            env = os.environ.copy()
            env["OPENCODE_CONFIG"] = str(config_path)
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                env=env,
                timeout=900,
            )
            if result.returncode != 0:
                raise RuntimeError(
                    f"opencode run exited {result.returncode}\nstderr: {result.stderr}\nstdout: {result.stdout}"
                )

            parsed_output = extract_structured_output(result.stdout)
            fallback_text = extract_last_text(result.stdout)
            if parsed_output is None and not fallback_text.strip():
                raise RuntimeError("opencode run completed but did not return a usable final payload")

            return {
                "response_text": format_structured_response(parsed_output) if parsed_output is not None else fallback_text,
                "response": parsed_output["response"] if parsed_output is not None else None,
                "summary": parsed_output["summary"] if parsed_output is not None else None,
                "feedback": parsed_output["feedback"] if parsed_output is not None else None,
                "tool_calls": extract_tool_metrics(result.stdout),
                "raw_stdout": result.stdout,
            }


def build_opencode_config(server_config: dict[str, Any], server_name: str = "evaluation_target") -> dict[str, Any]:
    """Build a temporary OpenCode config that exposes only the evaluation MCP path."""
    config: dict[str, Any] = {
        "$schema": "https://opencode.ai/config.json",
        "mcp": {
            server_name: build_opencode_mcp_server(server_config),
        },
        "permission": {
            "bash": "deny",
            "read": "deny",
            "grep": "deny",
            "glob": "deny",
            "list": "deny",
            "edit": "deny",
            "write": "deny",
            "patch": "deny",
            "webfetch": "deny",
            "websearch": "deny",
            "task": "deny",
        },
    }
    return config


def build_opencode_mcp_server(server_config: dict[str, Any]) -> dict[str, Any]:
    transport = server_config["transport"]

    if transport == "stdio":
        return {
            "type": "local",
            "command": build_local_command(server_config),
            "enabled": True,
        }

    if transport == "http":
        remote: dict[str, Any] = {
            "type": "remote",
            "url": server_config["url"],
            "enabled": True,
        }
        headers = server_config.get("headers") or {}
        if headers:
            remote["headers"] = headers
        return remote

    if transport == "sse":
        raise ValueError(
            "The OpenCode backend does not support SSE MCP servers. Use streamable HTTP or the Anthropic backend."
        )

    raise ValueError(f"Unsupported transport type: {transport}")


def build_local_command(server_config: dict[str, Any]) -> list[str]:
    command = server_config.get("command")
    if not command:
        raise ValueError("Command is required for stdio transport")

    args = server_config.get("args") or []
    cwd = server_config.get("working_dir")
    env = server_config.get("env") or {}

    shell_parts: list[str] = []
    if cwd:
        shell_parts.append(f"cd {shlex.quote(cwd)}")
    if env:
        export_bits = " ".join(f"{key}={shlex.quote(str(value))}" for key, value in sorted(env.items()))
        shell_parts.append(f"export {export_bits}")
    cmd_text = " ".join(shlex.quote(part) for part in [command, *args])
    shell_parts.append(f"exec {cmd_text}")
    return ["bash", "-lc", " && ".join(shell_parts)]


def extract_structured_output(jsonl_text: str) -> dict[str, str] | None:
    """Return the last valid JSON object emitted in a text part."""
    candidate: dict[str, str] | None = None
    for line in jsonl_text.splitlines():
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if payload.get("type") != "text":
            continue
        part = payload.get("part")
        if not isinstance(part, dict):
            continue
        text = part.get("text")
        if not isinstance(text, str):
            continue
        parsed = parse_structured_output(text)
        if parsed is not None:
            candidate = parsed
    return candidate


def extract_last_text(jsonl_text: str) -> str:
    """Return the last text payload emitted by OpenCode."""
    last_text = ""
    for line in jsonl_text.splitlines():
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if payload.get("type") != "text":
            continue
        part = payload.get("part")
        if not isinstance(part, dict):
            continue
        text = part.get("text")
        if isinstance(text, str):
            last_text = text
    return last_text


def parse_structured_output(text: str) -> dict[str, str] | None:
    text = text.strip()
    if text.startswith("```json"):
        text = text[len("```json") :].strip()
    if text.startswith("```"):
        text = text[len("```") :].strip()
    if text.endswith("```"):
        text = text[:-3].strip()

    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return None
        try:
            payload = json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return None
    if not isinstance(payload, dict):
        return None

    response = payload.get("response")
    summary = payload.get("summary")
    feedback = payload.get("feedback")
    if not all(isinstance(value, str) for value in (response, summary, feedback)):
        return None
    return {
        "response": response,
        "summary": summary,
        "feedback": feedback,
    }


def extract_tool_metrics(jsonl_text: str) -> dict[str, dict[str, Any]]:
    metrics: dict[str, dict[str, Any]] = {}
    for line in jsonl_text.splitlines():
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if payload.get("type") != "tool_use":
            continue
        part = payload.get("part")
        if not isinstance(part, dict):
            continue
        tool_name = part.get("tool")
        if not isinstance(tool_name, str) or not tool_name:
            continue
        state = part.get("state")
        duration_seconds = 0.0
        if isinstance(state, dict):
            time_data = state.get("time")
            if isinstance(time_data, dict):
                start = time_data.get("start")
                end = time_data.get("end")
                if isinstance(start, (int, float)) and isinstance(end, (int, float)) and end >= start:
                    duration_seconds = (end - start) / 1000.0
        metric = metrics.setdefault(tool_name, {"count": 0, "durations": []})
        metric["count"] += 1
        metric["durations"].append(duration_seconds)
    return metrics


def format_structured_response(payload: dict[str, str]) -> str:
    return (
        f"<summary>{payload['summary']}</summary>\n"
        f"<feedback>{payload['feedback']}</feedback>\n"
        f"<response>{payload['response']}</response>"
    )
