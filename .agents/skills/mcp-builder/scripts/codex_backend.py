# ABOUTME: Runs MCP evaluations through Codex by wiring the target MCP server into a temporary Codex workspace.
# ABOUTME: Parses Codex JSONL events so the harness can recover tool-call metrics and the final tagged answer.
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import tempfile
from typing import Any


class CodexBackend:
    """Evaluate MCP tasks through `codex exec` with a temporary MCP config."""

    name = "codex"

    def __init__(self, model: str):
        self.model = model

    def evaluate_task(
        self,
        *,
        question: str,
        system_prompt: str,
        server_config: dict[str, Any],
    ) -> dict[str, Any]:
        transport = server_config["transport"]
        if transport == "sse":
            raise ValueError(
                "The Codex backend does not support SSE MCP servers. Use streamable HTTP or the Anthropic backend."
            )

        with tempfile.TemporaryDirectory(prefix="mcp-builder-codex-") as tmp_dir:
            workspace = Path(tmp_dir)
            output_path = workspace / "last_message.txt"
            schema_path = workspace / "output_schema.json"
            schema_path.write_text(
                json.dumps(build_output_schema(), indent=2),
                encoding="utf-8",
            )
            prompt = (
                f"{system_prompt}\n\n"
                "Use the configured MCP tools whenever they help answer the task.\n"
                "Do not inspect local files, environment variables, generated config files, or server implementation code to derive the answer.\n"
                "Do not use shell commands as a substitute for MCP tool usage.\n"
                "Return a JSON object that matches the provided output schema.\n\n"
                f"Task:\n{question}\n"
            )

            cmd = [
                "codex",
                "exec",
                prompt,
                *build_codex_config_args(server_config),
                "--skip-git-repo-check",
                "--sandbox",
                "workspace-write",
                "--json",
                "--output-schema",
                str(schema_path),
                "-C",
                str(workspace),
                "-o",
                str(output_path),
            ]
            if self.model:
                cmd.extend(["-m", self.model])

            env = os.environ.copy()
            env.update(build_codex_process_env(server_config))
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                env=env,
                timeout=900,
            )
            if result.returncode != 0:
                raise RuntimeError(
                    f"codex exec exited {result.returncode}\nstderr: {result.stderr}\nstdout: {result.stdout}"
                )

            raw_output = output_path.read_text(encoding="utf-8") if output_path.exists() else ""
            parsed_output = parse_structured_output(raw_output)
            if parsed_output is None:
                fallback_text = extract_last_agent_message(result.stdout)
                parsed_output = parse_structured_output(fallback_text)

            if parsed_output is None:
                raise RuntimeError(
                    "codex exec completed but did not return a valid structured payload"
                )

            return {
                "response_text": format_structured_response(parsed_output),
                "response": parsed_output["response"],
                "summary": parsed_output["summary"],
                "feedback": parsed_output["feedback"],
                "tool_calls": extract_tool_metrics(result.stdout),
                "raw_stdout": result.stdout,
            }


def build_codex_config_args(server_config: dict[str, Any], server_name: str = "evaluation_target") -> list[str]:
    """Build `-c mcp_servers...` overrides for Codex."""
    transport = server_config["transport"]
    args: list[str] = []

    if transport == "stdio":
        command = server_config.get("command")
        if not command:
            raise ValueError("Command is required for stdio transport")
        args.extend(["-c", f"mcp_servers.{server_name}.command={toml_quote(command)}"])
        server_args = server_config.get("args") or []
        if server_args:
            args.extend(["-c", f"mcp_servers.{server_name}.args={toml_string_list(server_args)}"])
        cwd = server_config.get("working_dir")
        if cwd:
            args.extend(["-c", f"mcp_servers.{server_name}.cwd={toml_quote(cwd)}"])
        env = server_config.get("env") or {}
        if env:
            args.extend(["-c", f"mcp_servers.{server_name}.env={toml_inline_table(env)}"])
        return args

    if transport == "http":
        url = server_config.get("url")
        if not url:
            raise ValueError("URL is required for http transport")
        args.extend(["-c", f"mcp_servers.{server_name}.url={toml_quote(url)}"])
        bearer_env_var = build_bearer_token_env_var_name(server_name)
        process_env = build_codex_process_env(server_config)
        if process_env:
            args.extend(["-c", f"mcp_servers.{server_name}.bearer_token_env_var={toml_quote(bearer_env_var)}"])
        return args

    if transport == "sse":
        raise ValueError(
            "The Codex backend does not support SSE MCP servers. Use streamable HTTP or the Anthropic backend."
        )

    raise ValueError(f"Unsupported transport type: {transport}")


