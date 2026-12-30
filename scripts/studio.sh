#!/bin/sh
# Starts the studio desk's MCP server: builds the desk once, then serves the words on standard input and output.
# Blood is found through BLOOD, then ../vein/.toolchain/*/blood, then the PATH.
cd "$(dirname "$0")/.." || exit 1
if [ -z "$BLOOD" ]; then
    for c in ../vein/.toolchain/*/blood; do
        if [ -x "$c" ]; then BLOOD="$c"; fi
    done
fi
if [ -z "$BLOOD" ] && command -v blood >/dev/null 2>&1; then
    BLOOD=blood
fi
if [ -z "$BLOOD" ]; then
    echo "studio.sh: no Blood found. Set BLOOD to where the blood program is." >&2
    exit 1
fi
export BLOOD
mkdir -p build/studio
"$BLOOD" build realm.studio.desk.main --release -o build/studio/desk-mcp >&2 || exit 1
exec build/studio/desk-mcp mcp
