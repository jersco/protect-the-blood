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

## Other houses, other clothes

`blood run --release realm.art.main -- wall smithy.2 5 FILE.png` throws twelve new smithies in one picture, in three seconds, and
prints the recipe of each: walls, roof, lean, sag and wear, other stuffs, and pieces put on, such as spires, turrets, wings,
gargoyles or a dead tree in the yard (`art/keep/kit.blood`). Another number throws others. They are not mirrored or turned, since
people know where the door is. Copy the one you like into `art/keep/recipes.blood`, give it the next `id`, change what you want by
hand, and

    blood run --release realm.art.main -- kept

makes all that are kept in five seconds, tells the game of them (`kept.gen.blood`) and measures how high they stand. The same makes
them again after a model or a stuff was changed. After `solids` run `measures`, which only measures.

What a few in a hundred of the people wear is written in `scene/outfits.blood`.

## Shaping the land

In the game: Dev, then Shape the land. By words: `dab:lake:102:143:7`, `line:mountain:112:150:122:160:5`, `undo`, `bare`;
the brushes are mountain, level, lake, land, forest and glade. The land is made again from its seed and its strokes, so
rivers and slopes fit themselves to what was done. Towns keep the land they live on. Strokes that the game is to come with
are written in `by_hand` of `rules/land/hand.blood`.
