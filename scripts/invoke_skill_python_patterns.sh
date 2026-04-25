#!/usr/bin/env bash
LOG_FILE="SKILL_INVOCATIONS.md"
{
  echo "## [auto] Skill Invocation: python-patterns at $(date '+%Y-%m-%d %H:%M:%S')"
  echo ""
  echo "Invoked due to Python file manipulation."
  echo ""
  echo "Snippet from skills/python-patterns.md (first lines):"
  echo "```markdown"
  head -n 20 skills/python-patterns.md 2>/dev/null || true
  echo "```"
} >> "$LOG_FILE"
echo "[skill-hook] Logged skill invocation to $LOG_FILE"
