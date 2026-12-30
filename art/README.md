# The art

Every picture on the map is modelled, textured and lit by the code in this folder, and drawn by
[bloodshot](https://github.com/anomalyco/bloodshot) (MIT), a path tracer, at the game's angle. Nothing is taken from
another game or from any pack of models or textures: the textures are painted by `textures.py` from noise.

    sh make.sh /tmp/realm-art          # writes ../assets/sheet.webp and ../sheet.blood
    sh make.sh /tmp/realm-art stills   # a sample town, to judge a look by

`realm_art.film` is the renderer and knows nothing of the game: it reads a job (textures, meshes, materials and
where they stand) and draws it. It is not named `.blood`, as `vein` would take it for part of the app. So a changed
picture compiles nothing.

**In Blood, and more of it with every step:** `blood run --release realm.art.main -- solids FOLDER [KIND]` makes the shapes of all that
stands in the land from `roster.blood` and `models/`; `stuffs FILE [NUMBER …]` paints what they are made of, `ground FILE` the ground, `moves FILE` how people move. The tools under them
(shapes, dice, noise, paint, WebP) are `life.craft`, for any game. The rest of this folder is still Python and follows.

- **What is drawn:** `roster.py` lists every picture and the room it needs. The models: `homes.py` (houses, hall,
  tower, temple), `works.py` (the workshops and fields), `walls.py`, `sites.py` (building sites, rubble, fire),
  `nature.py`, `mountain.py`, `people.py` (people and beasts, posed by their joints), with `parts.py`, `props.py` and
  `mesh.py` under them.
- **Shapes drawn live:** `solid.py` (with `look.c`) makes the buildings, walls and rocks into shapes for the graphics chip,
  `life.py` the wild animals, `folk.py` the townsfolk, soldiers and horses, and `models.py FOLDER [NAME ...]` the figures
  seen up close (king, guards, archers, servants, assassin, outlaws, monsters). `make.sh` does not run these.
- **Siege engines, skeleton:** `python3 engines.py ../assets` makes the ladder, the ram and the tower as one shape in three
  pieces, and `python3 skeleton.py ../assets` what is left of somebody, on the same bones as `folk.py`. `scene/folk` draws
  both with the people.
- **Letters:** `python3 fonts.py ../assets/fonts` settles both faces: capitals and figures in the middle of their line, and
  figures as tall as capitals. Their licence allows a changed copy.
- **Moves:** how people walk, stand on guard, strike and fall is written in `moves/` (`gaits.blood`, `fights.blood`, on the body of
  `body.blood`); `realm.art.main -- moves scene/moves.gen.blood` tells them to the game.
- **The people's cloth:** its folds fell in Blender: `drape/drape.js` lets a coat, a gown, a sleeve, breeches and a cloak drop on
  the body of `drape/spec.py`, and `python3 drapes.py FOLDER` keeps how they lie in `folds.npz`, which `folk.py` reads. The
  numbers `HEADS, HANDS, FEET, LIMBS, RAGGED` at its top say how large those parts are drawn and how torn a hem is; the head's
  is also in `face_at` of `scene/shader/person.blood`. `ROOM` in `fewer.py` is how many triangles people may have from farther off.
- **The soldiers' iron:** `iron.py` beats plates, spikes, horns and torn strips of cloth; `folk.py`, `heavies.py` and `mages.py` put
  their armour together from it. The marks of the hammer, rust and scratches are drawn by `scene/shader/folk.blood`.
  `plates.py` is the same for the king, his guards and the assassin, whose rust and scratches are painted.
- **The people's corners:** after `folk.py`, `iron.py`, `heavies.py` or `mages.py` changed them, the forge's copies must follow:
  `node workshop/forge/store.mjs` (see Adaptions below).
- **The emblem:** `emblem.film` is one tower that wears a crown and weeps blood. Built with Bloodshot it gives `icon.png`
  (`EMBLEM_LOOK=0`), the emblem alone (`1`) and its mask (`2`); `icon-dark.png` and `icon-tinted.png` are made of those two.
  The picture that stands while the game loads, `launch.png` and `launch.webp`, is `launch.html` taken with a browser.
- **Sculptures and dead trees:** `sculpt.film` carves the weeping saint, the gargoyle, the hand, the drowned cathedral, the
  basin of blood and three dead trees out of distance fields with bloodshot's own mesher and thins them; `sh carve.sh WORK
  [NUMBER …]` writes them into `sculpts/*.glb` in half a minute, and `sculpt.py` lays the stuffs of the land on them. Then
  `python3 solid.py WORK ../assets --only gloom,dead,hall` makes them shapes, alone (`gloom`, `dead`) and where they
  sit on a building (`hall`). A new one is a function in `sculpt.film`, a line in its `PLANS` and one in `roster.py`.
- **The music:** `music/` has its notes and its players, see "Music" in `../README.md`.
- **Turned buildings:** `python3 quarters.py ../assets/solids` after them fits the buildings to their lots, so that houses
  stand wall to wall, and works out how the sun reaches them turned each way. It does nothing twice.
  After any `solid.py` run it, then `node ../workshop/forge/store.mjs` for the kept shapes and `node ../workshop/forge/outline.mjs` for the finger.
- **The mood:** `solid.py` blackens stone with soot (`SOOT`) and leans and draws up the small houses (`CROOKED`), `gothic.py`
  makes needles of the spires (`NEEDLE`), and `ground.blood` has the colours of the ashen ground.
- **Only a shape:** the watchtower has no picture in the sheet. `portrait.py` draws the one its panels show from the shape,
  and how high its lookout stands is in `DECKS` in `homes.py` and `deck_of` in `../map.blood`: change both together.
- **The banners:** `banners.py` makes the banner of a company as a shape: pole, cloth in the town's colour, the sign sewn on it.
- **The fire before the hall:** `hearth.py` makes its stones and charred logs and the trunks round it. How high one sits there is `SEAT`,
  which the pose for it in `../scene/doing.blood` goes with: change both together.
- **Small things of the wild:** `undergrowth.py` makes grass, tufts, flowers, heather and reeds of single blades, each in four files
  from near to far, and stumps, pits and fish. `python3 solid.py WORK ../assets --only grass,stump` makes them anew.
- **The meadows:** `meadow.py` paints tall grass, flowers and heather, blade by blade.
- **The castle:** `castle.py` is the town's hall in three steps, timber hall, stone hall and keep, in limestone (on the
  map), red sandstone or basalt. `interior.py` is the rooms inside, cut open for the lens: floor, the two far walls,
  furniture, and where the king lies or sits. A room is lit by its own hearth and candles, which a shot carries as lamps
  (`job.Shot.lamp`). `rooms.py` draws them with those who stand in them into a sheet of their own,
  `../assets/rooms.webp` with `../rooms.blood`. Where furniture stands is also written in `rules/court/rooms.blood`
  (`Layout.furniture`), by cells: change both together.
- **Gothic parts:** `gothic.py` has the pointed windows, doors, roses, spires, pinnacles and buttresses that the buildings
  and rooms share.
- **Pictures in the panels:** `python3 icons.py ..` cuts them out of the sheet into `../assets/pictures`.
  `python3 forged.py ..` paints the forged corners of the menus into the same folder.
- **What everything is made of:** `stuffs FILE` paints `../assets/solids.webp`, a square for each of `STUFFS` (`stuffs.blood`), in
  ten seconds; `stuffs FILE 0 37` only those two. `paints.blood` has stone, plaster, wood, tiles and straw, `weaves.blood` cloth,
  leather, metal, leaves and coals. `squares.blood` says which is which, what colour each is on the whole (`TONES`: the town's mood
  is kept there) and how much height it may use. The pictures in the sheet still have those of `mats.py`.
- **The look:** `mats.py` holds every material, the two looks and the sun. `ground.py` paints the land.
- **Cut and packed:** `pack.py` has the renderer's matte say how much of each pixel is the thing, takes its shadow as
  how much darker the ground is than bare ground, saves the parts in a player's colour again as a pale layer the game
  tints, lays the flat pieces (`flat.py`) and packs all into one sheet; `table.py` writes where each is.
- **Ages:** every building is drawn three times: wood and thatch, stone and tile, pale stone and slate.
- **The sheet's limit:** 4096 pixels a side, as phones and the web take. What the rules do not have yet
  (`roster.LATER`) is modelled but left out. If the rest is still too large, `pack.py` holds pictures back in the order
  of `HELD` (building ages first) and the table points at the age drawn in their place; it says which.
- **The sheet's weight:** it is a WebP of quality 92 (under half the PNG's size, alpha exact), which the Mac, iOS,
  Android and browsers all decode to the full four bytes a pixel in memory. Not done: textures that the graphics chip
  keeps compressed (ASTC on phones) would cut memory by four or more, but need a second file and a fallback.
- **Shadows:** what walks or is low has its shadow in its own picture. Buildings, trees, mountains and walls have it as a
  picture of its own, which the map orders `SHADOW_DROP` down the world as a flat sprite and lifts back by as much
  (`Sprite.lift`): it then comes after the ground of the rows it falls on and under all that stands. Sprites are not
  scaled, so shadows do not lengthen toward evening.
- **Ground** is not in the sheet: the map draws one surface (`ground.blood`) with the textures of `ground.webp`.
- **Mountains:** `peak_cut(n)` for a square of rock 2 (0, 1), 3 (2, 3) or 4 (4, 5) tiles a side, `foothill_cut(n)` for
  a single tile; each with `_snow_cut` to lie over it in winter and `_shadow_cut`. The scree at their feet thins out into the
  ground, so that a piece has no rim; pieces overlap into ranges.
- **Feet:** a building has a little earth and stone against its walls, and paving is ragged at its edge, so that
  neither sits on the ground like a block.
- **The continuous ground's textures:** `ground ../assets/ground.webp` paints ten textures (`ground.blood`), three to a row, each a square that repeats
  over 7 by 7 tiles, lit from its left. Alpha is not clearness: it says which parts show first where a layer fades in.
- **A building's foot** is the middle of its footprint; `<name>_cells()` in the table says how many tiles it covers.
- **The placing board** (`../assets/board.png`) is drawn by `board.py`, apart from the rest: `python3 board.py ../assets/board.png`
  (Pillow).
- **Adaptions:** `raw.py` hands models and single pieces to the forge (`notes/workshop.md`); `adaptions.json` has the recipes
  kept there, `bodies/` the corners of the people as `folk.py` made them, `sheet.json` the stuffs of `solids.webp` in their
  order. `solid.py --only` paints that sheet anew only with `--stuffs`. After a change: `node workshop/forge/store.mjs`.
