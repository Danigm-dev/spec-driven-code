#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  scripts/clean-generated.sh

Behavior:
  Removes generated runtime-specific outputs that are not source of truth.
  It keeps `.claude/` untouched because Claude compatibility files are still tracked in the repo.
EOF
}

if [[ $# -gt 0 ]]; then
  usage
  exit 1
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

rm -rf \
  "${ROOT}/.codex" \
  "${ROOT}/.opencode" \
  "${ROOT}/.kilo" \
  "${ROOT}/.kilocode"

echo "Removed generated runtime outputs:"
echo "- .codex/"
echo "- .opencode/"
echo "- .kilo/"
echo "- .kilocode/"
