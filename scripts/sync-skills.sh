#!/usr/bin/env bash
set -euo pipefail

TARGET=""

usage() {
  cat <<'EOF'
Usage:
  scripts/sync-skills.sh --materialize <claude|codex|opencode|kilo|all>

Behavior:
  Materializes skill directories from `.agents/skills/` only for runtimes that need native copies.
  Codex and OpenCode use `.agents/skills/` natively, so those targets are no-ops.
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
import shutil

ROOT = Path.cwd()
SKILLS_DIR = ROOT / ".agents" / "skills"
TARGET = os.environ["SYNC_TARGET"]
TARGETS = ["claude", "codex", "opencode", "kilo"] if TARGET == "all" else [TARGET]


def ensure_supported_target(target: str) -> None:
    if target not in {"claude", "codex", "opencode", "kilo"}:
        raise SystemExit(f"Unsupported target: {target}")


def runtime_base(runtime: str) -> Path | None:
    if runtime == "claude":
        return ROOT / ".claude" / "skills"
    if runtime == "codex":
        return None
    if runtime == "opencode":
        return None
    if runtime == "kilo":
        return ROOT / ".kilocode" / "skills"
    raise SystemExit(f"Unsupported runtime: {runtime}")


skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and p.name != "__pycache__")
if not skill_dirs:
    raise SystemExit("No skills found under .agents/skills/")

generated = []

for target in TARGETS:
    ensure_supported_target(target)
    base = runtime_base(target)
    if base is None:
        print(f"{target} uses .agents/skills natively; nothing to materialize.")
        continue

    base.mkdir(parents=True, exist_ok=True)
    for skill_dir in skill_dirs:
        destination = base / skill_dir.name
        if destination.exists():
            shutil.rmtree(destination)
        shutil.copytree(skill_dir, destination)
        generated.append(destination.relative_to(ROOT))

print("Skill directories materialized:")
for path in generated:
    print(f"- {path}")
PY
