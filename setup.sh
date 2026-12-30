#!/usr/bin/env bash
# One-time setup for Auto B-Roll Studio on macOS (Apple Silicon or Intel) - same tool as setup.ps1 on Windows.
# Run in Terminal from the repo folder:   bash setup.sh
set -e
cd "$(dirname "$0")"
echo ""
echo "================================ LICENSE NOTICE ================================"
echo " Auto B-Roll Studio (c) Papa Tahibou TALL. Proprietary software, NOT open source."
echo " Licensed to people issued a valid personal licence by Papa Tahibou TALL."
echo " Sharing a licence or access outside the issued-user list is not allowed. See the"
echo " full licence terms in LICENSE."
echo "================================================================================"
RUN_SELF="Only you can accept the license: open Terminal yourself in this folder and run  bash setup.sh"
LICENSE_ARG=""; [ "${1:-}" = "--license" ] && LICENSE_ARG="${2:-}"     # Claude passes the licence the member gave it
norm() { printf '%s' "$1" | LC_ALL=C tr -cd 'A-Za-z \t' | tr -s ' \t' '  ' | sed 's/^ *//;s/ *$//' | tr '[:lower:]' '[:upper:]'; }   # quotes, dots, spaces, case are fine
accepted() { [ -f accept-license.txt ] && while IFS= read -r l || [ -n "$l" ]; do [ "$(norm "$l")" = "I AGREE" ] && return 0; done < accept-license.txt; return 1; }
ok=""
if accepted; then ok="I AGREE"; echo "License accepted (you typed I AGREE in accept-license.txt)."
elif [ -t 0 ]; then                                    # the member runs it in their own Terminal: type it here
  read -r -p "Type I AGREE to accept the license and continue: " ok || ok=""
  ok="$(norm "$ok")"
  if [ -n "$ok" ] && [ "$ok" != "I AGREE" ]; then echo "License not accepted - setup stopped. Type just the two words I AGREE and press Enter."; exit 1; fi
fi
if [ "$ok" != "I AGREE" ]; then                        # run by Claude (no keyboard here): the member types it in TextEdit
  [ -f accept-license.txt ] || printf '%s\n' "LICENSE - Auto B-Roll Studio (c) Papa Tahibou TALL. Proprietary software, NOT open source." \
    "Licensed only to people issued a valid personal licence by Papa Tahibou TALL." \
    "Membership in a GitHub organization or online group is not required." \
    "Full terms: the LICENSE file in this folder." "" \
    "To accept: type the two words  I AGREE  on the empty line below, press Cmd+S to save, then close this window." "" > accept-license.txt
  open -e accept-license.txt 2>/dev/null || true
  echo "A TextEdit window opened with the license (accept-license.txt): type I AGREE on the empty line, press Cmd+S, close it."
  echo "Setup continues by itself as soon as it is saved (waiting up to 10 minutes)..."
  waited=0
  until accepted; do
    if [ "$waited" -ge 600 ]; then echo "License not accepted yet - setup stopped. Type I AGREE in accept-license.txt, save it, then run setup again. $RUN_SELF"; exit 1; fi
    sleep 2; waited=$((waited + 2))
  done
  ok="I AGREE"; echo "License accepted (you typed I AGREE in accept-license.txt)."
fi
license_file=""
if [ -f yta_license.key ]; then
  license_file="yta_license.key"
elif [ -f yta_licence.key ]; then
  license_file="yta_licence.key"
else
  if [ -n "$LICENSE_ARG" ]; then lf="$LICENSE_ARG"
  elif [ ! -t 0 ]; then echo "No licence file found. Rerun with --license <path-to-.key-file>."; exit 1
  else read -r -p "Path to your signed .key licence file: " lf || lf=""; fi
  lf="$(printf '%s' "$lf" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"; lf="${lf%["\']}"; lf="${lf#["\']}"
  if [ -z "$lf" ] || [ ! -f "$lf" ]; then echo "Licence file not found: $lf"; exit 1; fi
  cp "$lf" yta_license.key
  license_file="yta_license.key"
fi

echo "== 1/5 System tools (Homebrew, Python 3.12, FFmpeg, Node.js)"
if ! command -v brew >/dev/null 2>&1; then
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  eval "$(/opt/homebrew/bin/brew shellenv 2>/dev/null || /usr/local/bin/brew shellenv)"
fi
brew list python@3.12 >/dev/null 2>&1 || brew install python@3.12
command -v ffmpeg >/dev/null 2>&1 || brew install ffmpeg
command -v node   >/dev/null 2>&1 || brew install node
nv="$(node --version 2>/dev/null | sed 's/^v//; s/\..*//')"   # yt-dlp's puzzle solver needs Node 22+ (studio/ytdeps.py)
if [ -n "$nv" ] && [ "$nv" -eq "$nv" ] 2>/dev/null && [ "$nv" -lt 22 ]; then brew upgrade node || true; fi
# GitHub CLI is not required: licence codes, not repository membership, grant access.

