# The land

## Since 2026-12-27 (this holds over all below)
- ONE map is played and made beautiful: seed 66, ten towns. `rules/land/hand.blood` shapes it (`by_hand`) and says where its
  shrines stand (`shrines_by_hand`): the Old Tower in the Gate, a pass through the great range; the Hot Springs in the
  Hollow; the Great Tree in a meadow of the northern woods; the Long Cut, a gorge in the south; the Lone Peak and a mere
  by the first village. Other seeds only have to work.
- What lies where (`stock.blood`): `HOME` by every hall, the first gold and stone in reach of one quarry; `OUTER` at 29
  to 31 steps; rich veins between towns. `Land.nook` looks all round a hall for the best spot: room, fitting ground,
  a straight walk, clear of the rest. The wilds get whole veins, bushes, herds and shoals (`strew`), nothing alone.
- What lives where (`roam.blood`, `lairs`): none within `DOORSTEP` of a hall; one wolf by every town; two outlaws by its
  outer gold; the dead by shrines; trolls and four outlaws on the rich veins; the wilds by their ground, worse the
  farther out. No lair shuts a pass (`Land.shuts`). `RULES` 14.
- `land-tool/run.sh WORKTREE OUTFOLDER` draws 16 lands with all that lies on them and judges them (`judge.py`).

## Since 2026-12-26, evening (what is below is older; where they differ this holds)
- 280 x 280 tiles, 10 towns: a little more than twice the land of before. `RULES` 10: older saves start anew.
- Two great lakes, rivers that wind, forests over most of what is not town, dry or high. Ranges are broad, fork, and
  a few mountains stand alone. Hollows shut in by rock are filled (`close_pits`).
- `life.Relief` makes the mountains with the numbers of `relief.blood`, for the eye only; the rules know rock as tiles nobody walks on. Peaks are
  pyramids of 4 or 5 faces, great and small ones, with gullies cut in (own filter, after the idea of erosion noise).
  `keep_open`: rock never hides ground that can be walked on; one ridge may hide the next. `Surface.behind` tells what
  is hidden, `Surface.under` finds the nearest ground under a finger. `dark` and `open` are for the light.
- The studio (`studio.blood`, `rules/land/hand.blood`): brushes mountain, level, lake, land, forest, glade. By hand:
  Dev, "Shape the land". By address: `?do=dab:mountain:TX:TY:REACH`, `line:lake:X1:Y1:X2:Y2:REACH`, `undo`, `bare`.
  What is painted is kept with the world (`World.strokes`) and laid before towns are placed, so towns keep fair homes.
  `by_hand(seed, towns)` holds what is painted for good on a seed; empty now.

