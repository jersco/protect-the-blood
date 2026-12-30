#!/bin/sh
# Paints the stuffs of the buildings (stuffs.film) into ../assets/solids.webp. Needs Bloodshot beside this repository,
# or its folder in BLOODSHOT. ONLY=0,37 paints those alone, by their places in sheet.json.
set -e
art=$(cd "$(dirname "$0")" && pwd)
shot=${BLOODSHOT:-$art/../../bloodshot}
raw=$(mktemp)
cp "$art/stuffs.film" "$shot/src/examples/flagship/stuffs.blood"
(cd "$shot" && ./scripts/bloodshot build stuffs)
python3 -c "import sys;from PIL import Image;open(sys.argv[2],'wb').write(Image.open(sys.argv[1]).convert('RGBA').tobytes())" "$art/../assets/solids.webp" "$raw"
SHEET=$raw "$shot/target/stuffs"
python3 -c "import sys;from PIL import Image;Image.frombytes('RGBA',(2048,2304),open(sys.argv[2],'rb').read()).save(sys.argv[1],quality=80,alpha_quality=70,method=6,exact=True)" "$art/../assets/solids.webp" "$raw"
rm "$raw"