echo "== 2/5 Python environment (.venv) - whisperx/PyTorch is a large download"
# a Python 3.12 that WORKS here, tested before it is used (a member's Mac, 2026-11-09, macOS 26.1): pip reads the macOS version
# through the XML module (plistlib) - when that does not load, every pip install dies on "invalid literal for int()" - and parts of
# the tool need 3.12 (a 3.11 .venv quietly lost the render doctor, Clipper 5-8 and the Archive Desk packs). Homebrew builds its
# Python on the newest macOS against the system's libexpat: on macOS 26.0-26.2 its XML module does not load (Symbol not found:
# _XML_SetAllocTrackerActivationThreshold - Apple updated libexpat in 26.3; Homebrew's answer: update macOS). Then uv's Python
# 3.12 is used: a ready build that brings its own expat - no compiling, no password.
py_ok() { "$1" -c 'import sys, platform, pyexpat, ensurepip
sys.exit(0 if sys.version_info[:2] == (3, 12) and (sys.platform != "darwin" or platform.mac_ver()[0]) else 1)' >/dev/null 2>&1; }
uv_py() { ( unset VIRTUAL_ENV CONDA_PREFIX; cd / && uv python find "$@" 3.12 2>/dev/null ); }   # (uv's own Python - never a venv's)
if ! { [ -d .venv ] && py_ok .venv/bin/python && .venv/bin/python -m pip --version >/dev/null 2>&1; }; then   # (a .venv that works stays)
  PY="$(brew --prefix python@3.12)/bin/python3.12"     # 1. a Python 3.12 that works HERE - found before the old .venv is touched
  if ! py_ok "$PY"; then
    why="$("$PY" -c 'import pyexpat' 2>&1 | grep -o -m1 'Symbol not found: [_A-Za-z0-9]*' || true)"
    echo "   Homebrew's Python 3.12 does not work on macOS $(sw_vers -productVersion 2>/dev/null) (${why:-pip cannot run on it}) - using uv's Python 3.12 instead"
    command -v uv >/dev/null 2>&1 || brew install uv || true
    UV_PYTHON_INSTALL_BIN=0 uv python install 3.12 || true   # (no python3.12 link in ~/.local/bin; offline / an old uv: the check below says what to do)
    PY="$(uv_py --managed-python || uv_py || true)"     # (an old uv has no --managed-python: it looks at its own Pythons first anyway)
    py_ok "$PY" || { echo "No working Python 3.12 on this Mac (nothing was changed): check the internet connection, or update macOS (System Settings > General > Software Update - 26.3 or newer fixes Homebrew's Python), then run  bash setup.sh  again."; exit 1; }
  fi
  if [ -e .venv ] || [ -L .venv ]; then                 # 2. only now the old .venv goes aside (a hand-made 3.11 one, a broken one)
    old=".venv.old-$(date +%Y%m%d-%H%M%S)"; mv .venv "$old"
    [ -L "$old" ] || { printf '*\n' > "$old/.gitignore"; } 2>/dev/null || true   # (git and Claude's searches skip it)
    echo "   The old .venv is not a working Python 3.12 (moved to $old - delete that folder once the setup is done) - building a new one"
  fi
  "$PY" -m venv .venv
fi
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

echo "== 3/5 HyperFrames renderer (npm) + headless Chrome"
npm install
npx hyperframes browser ensure

echo "== 4/5 Config"
[ -f .env ] || { cp .env.example .env; chmod 600 .env; echo "Created .env - open it and paste your GEMINI_API_KEY"; }   # (keys go in it: yours only)
[ -f cookies.txt ] || echo "Missing cookies.txt - see README step 'YouTube cookies'"

echo "== Licence check"
lrc=0; .venv/bin/python yta_license.py "$license_file" || lrc=$?
if [ "$lrc" -ne 0 ]; then echo "Licence verification failed. Check that the signed .key file is valid."; exit 1; fi

echo "== 5/5 Check"
if [ "$(uname)" != "Darwin" ]; then                  # Linux: pip's PyTorch already has CUDA - ensure only checks it (a Mac uses its own chip)
  echo "== GPU check"; PYTHONPATH="$(pwd)" .venv/bin/python tools/gpu_setup.py ensure || true
fi
echo "== yt-dlp check - YouTube downloads in HD"; PYTHONPATH="$(pwd)" .venv/bin/python -m studio.ytdeps ensure --no-canary || true
PYTHONPATH="$(pwd)" .venv/bin/python -m studio.preflight
echo "Done. Start the app with:  bash start_app.sh   then open http://localhost:8765"
