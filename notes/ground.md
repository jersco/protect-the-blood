# The ground of the game's map

Ground and people are drawn by `life` (github.com/jersco/life).

## Files
- `show/land/surface.blood`  the land as one smooth surface: heights, water, lift, tap to tile, shadows ending at a shore.
- `show/land/ground.blood`   that surface as a mesh in pieces: layers, paints, seasons. `life.Ground` says which pieces are made and let go.
- `show/land/relief.blood`   the numbers the mountains are made with (`life.Relief` makes them).
- `show/map.blood`      `draw_map`: hands seen/worn/season to the ground, lifts every sprite, walk and bend onto it,
                   tints leaf trees by season, lays winter snow pictures over the mountains.
- Soldiers, the chosen and destination lights and marching groups go up with the rest (`Surface.stood`, `carry`);
  `placing.blood` puts its board, ghost and drop up with `Surface.stand`.
- `app/hud/controls.blood` `life.mesh("ground")` and `life.sprites("world")` over it, same camera, same size.
- `app/app.blood`      message `Viewed(view)` calls `map.under.look(view)`; the ground is kept while the seed is the same.
- `assets/ground.webp`  nine 512 px textures in 3 x 3, made by `art/ground.blood`.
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

## Run, draw, measure
- `vein test` (tests of the game); `vein build web`.
- `vein test --slow --pictures --update -k "the ground at play"`: three places in summer, autumn, winter,
  into pictures/ (not committed).
