#!/bin/bash
# see.sh <arguments of bosspix.py>: draw pictures and look at them, in a throwaway copy (~/fvf-boss), nothing in the project changes. See extras/REMAKE_GUIDE.md
H=$(dirname "$(realpath "$0")"); R=$(dirname "$(dirname "$(dirname "$H")")"); W=$HOME/fvf-boss; PY=$HOME/fvf-venv/bin/python; [ -x "$PY" ] || PY=python3
[ -f ~/.fvfenv ] && . ~/.fvfenv
[ -d ~/fvf-libs ] && export LD_LIBRARY_PATH=$HOME/fvf-libs/usr/lib/x86_64-linux-gnu
mkdir -p "$W/extras/tools/r3d" "$W/extras/art"
cp "$R"/extras/tools/*.py "$W/extras/tools/"; cp "$H"/*.py "$H"/*.json "$H"/*.cpp "$W/extras/tools/r3d/"
[ -d "$W/extras/art/enemies" ] || cp -r "$R/extras/art/enemies" "$W/extras/art/"
[ -d "$W/extras/art/fighters" ] || cp -r "$R/extras/art/fighters" "$W/extras/art/"
[ -d "$W/extras/art/effects" ] || cp -r "$R/extras/art/effects" "$W/extras/art/"
cd "$W/extras/tools/r3d" || exit 1
[ -f sdf.so ] || g++ -O3 -shared -fPIC -o sdf.so sdf.cpp
"$PY" bosspix.py "$@" 2>&1 | grep -v '^$' | tail -60
