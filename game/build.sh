#!/bin/bash
# Rebuild the game data and the prototype from the L14H generator, then check them.
# usage: bash game/build.sh        (needs python3 with numpy, scipy, shapely; node for the check)
set -e
cd "$(dirname "$0")/.."
python3 game/scripts/build_manifest.py
python3 game/scripts/build_prototype.py
node game/scripts/test_logic.js
