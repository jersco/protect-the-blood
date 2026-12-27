# The ground of the game's map (notes of 2026-12-26)

Branch `t3/realm-ground`: the game's trunk. It stands at `aa41e0363`.
Ground and people are drawn by `life` (github.com/jersco/life, pinned in package.blood and package.lock); pkg/ is the framework's, untouched.

## Files
- `surface.blood`  the land as one smooth surface: heights, water, lift, tap to tile, shadows ending at a shore.
- `ground.blood`   that surface as a mesh in pieces: layers, paints, seasons. `life.Ground` says which pieces are made and let go.
- `relief.blood`   the numbers the mountains are made with (`life.Relief` makes them).
- `map.blood`      `draw_map`: hands seen/worn/season to the ground, lifts every sprite, walk and bend onto it,
                   tints leaf trees by season, lays winter snow pictures over the mountains.
- Soldiers, the chosen and destination lights and marching groups go up with the rest (`Surface.stood`, `carry`);
  `placing.blood` puts its board, ghost and drop up with `Surface.stand`.
- `controls.blood` `life.mesh("ground")` and `life.sprites("world")` over it, same camera, same size.
- `app.blood`      message `Viewed(view)` calls `map.under.look(view)`; the ground is kept while the seed is the same.
- `assets/ground.webp`  nine 512 px textures in 3 x 3, made by `art/surface.py`.
- tests: `ground_slow_tests` (lands of 96..768), `draw_time_slow_tests` (first view), `land_pictures_slow_tests`.

## Decided
- The rules keep square tiles; only the picture leaves them. A tile's middle always shows what the rules say.
- Surface: one number a tile, read through a cubic B-spline a little off its place (noise of 3.1 and 1.25 tiles).
  Kinds are softened (water 2 rounds, wood 1, dry 2) and pushed back until every tile's middle is right.
- Height: water 1 step, town ground 2 (lift 0), `STEP` 7.125 points a step; shores low; no slope toward the eye
  steeper than 1.3 steps a tile, so nothing folds or hides.
- Pieces: 32 x 32 squares, 0.5 x 2^L tiles each, L 0..5, the L with 2^L >= 0.25/scale. First look makes all in view,
  later ones 3 a look; wanted is the view grown by a quarter, kept is the view grown by its own size.
- Number of a piece: ((7-L) << 21) | ((across+down) << 10) | across: coarse under fine, far before near.
  Piece 0 is the open sea and the mist to the world's edge.
- A piece is made again only when what is seen of it, what is worn on it, or wintry/not changes.
- 12 layers in this order: grass, dry, wood, worn, soil, sand, rock, snow, water, foam, surf, mist.
  Texture of each: 0 1 2 3 3 4 5 6 7 8 8 6. Tiles one copy covers: 7 7 7 5 7 7 7 7 9 3 4 11.
- Seasons are paints only (tint, snow cover -0.2/-0.3/-0.1/0.24 mid spring..winter). Snow on the plain needs points,
  so pieces are made again when the cover passes -0.08.

## What `mesh` must do in `life`, as used here
- `life.Mesh.new(frame.wide, frame.high)`; `mesh.textures = life.Textures { source: "asset:ground.webp",
  side: 512, across: 3, down: 3 }`; 12 paints pushed once, rewritten by `season` at every `follow`.
- Paint fields used: texture, tint (alpha too), soft, ragged, cover, band, drift_x, drift_y, vary.
- `mesh.put(number: u32, Vec<life.Patch>)`, `mesh.remove(number)`. Pieces paint in order of their numbers, patches in
  the order given; no depth test.
- `life.Point {x, y, u, v, color}`: x, y in the world's points (already lifted); u, v in copies of the texture; color
  rgb multiplies it (up to 2), color.a is coverage in a layer with an edge, else opacity.
- A patch has at most 33 x 33 points and 6144 u16 indices; a piece at most 12 patches.
- Edge: a = smoothstep(-w, w, color.a + cover - 0.5 + (texel.a - 0.5) * ragged), w = max(soft, one pixel);
  band > 0 leaves only the strip that wide. The texture's alpha never shows.
