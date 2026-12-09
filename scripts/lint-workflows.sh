#!/usr/bin/env bash
# Lints .github/workflows with zizmor (run by workflows-lint.yaml and by hand):
#   scripts/lint-workflows.sh             offline audits only
#   GH_TOKEN=... scripts/lint-workflows.sh  online audits too (known vulnerable actions, impostor commits)
set -euo pipefail
cd "$(dirname "$0")/.."

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

if ! command -v zizmor >/dev/null; then
    python3 -m pip install --quiet --target "$tmp/zizmor" -r scripts/zizmor-requirements.txt
    PATH="$tmp/zizmor/bin:$PATH"
    export PYTHONPATH="$tmp/zizmor${PYTHONPATH:+:$PYTHONPATH}"
fi

args=(--no-progress --strict-collection --min-severity low --config .github/zizmor.yml)
[ -n "${GH_TOKEN:-}" ] || args+=(--offline)
[ -z "${GITHUB_ACTIONS:-}" ] || args+=(--format github)
zizmor "${args[@]}" .github/workflows
