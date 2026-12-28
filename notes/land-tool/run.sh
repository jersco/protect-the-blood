# Draws and judges lands made by the rules of a worktree: sh run.sh THE_GAME OUTFOLDER
set -e
here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"; out=$(cd "$2" && pwd)
rm -rf "$out/pkg"; mkdir -p "$out/pkg"
for f in $(find "$1/rules" -name "*.blood"); do case $f in *_tests.blood|*/package.blood) ;; *) cp "$f" "$out/pkg/" ;; esac; done
cp "$here/main.blood.txt" "$out/pkg/main.blood"
printf 'Package {\n    name: "realm.rules"\n    version: "0.1.0"\n    entry: "realm.rules.main"\n}\n' > "$out/pkg/package.blood"
blood=$(ls -d "$1"/../vein/.toolchain/blood-*/blood | tail -1)
(cd "$out/pkg" && "$blood" run --release > "$out/lands.txt")
[ -n "$ONLY" ] && exit 0 # ONLY=1: write the lands, draw and judge them elsewhere
python3 "$here/judge.py" "$out/lands.txt"
python3 "$here/render.py" "$out/lands.txt" "$out/sheet.png" 560 4
python3 "$here/render.py" "$out/lands.txt" "$out/one.png" 1400 1 66
