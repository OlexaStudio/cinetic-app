#!/bin/zsh
# Installs everything Cinetic needs and puts Cinetic.app into ~/Applications.
# Usage: ./scripts/install.sh   (run from the repository folder)
set -euo pipefail

REPO="${0:A:h:h}"
VENV="$HOME/.venvs/cinetic"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

say() { print -P "%F{208}▸%f $1"; }
fail() { print -P "%F{red}✖%f $1"; exit 1; }

[[ "$(uname)" == "Darwin" ]] || fail "Cinetic runs on macOS only."
MACOS=$(sw_vers -productVersion)
(( ${MACOS%%.*} >= 13 )) || fail "macOS $MACOS found; Claude Code needs macOS 13 or later."

# 1. Tools that must already be there
command -v claude >/dev/null || fail "Claude Code not found. Install it first: https://code.claude.com/docs"
command -v node >/dev/null || fail "Node.js not found. Install Node 22+ (e.g. brew install node)."
NODE_MAJOR=$(node -p 'process.versions.node.split(".")[0]')
(( NODE_MAJOR >= 22 )) || fail "Node $NODE_MAJOR found; the cinetic skill needs Node 22+."
PY=""
for c in python3.13 python3.12 python3.11 python3; do
  if command -v $c >/dev/null && $c -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then PY=$(command -v $c); break; fi
done
[[ -n "$PY" ]] || fail "Python 3.11+ not found (e.g. brew install python@3.12)."
say "Claude Code, Node $(node -v), Python $($PY -V | cut -d' ' -f2): OK"

# 2. ffmpeg
if ! command -v ffmpeg >/dev/null; then
  if command -v brew >/dev/null; then
    say "Installing ffmpeg with Homebrew (on Intel Macs this can take a long time)…"
    brew install ffmpeg
  else
    fail "ffmpeg not found and Homebrew is missing. Install ffmpeg 6+ and run again."
  fi
fi
say "ffmpeg: $(ffmpeg -hide_banner -version | head -1 | cut -d' ' -f1-3)"

# 3. The cinetic skill for Claude Code
say "Installing the cinetic skill (github.com/Leonxlnx/cinetic)…"
npx -y skills add Leonxlnx/cinetic -g -a claude-code -y

# 4. Python environment
say "Creating $VENV and installing Python packages…"
"$PY" -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q -r "$REPO/requirements.txt"

# 5. The app
say "Copying Cinetic.app to ~/Applications…"
mkdir -p "$HOME/Applications" "$HOME/Movies/Cinetic"
rm -rf "$HOME/Applications/Cinetic.app"
cp -R "$REPO/app/Cinetic.app" "$HOME/Applications/"
chmod +x "$HOME/Applications/Cinetic.app/Contents/MacOS/Cinetic"

say "Done. Check everything with ./scripts/check.sh, then open Cinetic from Spotlight (⌘ Space → Cinetic)."
say "Films are saved in ~/Movies/Cinetic."
