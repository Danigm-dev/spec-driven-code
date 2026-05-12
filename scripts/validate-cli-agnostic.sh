#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

python3 - <<'PY'
from __future__ import annotations

from pathlib import Path
import sys
import yaml

root = Path.cwd()
agents_dir = root / ".agents" / "agents"
skills_dir = root / ".agents" / "skills"

errors: list[str] = []

required_agent_keys = {
    "kind",
    "name",
    "description",
    "role",
    "model_policy",
    "portability",
    "degradation_notes",
    "capabilities",
    "restrictions",
    "permissions",
    "defaults",
    "inputs",
    "outputs",
    "prompt",
    "compatibility",
}

for agent_file in sorted(agents_dir.glob("*.yaml")):
    data = yaml.safe_load(agent_file.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        errors.append(f"{agent_file}: invalid yaml structure")
        continue

    missing = sorted(required_agent_keys - data.keys())
    if missing:
        errors.append(f"{agent_file}: missing keys {missing}")

    if "model" in data:
        errors.append(f"{agent_file}: root-level 'model' is not allowed")

    model_policy = data.get("model_policy", {})
    if model_policy.get("default") != "inherit":
        errors.append(f"{agent_file}: model_policy.default must be 'inherit'")

    portability = data.get("portability", {})
    if portability.get("level") not in {"portable", "partial"}:
        errors.append(f"{agent_file}: portability.level must be 'portable' or 'partial'")

    degradation_notes = data.get("degradation_notes")
    if not isinstance(degradation_notes, dict):
        errors.append(f"{agent_file}: degradation_notes must be a mapping")

    compatibility = data.get("compatibility", {})
    for runtime in ("claude", "codex", "opencode", "kilo"):
        if runtime not in compatibility:
            errors.append(f"{agent_file}: missing compatibility block for {runtime}")

    claude_model = (
        compatibility.get("claude", {})
        .get("fields", {})
        .get("model")
    )
    if not claude_model:
        errors.append(f"{agent_file}: missing compatibility.claude.fields.model")

for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.exists():
        errors.append(f"{skill_dir}: missing SKILL.md")

structured_skill = skills_dir / "structured-user-questions" / "SKILL.md"
if not structured_skill.exists():
    errors.append(".agents/skills/structured-user-questions/SKILL.md: missing")

if errors:
    print("CLI-agnostic validation failed:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print("CLI-agnostic validation passed.")
PY
