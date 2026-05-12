#!/usr/bin/env bash
set -euo pipefail

TARGET=""

usage() {
  cat <<'EOF'
Usage:
  scripts/sync-agents.sh --materialize <claude|codex|opencode|kilo|all>

Behavior:
  Generates runtime-native agent files from the canonical definitions in `.agents/agents/`.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --materialize)
      shift
      TARGET="${1:-}"
      if [[ -z "${TARGET}" ]]; then
        usage
        exit 1
      fi
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      usage
      exit 1
      ;;
  esac
done

if [[ -z "${TARGET}" ]]; then
  usage
  exit 1
fi

export SYNC_TARGET="${TARGET}"

python3 - <<'PY'
from __future__ import annotations

import os
from pathlib import Path
import yaml

ROOT = Path.cwd()
AGENTS_DIR = ROOT / ".agents" / "agents"

TARGET = os.environ["SYNC_TARGET"]
TARGETS = ["claude", "codex", "opencode", "kilo"] if TARGET == "all" else [TARGET]


def ensure_supported_target(target: str) -> None:
    if target not in {"claude", "codex", "opencode", "kilo"}:
        raise SystemExit(f"Unsupported target: {target}")


def dump_yaml_value(value) -> str:
    return yaml.safe_dump(value, default_flow_style=False, sort_keys=False).rstrip()


def indent_block(text: str, spaces: int) -> str:
    prefix = " " * spaces
    return "\n".join(prefix + line if line else prefix.rstrip() for line in text.splitlines())


def compatibility_fields(agent: dict, runtime: str) -> dict:
    return agent.get("compatibility", {}).get(runtime, {}).get("fields", {})


def model_for_runtime(agent: dict, runtime: str) -> str | None:
    if runtime == "claude":
        return compatibility_fields(agent, runtime).get("model")
    return compatibility_fields(agent, runtime).get("model")


def derive_permission(agent: dict) -> dict:
    capabilities = agent.get("capabilities", {})
    permission = {
        "edit": "allow" if capabilities.get("filesystem_write") else "deny",
        "bash": "allow" if capabilities.get("shell") else "deny",
        "webfetch": "allow" if capabilities.get("web_fetch") else "deny",
        "websearch": "allow" if capabilities.get("web_search") else "deny",
        "task": "allow" if capabilities.get("subagent_spawning") else "deny",
    }
    return permission


def validate_runtime_fields(agent: dict, runtime: str) -> None:
    fields = compatibility_fields(agent, runtime)
    model = model_for_runtime(agent, runtime)

    if runtime != "claude" and model in {"haiku", "sonnet", "opus", "inherit"}:
        raise SystemExit(
            f"Agent {agent['name']} has an invalid {runtime} model override: {model}"
        )

    if runtime in {"opencode", "kilo"}:
        if "mode" in fields and fields["mode"] != "subagent":
            raise SystemExit(
                f"Agent {agent['name']} must use mode=subagent for {runtime}"
            )


def write_claude(agent: dict, destination: Path) -> None:
    fields = compatibility_fields(agent, "claude")
    frontmatter = {
        "name": agent["name"],
        "description": agent["description"],
    }
    for key in ("tools", "disallowedTools", "model", "permissionMode", "maxTurns", "skills", "mcpServers", "hooks", "memory", "background", "color"):
        if key in fields:
            frontmatter[key] = fields[key]

    lines = ["---"]
    for key, value in frontmatter.items():
        if isinstance(value, list):
            lines.append(f"{key}: " + ", ".join(str(item) for item in value))
        elif isinstance(value, dict):
            lines.append(f"{key}:")
            lines.append(indent_block(dump_yaml_value(value), 2))
        else:
            lines.append(f"{key}: {value}")
    lines.extend(["---", "", agent["prompt"].rstrip()])
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_codex(agent: dict, destination: Path) -> None:
    fields = compatibility_fields(agent, "codex")
    lines = [
        f'name = "{agent["name"]}"',
        f'description = "{agent["description"].replace(chr(34), chr(92) + chr(34))}"',
    ]
    model = model_for_runtime(agent, "codex")
    if model:
        lines.append(f'model = "{model}"')
    if "model_reasoning_effort" in fields:
        lines.append(f'model_reasoning_effort = "{fields["model_reasoning_effort"]}"')
    if "sandbox_mode" in fields:
        lines.append(f'sandbox_mode = "{fields["sandbox_mode"]}"')
    if "approval_policy" in fields:
        lines.append(f'approval_policy = "{fields["approval_policy"]}"')
    if "mcp_servers" in fields:
        lines.append("mcp_servers = [" + ", ".join(f'"{item}"' for item in fields["mcp_servers"]) + "]")
    lines.append('developer_instructions = """')
    lines.append(agent["prompt"].rstrip())
    lines.append('"""')
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_opencode_like(agent: dict, destination: Path, runtime: str) -> None:
    fields = compatibility_fields(agent, runtime)
    frontmatter = {"description": agent["description"]}
    for key in ("mode", "model", "temperature", "top_p", "permission", "hidden", "steps", "color", "disable", "tools"):
        if key in fields:
            frontmatter[key] = fields[key]
    model = model_for_runtime(agent, runtime)
    if model:
        frontmatter["model"] = model
    if "permission" not in frontmatter:
        frontmatter["permission"] = derive_permission(agent)

    lines = ["---"]
    for key, value in frontmatter.items():
        if isinstance(value, dict):
            lines.append(f"{key}:")
            lines.append(indent_block(dump_yaml_value(value), 2))
        elif isinstance(value, list):
            lines.append(f"{key}:")
            lines.append(indent_block(dump_yaml_value(value), 2))
        else:
            lines.append(f"{key}: {value}")
    lines.extend(["---", "", agent["prompt"].rstrip()])
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


def destination_for(runtime: str) -> Path:
    if runtime == "claude":
        base = ROOT / ".claude" / "agents"
    elif runtime == "codex":
        base = ROOT / ".codex" / "agents"
    elif runtime == "opencode":
        base = ROOT / ".opencode" / "agents"
    elif runtime == "kilo":
        base = ROOT / ".kilo" / "agents"
    else:
        raise SystemExit(f"Unsupported runtime: {runtime}")
    base.mkdir(parents=True, exist_ok=True)
    return base


for target in TARGETS:
    ensure_supported_target(target)

agent_files = sorted(p for p in AGENTS_DIR.glob("*.yaml") if p.name != "agent-template.yaml")
if not agent_files:
    raise SystemExit("No canonical agent files found under .agents/agents/")

generated = []

for agent_file in agent_files:
    data = yaml.safe_load(agent_file.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"Invalid agent file: {agent_file}")

    for runtime in TARGETS:
        validate_runtime_fields(data, runtime)
        out_dir = destination_for(runtime)
        if runtime == "claude":
            out_file = out_dir / f'{data["name"]}.md'
            write_claude(data, out_file)
        elif runtime == "codex":
            out_file = out_dir / f'{data["name"]}.toml'
            write_codex(data, out_file)
        elif runtime == "opencode":
            out_file = out_dir / f'{data["name"]}.md'
            write_opencode_like(data, out_file, "opencode")
        elif runtime == "kilo":
            out_file = out_dir / f'{data["name"]}.md'
            write_opencode_like(data, out_file, "kilo")
        generated.append(out_file.relative_to(ROOT))

print("Agent files materialized:")
for path in generated:
    print(f"- {path}")
PY
