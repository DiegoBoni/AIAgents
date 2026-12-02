#!/usr/bin/env bash

# AIAgents installer
# Usage:
#   bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh)
#   bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh) --agent claude
#   bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh) --agent all --mode link
#   bash <(curl -fsSL https://raw.githubusercontent.com/DiegoBoni/AIAgents/main/install.sh) --memory engram
#
# Without --memory, the installer asks which memory Cody should use (when run from a terminal).

set -euo pipefail

REPO_URL="https://github.com/DiegoBoni/AIAgents.git"
TMP_DIR="$(mktemp -d)"
TARGET="$(pwd)"
AGENT="all"
MODE="copy"
MEMORY=""

# ── parse args ────────────────────────────────────────────────────────────────
while [[ $# -gt 0 ]]; do
  case "$1" in
    --agent) AGENT="$2"; shift 2 ;;
    --mode)  MODE="$2";  shift 2 ;;
    --memory) MEMORY="$2"; shift 2 ;;
    --target) TARGET="$2"; shift 2 ;;
    -h|--help)
      echo "Usage: install.sh [--agent claude|codex|gemini|copilot|all] [--mode copy|link] [--memory project|engram|none] [--target PATH]"
      exit 0
      ;;
    *) echo "Unknown argument: $1" >&2; exit 1 ;;
  esac
done

# ── validate ──────────────────────────────────────────────────────────────────
case "$AGENT" in codex|gemini|claude|copilot|all) ;; *)
  echo "Invalid --agent: $AGENT  (use: claude | codex | gemini | copilot | all)" >&2; exit 1 ;;
esac

case "$MODE" in copy|link) ;; *)
  echo "Invalid --mode: $MODE  (use: copy | link)" >&2; exit 1 ;;
esac

case "$MEMORY" in ""|project|engram|none) ;; *)
  echo "Invalid --memory: $MEMORY  (use: project | engram | none)" >&2; exit 1 ;;
esac

if [[ ! -d "$TARGET" ]]; then
  echo "Target directory does not exist: $TARGET" >&2; exit 1
fi

# ── wizard ────────────────────────────────────────────────────────────────────
# Asks only when --memory was not given and there is a terminal to ask on. It works with
# `bash <(curl ...)` (stdin is the terminal) and with `curl ... | bash` (falls back to /dev/tty).
ask_memory() {
  local input="" reply=""
  if [[ -t 0 ]]; then
    input="/dev/stdin"
  elif { : < /dev/tty; } 2>/dev/null; then
    input="/dev/tty"
  else
    return 0
  fi

  {
    echo ""
    echo "  🧑‍💻 Cody memory: it can remember your name, decisions and gotchas between sessions."
    echo ""
    echo "    1) Project memory  plain files in .ai/memory/, work in every tool, nothing to install  (default)"
    echo "    2) Engram          MCP memory server, SQLite in ~/.engram, needs the engram program"
    echo "    3) None            Cody remembers nothing (and will not ask your name)"
    echo ""
  } >&2

  while true; do
    printf "  Choose [1-3] (Enter = 1): " >&2
    if ! read -r reply < "$input"; then reply=""; fi
    case "$(printf '%s' "$reply" | tr '[:upper:]' '[:lower:]')" in
      ""|1|project) MEMORY="project"; break ;;
      2|engram)     MEMORY="engram";  break ;;
      3|none)       MEMORY="none";    break ;;
      *) echo "  Please type 1, 2 or 3." >&2 ;;
    esac
  done
}

if [[ -z "$MEMORY" ]]; then
  ask_memory
fi

# ── clone ─────────────────────────────────────────────────────────────────────
echo ""
echo "  AIAgents installer"
echo "  ──────────────────"
echo "  Target : $TARGET"
echo "  Agent  : $AGENT"
echo "  Mode   : $MODE"
echo "  Memory : ${MEMORY:-project (default)}"
echo ""

echo "Cloning AIAgents source..."
git clone --quiet --depth 1 "$REPO_URL" "$TMP_DIR"

# ── bootstrap ─────────────────────────────────────────────────────────────────
echo "Running bootstrap..."
MEMORY_ARGS=()
if [[ -n "$MEMORY" ]]; then MEMORY_ARGS=(--memory "$MEMORY"); fi