def build_codex_process_env(server_config: dict[str, Any], server_name: str = "evaluation_target") -> dict[str, str]:
    """Build subprocess env vars needed by Codex itself."""
    if server_config["transport"] == "stdio":
        return dict(server_config.get("env") or {})

    if server_config["transport"] == "http":
        headers = server_config.get("headers") or {}
        if not headers:
            return {}
        auth_header = next((value for key, value in headers.items() if key.lower() == "authorization"), None)
        unsupported = [key for key in headers if key.lower() != "authorization"]
        if unsupported:
            raise ValueError(
                f"The Codex backend does not support custom HTTP headers beyond Authorization. Unsupported headers: {unsupported}"
            )
        if auth_header is None:
            return {}
        prefix = "Bearer "
        if not auth_header.startswith(prefix):
            raise ValueError("The Codex backend only supports Authorization headers in 'Bearer <token>' format")
        return {build_bearer_token_env_var_name(server_name): auth_header[len(prefix):]}

    return {}


def build_bearer_token_env_var_name(server_name: str) -> str:
    return f"MCP_{server_name.upper()}_BEARER_TOKEN"


def extract_last_agent_message(jsonl_text: str) -> str:
    """Best-effort fallback when `-o` does not produce a final message file."""
    last_text = ""
    for line in jsonl_text.splitlines():
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        item = payload.get("item")
        if not isinstance(item, dict):
            continue
        if payload.get("type") != "item.completed":
            continue
        if item.get("type") not in {"agent_message", "message"}:
            continue
        text = item.get("text")
        if isinstance(text, str) and text.strip():
            last_text = text
    return last_text


def build_output_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["response", "summary", "feedback"],
        "properties": {
            "response": {"type": "string"},
            "summary": {"type": "string"},
            "feedback": {"type": "string"},
        },
    }


def parse_structured_output(text: str) -> dict[str, str] | None:
    text = text.strip()
    if not text:
        return None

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


def format_structured_response(payload: dict[str, str]) -> str:
    return (
        f"<summary>{payload['summary']}</summary>\n"
        f"<feedback>{payload['feedback']}</feedback>\n"
        f"<response>{payload['response']}</response>"
    )


def extract_tool_metrics(jsonl_text: str) -> dict[str, dict[str, Any]]:
    """Extract best-effort MCP tool metrics from Codex JSONL events."""
    metrics: dict[str, dict[str, Any]] = {}
    for line in jsonl_text.splitlines():
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if payload.get("type") != "item.completed":
            continue
        item = payload.get("item")
        if not isinstance(item, dict):
            continue

        item_type = str(item.get("type", ""))
        if "mcp" not in item_type and item.get("kind") != "mcp":
            continue

        tool_name = (
            item.get("tool_name")
            or item.get("name")
            or item.get("tool")
            or item.get("title")
        )
        if not isinstance(tool_name, str) or not tool_name.strip():
            continue

        duration_value = (
            item.get("duration_ms")
            or item.get("elapsed_ms")
            or item.get("duration")
            or 0
        )
        try:
            duration_seconds = float(duration_value) / 1000.0 if duration_value else 0.0
        except (TypeError, ValueError):
            duration_seconds = 0.0

        metric = metrics.setdefault(tool_name, {"count": 0, "durations": []})
        metric["count"] += 1
        metric["durations"].append(duration_seconds)

    return metrics


def toml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def toml_string_list(values: list[str]) -> str:
    return "[" + ", ".join(toml_quote(value) for value in values) + "]"


def toml_inline_table(values: dict[str, str]) -> str:
    return "{ " + ", ".join(f"{key} = {toml_quote(value)}" for key, value in sorted(values.items())) + " }"
