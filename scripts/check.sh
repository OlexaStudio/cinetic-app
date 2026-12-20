#!/bin/zsh
# Checks that everything Cinetic needs is installed. Changes nothing.
# Usage: ./scripts/check.sh
export PATH="$HOME/.local/bin:$HOME/.claude/local:/opt/homebrew/bin:/usr/local/bin:$PATH"
bad=0
ok()   { print -P "%F{green}✓%f $1"; }
miss() { print -P "%F{red}✖%f $1"; bad=1; }

MACOS=$(sw_vers -productVersion)
(( ${MACOS%%.*} >= 13 )) && ok "macOS $MACOS ($(uname -m))" || miss "macOS $MACOS — Claude Code needs macOS 13+"

command -v brew   >/dev/null && ok "Homebrew $(brew --version | head -1 | cut -d' ' -f2)" || print -P "%F{yellow}•%f Homebrew not found (only needed to install the tools below)"
command -v git    >/dev/null && ok "git $(git --version | cut -d' ' -f3)" || miss "git — run: xcode-select --install"

if command -v node >/dev/null; then
  NODE_MAJOR=$(node -p 'process.versions.node.split(".")[0]')
  (( NODE_MAJOR >= 22 )) && ok "Node $(node -v)" || miss "Node $(node -v) — needs 22+ (brew upgrade node)"
else miss "Node.js — brew install node"; fi

PY=""
for c in python3.13 python3.12 python3.11 python3; do
  command -v $c >/dev/null && $c -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' && { PY=$c; break; }
done
[[ -n "$PY" ]] && ok "Python $($PY -V | cut -d' ' -f2)" || miss "Python 3.11+ — brew install python@3.12"

command -v ffmpeg  >/dev/null && ok "$(ffmpeg -hide_banner -version | head -1 | cut -d' ' -f1-3)" || miss "ffmpeg — brew install ffmpeg"
command -v ffprobe >/dev/null && ok "ffprobe" || miss "ffprobe (comes with ffmpeg)"

if [[ -n "${CINETIC_CLAUDE:-}" && -x "$CINETIC_CLAUDE" ]]; then ok "Claude Code ($CINETIC_CLAUDE)"
elif command -v claude >/dev/null; then ok "Claude Code $(claude --version 2>/dev/null | head -1)"
else miss "Claude Code — curl -fsSL https://claude.ai/install.sh | bash"; fi

[[ -f "$HOME/.claude/skills/cinetic/SKILL.md" ]] && ok "cinetic skill (~/.claude/skills/cinetic)" || miss "cinetic skill — npx skills add Leonxlnx/cinetic -g -a claude-code -y"

V="$HOME/.venvs/cinetic/bin/python"
if [[ -x "$V" ]] && "$V" -c "import webview, numpy, scipy, soundfile, pyloudnorm, cv2, librosa, fontTools, brotli, uharfbuzz, PIL" 2>/dev/null; then
  ok "Python packages (~/.venvs/cinetic)"
else miss "Python packages — run ./scripts/install.sh"; fi

[[ -x "$HOME/Applications/Cinetic.app/Contents/MacOS/Cinetic" ]] && ok "Cinetic.app (~/Applications)" || miss "Cinetic.app — run ./scripts/install.sh"

echo
(( bad == 0 )) && print -P "%F{green}All set. Open Cinetic from Spotlight.%f" || print -P "%F{red}Something is missing — see the ✖ lines above.%f"
exit $bad