- `vary` mixes in the same texture larger and turned. Drift repaints 30 times a second only while in view.
- `life.mesh(mut v, key, box, mesh, camera, light) -> Option<life.MeshView {x, y, wide, high, scale}>`: redraws when the view
  moved a quarter of itself or grew/shrank by 1.25. The app answers only while something is missing (`lacks`).
- Held: at most 25 pieces, 2.4 MB (16 bytes a point). Web, Metal, OpenGL draw it; Android's Vulkan painter does
  not and hands the window to OpenGL.

## Measured (GitHub Linux, release, 4 cores)
- New world: surface 3 ms, with the map 8 ms, ground in view 28-30 ms; 20 pieces, 1.2-1.3 MB.
- Lands 96/192/384/768: tables 1.1/3.7/13/48 ms (83 KB..5.3 MB); first view 19/23/29/67 ms; thrown camera, slowest
  look 3.8-4.2 ms; all seen at once 2.5-3.8 ms.
- Mac release, busy machine: first view 88 ms with fog, 27 ms whole.
- Web: 1407 KB to load the first time, compressed, as the build says. Headless Chromium on an M4, phone size (measured
  before the soldiers and king came in): the app's CPU per frame 95 % under 0.6 ms, slowest 6.6 ms. GPU not measured.
- Sprite sheet: 2988 sprites in 4096 x 4065, 66.6 MB of texture, 4.1 MB file. The old ground tiles left it. Held
  back for room: `camp.3` (drawn as `camp.2`) and `store.3` (as `store.2`).

## Open, most wanted by a player first
1. Frames and fill cost on a real phone; fewer layers for a weak one (every layer paints its pixels again).
2. Autumn and bare or snowy trees as pictures (art; the sheet is nearly full). Now tinted: leaf trees are tree_cut
   0,2,3,5,6,8,9; 1,4,7 are conifers.
3. Mountains are rows of equal cones (art: new pieces; land: where they stand).
4. Ice in winter, rivers that visibly flow, cloud shadows, colours from the land's own earth.

## Faults
- In autumn the tint takes the trunk with the leaves: white birch trunks turn rust (bare-tree pictures mend it).
- A shadow cut at a shore ends in a straight upright edge; faint, but visible up close.
- Fish, berries and other stand-ins read as dark lumps.
- On steep hills a tap can name the neighbour (the test allows 1 tile in 500).
- People show in the haze near a neighbouring town; not checked whether those squares are unseen
  (`add_people` asks only whether the hall is seen).
- The camera's aim and the placing card work on the flat map; right only while towns stand at height 2 (lift 0).

## Never tried
iPhone, iPad, any simulator, Android (GL or Vulkan) with this game, a browser with a screen, GPU time, rivers drifting
as seen by a person, the look at night in winter. Played only in headless Chromium with a mouse: build a house, move
its lot, choose a group, march it to a shore and on to hill ground (a soldier group was written into the save).

## Traps
- A layer with an edge must show nothing where its cover is 0, or squares left out show as hard diamonds:
  cover - 0.5 + ragged/2 + soft <= 0.
- Foam's place must be the water's own coverage; put its strength in the colour. Strength in color.a moves the line
  out to sea.
- A winter mountain is the bare picture with the snow picture over it.
- What a sprite, walk or bend says is flat; its height is `lift`. Anything new laid on the map goes through
  `Surface.stand`, and a tap is read with `Surface.tile`, never `Frame.tile`.
- A tint acts about twice as strongly as its number, and tints a whole picture. Blue above red and green turns
  white bark purple.
- `vein check` does not compile test files.

## Run, draw, measure (on this Mac through the queue )
- `vein test` (tests of the game); `vein build web`.
- `vein test --slow --pictures --update -k "the ground at play"`: three places in summer, autumn, winter,
  into pictures/ (not committed). Those of the hash above: `ground-pictures/` beside this note.
- `.toolchain/blood-0.0.23/blood test realm --release -k "lands of every size" -k "ground of a new world" --show-output`
- GitHub for tests and timings: a run on GitHub. Pictures only on the Mac.
