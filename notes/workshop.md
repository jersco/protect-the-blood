# The workshop: seeing a change at once

`workshop` is a studio for the running game. It needs `vein dev realm web` and node, and nothing else.

    vein dev web --no-wait     # http://127.0.0.1:8403/, or the address it prints
    node workshop/studio.mjs     # http://127.0.0.1:8410/studio

- A saved `.blood` file is on the screen in one to four seconds, with the game's state kept.
- A saved shader, or a piece that shaders share (`scene/shader/*.blood`), is on the screen in about a third of a second.
- Every marked number has a slider. In a shader: `const NAME: f32 = 0.62` under `/// 0..2 what it is`. In Blood: a `const` table
  with `Studio:` in the comment above it, each line with `// low..high what it is` if it needs a range. Keep writes the
  numbers into the source.
- Frame times, what each kind of drawing costs, and what took long are beside the picture.

By words, with the studio open in a browser: `node workshop/ask.mjs 'CODE'` runs `CODE` there and prints what it
returns. Pictures go to `.vein/studio`.

    go("look:112:132:62;hour:dusk")                      # any of the game's address steps
    tries("name", [{ SNOW: 0.3 }, { SNOW: 0.6 }])        # versions side by side in one picture
    sheet("name", [["noon", "hour:noon"], ["night", "hour:night"]])
    took(12, "again")   ride(3, ways, 60)   profile(act)  # what it costs
    keep()   forget()                                    # write the numbers into the source, or put them back

## The forge

`http://127.0.0.1:8410/studio/forge`: a wall of adaptions of one building or one kind of person, drawn by the game's own
shaders in its own light. It needs only `node workshop/studio.mjs`, not the running game. (Models are exported by
`art/raw.py` when they are first asked for, which needs Python with numpy.)

- **Roll again** (R) throws new ones, **More like this** (M) others like the chosen one. A house is made in 0.15 s, a wall
  of twelve in under one; a slider answers with a draft in about 0.04 s and finishes when it rests.
- **Buildings**: walls, roof, lean, sag and wear by slider, other stuffs, and pieces put on: spires, turrets, wings,
  gargoyles, a dead tree in the yard. They are not mirrored or turned by the dice, since people know where the door is.
- **People**: what they wear, dyes, build and how many in a hundred wear it; and the shape of any one piece of armour.
- **Keep in the game** (K) writes the recipe to `art/adaptions.json` and makes from it `assets/solids/kept.*`,
  `kept.gen.blood` and `scene/outfits.gen.blood`. The next build has it. Take out removes it again.
- A model that is saved in `art/*.py` is made anew on the wall.

`node workshop/forge/store.mjs` makes everything kept again after `art/` was changed, and `--check` says whether it
belongs together. For scripts the page has `forge.show("smithy.2")`, `forge.seed(7)`, `await forge.again()`,
`forge.choose(3)`, `forge.change({ tall: 1.3 })`, `await forge.keep()` and `forge.picture()`.

`adapt.mjs` changes buildings, `bake.mjs` finds light and leaves out what is not seen (as `art/bake.blood` does, checked by
`bake_check.mjs`), `people.mjs` and `pieces.mjs` dress people, `view.mjs` draws, `store.mjs` keeps. The king, the assassin
and the beasts are other figures and are not in it.

## Shaping the land

In the game: Dev, then Shape the land. By words: `dab:lake:102:143:7`, `line:mountain:112:150:122:160:5`, `undo`, `bare`;
the brushes are mountain, level, lake, land, forest and glade. The land is made again from its seed and its strokes, so
rivers and slopes fit themselves to what was done. Towns keep the land they live on. Strokes that the game is to come with
are written in `by_hand` of `rules/land/hand.blood`.
