# sh run-times.sh WORKTREE/BloodApp
set -e
here=$(cd "$(dirname "$0")" && pwd)
rm -rf "$here/pkg-times"; mkdir -p "$here/pkg-times"
for f in "$1"/rules/*.blood; do case $f in *_tests.blood|*/package.blood) ;; *) cp "$f" "$here/pkg-times/" ;; esac; done
cp "$here/times.blood.txt" "$here/pkg-times/main.blood"
printf 'Package {\n    name: "realm.rules"\n    version: "0.1.0"\n    entry: "realm.rules.main"\n}\n' > "$here/pkg-times/package.blood"
cd "$here/pkg-times"
"$1/.toolchain/blood-0.0.23/blood" run --release