Branch `t3/realm-kinds`, commit 38f63a6ab (check ✓, land tests 40/40, app tests 24/24 on GitHub; far pictures
`--slow --pictures` not run; not tested together with the soldiers on t3/realm). Sheet of twenty worlds: `land-sheet-20.png` beside this file
(red dots towns, yellow squares shrines, purple diamond the beast's place).

## Which files do what
- `rules/land/shape.blood`: the five kinds of world (Spine, Neck, Great River, Inner Sea, Isles), coast, mountain
  ranges and passes, woods, dry ground; `new_land(seed)` puts it all together.
- `rules/land/water.blood`: great river, rivers from a range to the sea, fords (two spits and a shallow lens), lakes,
  crossings between isles, small isles off capes.
- `rules/land/homes.blood`: where towns stand, what holds them, level ground, fishing ponds, shrine spots, the lair.
- `rules/land/land.blood`: `Land` (size, ground, height, items, peaks, sites, shrines, lair), noise, constants.
- `rules/land/stock.blood`: trees, veins, bushes, game, fish; the top-up that makes starts fair.
- `rules/land/growth.blood`: gathering and growing back (stumps, saplings, herds, new veins). Numbers at its top.
- `rules/land/year.blood`, `rules/world/pace.blood`: the four quarters; walking time, season length, yields.
- Drawing of the ground is the ground agent's (`ground.blood`); pictures are the art agent's.

## Rules decided, with numbers
- World 192 x 192, 10 towns. One season = 10 days = one year. PACE 600 s a tile.
- Height 1..12; from 7 (`CRAG`) bare rock nobody crosses; neighbours differ by at most 1 (2 on rock).
- A town: walled square (+-13) dry, level ground reaching the wall's corners, at least 360 buildable tiles of
  529; halls at least 27 tiles apart (usually 33+).
- Protect the blood: each town has one side barred (3 of 16 directions side by side: water, rock or thick wood)
  and at least 2 directions that nothing shuts within 22 tiles.
- Fair start, within (square steps): 40 trees 22, 10 gold 24, 10 stone 24, 8 bushes 22, 2 game 26, 3 fish 28;
  no town more than 10 steps worse than the best. Only what can be walked to counts (`stock.blood` NEEDS).
- Isles: 5 to 7 islands, one or two towns each, straits about 16 wide, waded at one place per neighbour pair
  (and one more). Wading is at most about 6 tiles.
- Great River: 3 to 5 crossings. Every world: up to two narrow rivers, a thread at the spring, to the sea.
- `Land.lair`: highest rock far from towns, marked only; the beast is not built.

## Times (this Mac, release build, size 192, six seeds)
- Make a land 20-40 ms on a calm Mac, up to 160 ms on a busy one. One day of a world with no orders 1-10 ms. Save and read back under 1 ms, ~16 KB
  (only changes are saved; the land is made again from its seed).
- NOT measured: browser (WebAssembly) times, a day with ten busy towns and armies, frame times at this size.
- Nothing a player waits for natively: at worst the land once per load.

## Open, most wanted by a player first
1. Landmarks: 2-3 remembered places a world (lone peak, lake with an island, gorge, waterfall, old ruin, giant
   tree). Shrines can be the ruin and the tree; only the waterfall needs a new picture (art agent agreed 2x2).
2. Stone and earth by region: `rules.Earth { Granite, Limestone, Basalt, Sandstone, Chalk, Clay, Peat }`,
   `Land.earth(tx, ty)` cheap per tile (names agreed with ground and art agents), and which stone and wood lie
   near each home.
3. Sizes: small 128 / 4 towns, large 384 / 20, huge 768 / 40. `Land.size` is already the only size the game
   reads, but the GENERATOR is written for 192 (`USUAL`, `MID` 96, river grid, town grid, lake spots, `TOWNS`).
   Drawing a large map is the likely blocker: `map.blood` copies every sprite each draw.
4. Weather passing over (rain, mist, cloud shadow). 5. Smoothness: frame times were not measured after the new
   lands; no film was made.

## Faults known
- Fords draw as short pale patches; on a narrow river they look rectangular.
- Home clearings show as light roundish patches without trees, most on the isles.
- A few isle towns have only a narrow front (2 open directions of 16).
- Rivers may run near-parallel to each other, or a short stretch straight.
- A town clearing can cut a river with a ragged round end (rare: towns avoid water).
- Growing back does not check that a spot can be walked to (a new tree could appear on an islet).

## Never tried
- Playing a whole season on these lands by hand or with the neighbours; the browser; a phone.
- Seeds beyond about forty for fairness.

## Traps, and how to do it right
- Keep the generator whole numbers only (no f32/f64): the same seed must give the same land natively and as
  WebAssembly. `turn()` and `isqrt()` are there for angles and distance.
- The sea is water of height 0, rivers and lakes are water of height 1: rivers must not spill over the sea,
  clearings may fill river water but not another isle's strait.
- Never fill or clear a plain square or disk: straight edges and stamped circles show at once. Shake by noise.
- After any change to shape, water or homes, draw the sheet and LOOK before tuning a test.
- `priv` names collide across files of one namespace; test files are compiled only by `vein test`.
- A walker check in the app tests depends on seed 66's land: a new shape can move it.

## How to run, draw and measure
- Check: `vein check`. Tests: `vein test rules`, `vein test` (on GitHub with
  a run on GitHub).
- Look at a seed: `new_land(seed)` then `Land.at(tx, ty)`, `Land.height(tx, ty)`, `sites`, `shrines`, `lair`.
  In the game, `realm.SEED` (app.blood) is the world shown; `rules.world_shape(seed)` says its kind.
- Far pictures of five kinds, Mac and phone size: `vein test --slow --pictures -k "land from far"`.

## Needed from Vein, life, osmosis
- Vein: keep drawn ground per chunk (not every sprite copied each draw) before maps larger than 192.
  `Sprite.lift` (height under a sprite) is merged.
- life / osmosis: nothing.

## Names

`named_places` in `rules/land/hand.blood` names the parts of the land shaped by hand; `names.blood` shows them from high up, with the towns that are known and the shrines with what each gives. Only what has been seen is named.
