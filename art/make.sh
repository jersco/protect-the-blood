#!/bin/sh
# The rooms inside the houses and the placing board, until they too are made in Blood (README.md says how all else is):
#     sh make.sh [WORK]
# Fetches the renderer into WORK (kept for the next time) and builds it. Needs git, python3 with numpy and Pillow, and a Mac with Metal.
set -eu
art=$(cd "$(dirname "$0")" && pwd)
work=${1:-/tmp/realm-art}
rev=3e44b99d7d136432313fad48bf29cf0965a35a85
mkdir -p "$work"
work=$(cd "$work" && pwd)
[ -d "$work/bloodshot" ] || git clone -q https://github.com/anomalyco/bloodshot "$work/bloodshot"
(
    cd "$work/bloodshot"
    git checkout -q "$rev"
    cp "$art/realm_art.film" src/examples/flagship/realm_art.blood
    [ -d .toolchain ] || ./scripts/bloodshot setup
    ./scripts/bloodshot build realm_art
)
python3 -B "$art/rooms.py" "$work/bloodshot/target/realm_art" "$work/rooms" "$art/../assets/rooms.webp" "$art/../show/house/rooms.blood"
python3 -B "$art/board.py" "$art/../assets/board.png"
