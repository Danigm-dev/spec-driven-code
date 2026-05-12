#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  scripts/scaffold-agent.sh <spec.json>

Behavior:
  Creates a canonical agent YAML under `.agents/agents/` from a JSON spec.
  The generated file must still pass `scripts/validate-cli-agnostic.sh`.
EOF
}

if [[ $# -ne 1 ]]; then
  usage
  exit 1
fi

SPEC_PATH="$1"

python3 - "$SPEC_PATH" <<'PY'
from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
import yaml

spec_path = Path(sys.argv[1]).resolve()
root = Path.cwd()
template_path = root / ".agents" / "agents" / "agent-template.yaml"

if not spec_path.exists():
    raise SystemExit(f"Spec file not found: {spec_path}")

spec = json.loads(spec_path.read_text(encoding="utf-8"))
template = yaml.safe_load(template_path.read_text(encoding="utf-8"))
data = copy.deepcopy(template)

required = ["name", "description", "role", "prompt", "output_path"]
missing = [key for key in required if not spec.get(key)]
if missing:
    raise SystemExit(f"Spec missing required fields: {missing}")

data["name"] = spec["name"]
data["description"] = spec["description"]
data["role"] = spec["role"]
data["prompt"] = spec["prompt"]
data["outputs"]["path"] = spec["output_path"]

if "portability_level" in spec:
    data["portability"]["level"] = spec["portability_level"]
if "degradation_notes" in spec:
    data["degradation_notes"] = spec["degradation_notes"]
if "capabilities" in spec:
    data["capabilities"].update(spec["capabilities"])
if "restrictions" in spec:
    data["restrictions"].update(spec["restrictions"])
if "compatibility" in spec:
    for runtime, runtime_data in spec["compatibility"].items():
        data["compatibility"].setdefault(runtime, {})
        for key, value in runtime_data.items():
            if isinstance(value, dict) and isinstance(data["compatibility"][runtime].get(key), dict):
                data["compatibility"][runtime][key].update(value)
            else:
                data["compatibility"][runtime][key] = value

output_path = root / ".agents" / "agents" / f"{data['name']}.yaml"
output_path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
print(output_path)
PY
