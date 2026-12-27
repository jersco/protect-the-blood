# Art (art, assets, realm/sheet.blood), branch t3/realm-art

Every picture is our own: models, textures and lights are Python in `BloodApp/art`, drawn by bloodshot (MIT), a
path tracer. No Blender, no downloaded assets. Keep the README's sentence "our own code" true. `realm/` is public:
no path of a Mac.

## Commands (in art; a Mac with Metal; through the queue)
- `sh make.sh WORK` — everything: fetches and builds the renderer in WORK (rev 3e44b99d…), draws, packs
  `../sheet.blood` + `../assets/sheet.webp`, paints `../assets/ground.webp` and `../assets/board.png`.
  Choose a WORK that is kept (default /tmp/realm-art is not).
- `sh make.sh WORK stills` — a sample town in both looks. `sh make.sh WORK lens` — the rooms inside the hall.
- `python3 pack.py RENDERER WORK/draw ../assets/sheet.webp ../sheet.blood --reuse` — pack again from what was drawn
  (about 11 min). `--only peak.6,deer` draws those into WORK/proof.png and writes nothing else.
- Checks: `vein check`, `vein test`; pictures only on the Mac: `vein test --pictures --update -k town`,
  and `--slow … -k "land from far, on a phone"`; move `realm/pictures` out afterwards.
- GitHub cannot draw: it builds, but bloodshot on Linux refuses "alpha_map and holdout require MetalRT".

## Files
roster.py what is drawn and how much room each needs; homes.py (houses, temple, tower), castle.py (the halls, 3 steps,
lime/sand/basalt), interior.py (rooms, with `places`: name, x, y, z, yaw, pose), works.py, walls.py, sites.py,
nature.py, mountain.py, scatter.py (stumps, saplings, bushes, pits, deer, fish), people.py; mats.py materials and
light; textures.py; flat.py ground tiles and flat pieces; ground.py their painting and colours; surface.py ground.webp
(textures of the ground agent's continuous ground); table.py writes sheet.blood; lens.py, board.py.

## Decided
- Look: `mats.CHOSEN = 'crisp'` (look B) with the warm sun of look A. Sun from one side, shadows on the ground.
- Footprints (roster.CELLS): hall 4; barracks, stable, farm, market, archery, temple, shrine 3; house, camp, quarry,
  mine, mill, store 2; wall, gate, tower 1.
- Town stone follows the land (limestone or red sandstone); a player sees one of them.

## Sizes
- sheet.webp 4096×4074: 4.1 MB file, 66.7 MB in memory. ground.webp 1536×1536 (nine of 512): 2.3 MB file, 9.4 MB.
- Room left: 22 rows. Nothing more fits.
- Largest (thousand pixels): people 3950 + hair 330, mountains 3400, halls 1780 + sand 500, sites 610, old grass tiles 545.
- HELD BACK for room (pack.py `HELD`; the table points at the stand-in): 3rd age of camp, store, quarry, stable,
  barracks, house (drawn as 2nd), and the sandstone halls (drawn as limestone). About 1.47 M pixels.
- Frame cost on a real phone: never measured.

## Pictures wanted, most wanted by a player first
1. Room: once t3/realm-ground is merged, drop from flat.py/table.py: grass, water, sand, wood, hills, shore, meadow,
   litter, scree, foam, fog, veil (frees about 1.25 M px; the ground agent checked: only the old ground.blood calls them). Or a second sheet. Then take
   the HELD entries back.
2. Sandstone halls on the map: after 1, map.blood uses `hall_aged_look(3 + age)` where the land rule says sandstone.
3. Walls (not modelled; agreed with the game agent): all 8 directions of the grid, one cell each; palisade, limestone,
   sandstone; whole, half built, broken (passable, with rubble); gate 1 cell in straight runs, along x or y, open and
   shut; big tower. One Blood function: material, joins as 8 bits (bit 0 = +x, then +x+y, +y, -x+y, -x, -x-y, -y,
   +x-y), piece, state → cuts with their sort offsets, plus shadow; used by map.blood and the fight view. It picks arm,
   end or small round tower itself. A diagonal join counts only when neither straight cell between is wall.
4. Rooms in the game (approved look: floors apart, a tap zooms to one): hall (hall, kitchen, chamber, cellar),
   house 2 (room, loft), keep 7 (gate room, hall, kitchen, stair, guard room, chamber, cellar), 1–3 places each. No rings
   in the pictures, hand the places over as numbers. No place a person can stand may be covered by the floor above
   (in lens.py the hall still covers part of the kitchen: draw floors farther apart or shifted). Own sheet, under
   12 MB per building, let go when the lens closes, about twice the map's detail.
5. Finer people for the rooms (simple face, falling cloth, cloak, hands): king first, beside today's, for a look;
   then queen or king variant, guard, villager, cook, assassin. Map figures stay.
6. Autumn and bare/snowy trees: same order and count as `tree_cut` (10 each); leaf trees are 0,2,3,5,6,8,9. The ground
   branch only tints them today.
7. Debris (stones, corbel, splinters, tiles), after osmosis has its first film.
8. Temple, market, archery, mine, mill, tower are modelled, left out until the rules have them (roster.LATER).

## Open faults
- Sand is paler but still a little pink on screen (shown about 205,182,150; straw would be nearer 212,192,145): lower
  the blue of `ground.SAND`. Water changed little and dry ground is still yellow-olive on today's tiles; the brown/light
  patches in grass still repeat in a lattice. The continuous ground replaces those tiles: judge ground.webp there.
- felled_cut and ford_cut are in the sheet and nothing draws them (ford: stepping stones for Ford tiles).
- Deer and fish stand still (the sheet has walking deer and 4 fish steps). Spent game shows pale stones, not bones.
- Seasons: no spring/autumn/winter art beyond `_snow` mountains.

## Traps
- `--reuse` cuts from old frames even if a model or the roster changed: then delete WORK/draw/{things,night,tex,folk*}.
- Two pictures of one name stop pack.py. A Blood function name must be unique across all of realm (`look` was taken).
- Changing ground.py colours needs pack AND surface.py. ground.webp's alpha is data: load it unpremultiplied.
- `python3 -I` hides numpy and Pillow (user site).
- The renderer copies `realm_art.film` to `.blood` in its own tree; never name it `.blood` here (`vein` would take it).

## Never tried
A real phone or an Android build with this sheet; a browser's memory with it; the lens in the game.

## Pictures to look at (same folder)
art-town.png, art-far.png, art-lens.png.

## Needs from Vein / life
Sprite cuts kept small and drawn larger or mirrored (branch t3/sprite-cuts, 369533930, for `life`): mirroring would
halve the people. Textures compressed on the graphics chip (ASTC) would quarter the sheet's memory: not available.