bash "$TMP_DIR/.AIAgents/scripts/bootstrap-commands.sh" \
  --repo "$TARGET" \
  --agent "$AGENT" \
  --mode "$MODE" \
  ${MEMORY_ARGS[@]+"${MEMORY_ARGS[@]}"}

# ── cleanup ───────────────────────────────────────────────────────────────────
rm -rf "$TMP_DIR"

# ── done ──────────────────────────────────────────────────────────────────────
echo ""
echo "Done. AIAgents installed in: $TARGET"
echo ""
echo "Next steps:"
echo "  1. Open $TARGET in your AI agent"
echo "  2. Run /scan         →  scans the repo and populates .ai/project-context.md"
echo "  3. Run /spec <desc>  →  define feature requirements (multi-agent: spec-writer role)"
echo "  4. Run /plan         →  architecture and phased implementation plan"
echo "  5. Run /tasks        →  execution task list with dependencies"
echo "  6. Run /implement    →  execute tasks domain-by-domain with progress tracking"
echo ""
echo "  Cody 🧑‍💻 (coding orchestrator agent) is installed too. Use it as the MAIN agent of the session,"
echo "  not as a subagent: that way you can talk to it, see each step, approve the spec and plan,"
echo "  and it can delegate work to other agents."
if [[ "$AGENT" == "claude" || "$AGENT" == "all" ]]; then
echo "    Claude  : claude --agent cody"
echo "              or always on in this project: add \"agent\": \"cody\" to .claude/settings.json"
echo "              (asking Claude to \"use cody\" runs it as a subagent: you only see its final report)"
fi
if [[ "$AGENT" == "codex" || "$AGENT" == "all" ]]; then
echo "    Codex   : ask for it by name (\"Cody, add ...\")"
fi
if [[ "$AGENT" == "gemini" || "$AGENT" == "all" ]]; then
echo "    Gemini  : ask for it by name without @ (\"Cody, add ...\"), so the main session delegates"
fi
if [[ "$AGENT" == "copilot" || "$AGENT" == "all" ]]; then
echo "    Copilot : pick Cody in the agent picker"
fi
echo "  Its crew is installed with it: Artemis 🔭 Argus 🔎 Heracles 🧪 Ariadne 🐛 Clio 📝 Aegis 🔒 Keryx 📣 (Cody calls them for you)."
echo "  Set Cody up to your liking: run cody-config (model, limits, tools, default agent, and tuning of the crew to your project)."
echo "  The same options are commented out in each agent file if you prefer to edit by hand."
echo ""
case "${MEMORY:-project}" in
  project)
    echo "  Memory  : project files. Cody asks your name once and keeps it in .ai/memory/local/ (git-ignored)."
    echo "            Team notes go in .ai/memory/ (commit them). Change it any time in .ai/cody.config"
    ;;
  none)
    echo "  Memory  : none. Cody remembers nothing and will not ask your name. Change it in .ai/cody.config"
    ;;
  engram)
    echo "  Memory  : Engram. Connect it once per tool, then restart the tool:"
    if ! command -v engram >/dev/null 2>&1; then
      echo "              brew install gentleman-programming/tap/engram   (other methods: https://github.com/Gentleman-Programming/engram)"
    fi
    if [[ "$AGENT" == "claude"  || "$AGENT" == "all" ]]; then echo "              engram setup claude-code"; fi
    if [[ "$AGENT" == "codex"   || "$AGENT" == "all" ]]; then echo "              engram setup codex"; fi
    if [[ "$AGENT" == "gemini"  || "$AGENT" == "all" ]]; then echo "              engram setup gemini-cli"; fi
    if [[ "$AGENT" == "copilot" || "$AGENT" == "all" ]]; then echo "              engram setup vscode-copilot"; fi
    ;;
esac
echo "  Style   : icons and ideas by default. Set style=plain in .ai/cody.config for a quieter Cody."
echo ""
echo "  Optional: /skill <name> <domain>  →  create a project-specific skill"
echo "  Optional: /fix <desc> <file>      →  minimal bug fix without spec/plan/tasks"
echo ""
