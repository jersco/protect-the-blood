#!/bin/sh
# The sculptures and dead trees again, all or those of the numbers named:  sh carve.sh WORK [NUMBER …]
# 0 the weeping saint, 1 the gargoyle, 2 the hand, 3 the drowned cathedral, 4 the basin of blood, 5 6 7 dead trees, 8 its pool.
# Writes a picture of each into WORK and its shapes, finest first, into sculpts/; then run solid.py with
# `--only gloom,dead,hall` (README.md says how). Needs git and a Mac with Metal. Half a minute for all of them.
set -eu
art=$(cd "$(dirname "$0")" && pwd)
work=${1:?a folder to work in}; shift
rev=2d430d9
mkdir -p "$work" "$art/sculpts"
work=$(cd "$work" && pwd)
[ -d "$work/sculptor" ] || { git clone -q https://github.com/anomalyco/bloodshot "$work/sculptor"; git -C "$work/sculptor" checkout -q "$rev"; }
cd "$work/sculptor"
cp "$art/sculpt.film" src/examples/flagship/sculpt.blood
[ -d .toolchain ] || ./scripts/bloodshot setup
./scripts/bloodshot build sculpt
[ $# -gt 0 ] || set -- 0 1 2 3 4 5 6 7
one() {
    name=$1 last=1
    case $1 in 0) name=saint ;; 1) name=gargoyle last=2 ;; 2) name=hand ;; 3) name=ruin ;; 4) name=basin ;; 8) name=pool ;; *) name=dead_$(($1 - 5)) last=3 ;; esac
    SCULPT=$1 ./target/sculpt --size 640x640 --scale 1 --still "$work/$name.png" --at f0
    for level in $(seq 0 $last); do
        to=$name.$level
        # The gargoyle that sits on roofs is the coarsest of its three.
        [ "$to" = gargoyle.2 ] && to=beast.1
        LEVEL=$level SCULPT=$1 ./target/sculpt --export-glb "$art/sculpts/$to.glb" --at f0
    done
}
for n in "$@"; do one "$n" & done
wait
