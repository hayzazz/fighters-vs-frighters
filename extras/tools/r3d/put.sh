#!/bin/bash
# put.sh <names>: write the sheets of these characters (p_... = thrown things) from the renders that are there, copy them into extras/art and pack them. See extras/REMAKE_GUIDE.md
H=$(dirname "$(realpath "$0")"); R=$(dirname "$(dirname "$(dirname "$H")")"); W=$HOME/fvf-boss; PY=$HOME/fvf-venv/bin/python; [ -x "$PY" ] || PY=python3
[ -f ~/.fvfenv ] && . ~/.fvfenv
[ -d ~/fvf-libs ] && export LD_LIBRARY_PATH=$HOME/fvf-libs/usr/lib/x86_64-linux-gnu
[ -d "$W/extras/art/enemies" ] || { echo "first look at the pictures with see.sh"; exit 1; }
export POOL=${POOL:-3}; cp "$H"/*.py "$W/extras/tools/r3d/"; cd "$W/extras/tools/r3d" || exit 1; set -e
for n in "$@"; do
  case $n in
    p_*) "$PY" bosspix.py --props "$n"; f=$("$PY" -c "import sys; from bossrows import PROPS; print(PROPS[sys.argv[1]])" "$n"); cp "$W/extras/art/effects/$f".* "$R/extras/art/effects/";;
    john*|jane*|jones|jaggy|jracula*|jasper|jackson|jackson_ride|juno|jacques*|jragon|jerome|jupiter) "$PY" bosspix.py --make "$n"; cp "$W/extras/art/fighters/$n".* "$R/extras/art/fighters/";;      # the Fighters that are done
    *) "$PY" bosspix.py --make "$n"; cp "$W/extras/art/enemies/$n".* "$R/extras/art/enemies/";;
  esac
done
cd "$R"; "$PY" extras/tools/pack.py | tail -4
