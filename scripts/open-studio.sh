#!/bin/sh
# Opens the studio for people: the window, and beside it its helper (the desk), which writes into the source what the sliders say, keeps
# maps and finds the projects on this Mac. Both end together, with Ctrl-C.
#     sh scripts/open-studio.sh
set -e
cd "$(dirname "$0")/.."
VEIN="${VEIN:-../vein/vein}"
BLOOD="${BLOOD:-$(ls ../vein/.toolchain/*/blood 2>/dev/null | tail -1)}"
[ -n "$BLOOD" ] || BLOOD=$(command -v blood)
"$BLOOD" run --release realm.studio.desk.main &
desk=$!
trap 'kill $desk 2>/dev/null' EXIT INT TERM
"$VEIN" dev realm.studio mac
