#!/usr/bin/env bash
set -euo pipefail

# Cross-LLM installer for organic-growth-audit
# Installs/symlinks this skill into Antigravity, Claude Code, and OpenAI Codex
# (or into a specific project's .agents/skills/ when --project <dir> is passed).

SKILL_NAME="organic-growth-audit"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

chmod +x "${SCRIPT_DIR}/scripts/"*.py

if [[ "${1:-}" == "--project" ]]; then
  TARGET_ROOT="${2:-.}"
  mkdir -p "${TARGET_ROOT}/.agents/skills"
  ln -sfn "${SCRIPT_DIR}" "${TARGET_ROOT}/.agents/skills/${SKILL_NAME}"
  echo "[install] Linked ${SKILL_NAME} into project: ${TARGET_ROOT}/.agents/skills/${SKILL_NAME}"
else
  TARGETS=(
    "${HOME}/.gemini/config/skills"
    "${HOME}/.claude/skills"
    "${HOME}/.codex/skills"
  )
  for dir in "${TARGETS[@]}"; do
    mkdir -p "${dir}"
    ln -sfn "${SCRIPT_DIR}" "${dir}/${SKILL_NAME}"
    echo "[install] Linked ${SKILL_NAME} -> ${dir}/${SKILL_NAME}"
  done
fi

echo "[install] Running quick Python 3 & linter self-check..."
python3 --version
python3 -m py_compile "${SCRIPT_DIR}/scripts/"*.py
python3 "${SCRIPT_DIR}/scripts/lint_deliverables.py" \
  --aso-json "${SCRIPT_DIR}/examples/sample_aso_draft.json" \
  --plan "${SCRIPT_DIR}/examples/demo-app/SAMPLE_MASTER_GROWTH_PLAN.md"
echo "[install] Ready! Ask Antigravity, Claude Code, or Codex to run 'organic-growth-audit'."
