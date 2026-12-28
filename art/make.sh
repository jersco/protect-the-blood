#!/bin/sh
# Every picture of the game again, with one command:  sh make.sh [WORK]
# Fetches the renderer into WORK (kept for the next time), builds it, draws and packs the sheet, and paints the ground's
# textures and the placing board. `make.sh WORK stills` draws the sample town in both looks into WORK/stills instead,
# `make.sh WORK rooms` the rooms inside the houses and their own sheet, `make.sh
# WORK fighters` those who fight in them, `make.sh WORK beasts` what lives out on the land. Needs git, python3 with numpy and Pillow, and a
# Mac with Metal.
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
renderer="$work/bloodshot/target/realm_art"
case "${2:-}" in
    stills) python3 -B "$art/stills.py" "$renderer" "$work/draw" "$work/stills" ;;
    rooms) python3 -B "$art/rooms.py" "$renderer" "$work/rooms" "$art/../assets/rooms.webp" "$art/../show/house/rooms.blood" ;;
    fighters) python3 -B "$art/fighters.py" "$renderer" "$work/fighters" "$art/../assets/fighters.webp" "$art/../fighters.blood" ;;
    beasts) python3 -B "$art/beasts.py" "$renderer" "$work/beasts" "$art/../assets/beasts.webp" "$art/../beasts.blood" ;;
    *)
        python3 -B "$art/pack.py" "$renderer" "$work/draw" "$art/../assets/sheet.webp" "$art/../show/pieces/sheet.blood"
        python3 -B "$art/surface.py" "$art/../assets"
        python3 -B "$art/board.py" "$art/../assets/board.png"
        ;;
esac
