#!/bin/sh
# everything that is needed to draw sprites and run the tests (Linux, macOS, or a Claude Code cloud session). Playing and changing the game needs none of it
set -e
cd "$(dirname "$0")/.."
python3 -m pip install -r requirements.txt || python3 -m pip install --break-system-packages -r requirements.txt
command -v g++ >/dev/null || echo "A C++ compiler (g++) is needed to draw sprites: macOS: xcode-select --install, Linux: apt install g++"
python3 -m playwright install chromium || echo "No test browser: tests/ cannot run here, everything else can"
