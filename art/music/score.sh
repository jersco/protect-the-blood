#!/bin/sh
# The game's music and calls again, all or those named:  sh score.sh WORK [NAME …]   ("at-*" for all that begin so)
# Builds the players (score.film) with bloodshot, has them play songs.mjs and cues.mjs, and writes ../../assets/music and
# ../../assets/calls. Needs git, node, ffmpeg and a Mac or Linux. Two minutes for everything, seconds for one.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
work=${1:?a folder to work in}; shift
rev=2d430d9
mkdir -p "$work"
work=$(cd "$work" && pwd)
[ -d "$work/sculptor" ] || { git clone -q https://github.com/anomalyco/bloodshot "$work/sculptor"; git -C "$work/sculptor" checkout -q "$rev"; }
cd "$work/sculptor"
cp "$here/score.film" src/examples/flagship/score.blood
[ -d .toolchain ] || ./scripts/bloodshot setup
./scripts/bloodshot build score
exec node "$here/score.mjs" "$work/sculptor/target/score" "$work/score" "$@"
