# Draws twenty lands from the rules of a worktree: sh run.sh WORKTREE/BloodApp OUT.png
set -e
here=$(cd "$(dirname "$0")" && pwd)
rm -rf "$here/pkg"; mkdir -p "$here/pkg"
for f in "$1"/rules/*.blood; do case $f in *_tests.blood|*/package.blood) ;; *) cp "$f" "$here/pkg/" ;; esac; done
cp "$here/main.blood.txt" "$here/pkg/main.blood"
printf 'Package {\n    name: "realm.rules"\n    version: "0.1.0"\n    entry: "realm.rules.main"\n}\n' > "$here/pkg/package.blood"
cd "$here/pkg"
"$1/.toolchain/blood-0.0.23/blood" run --release > "$here/lands.txt"
python3 "$here/render.py" "$here/lands.txt" "$2"
