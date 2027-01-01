# The studio: seeing a change at once

    ../vein/vein desktop                             the eye beside the game, then "Blood Studio" in the title of its pane

There it stands beside other copies of the game, and "Agents at work" shows who else works in them. Its desk, which reads and writes the
numbers of the source and makes models anew, starts and ends with it.

- A saved `.blood` file is in the running game in two to four seconds, shaders too, with the fight going on.
- **Trials:** a tap plays one. Pause, slowly, again. Everybody in it is watched.
- **Faults:** what moved wrongly, the newest first. A tap on one shows it from above: who stood where, and in white where that one went. "Play it,
  slowly at the end" begins the trial again and goes slowly from two seconds before.
- **Who:** everybody in the fight as they are now, from above: a line goes to whom they are at, a ring is round who stand in each other, and under it
  how many of each side are at a foe, on their way or standing. A tap on one says why they do what they do; "Show them" goes there.
- **States:** the machines of `spec/minds.md` at work: a fighter, a company, what is built, doors, ladders, hordes, herds. How many are at each thing
  now, which ways through the table were gone (bright as it happens) and which never; pressed, a state says what leads out of it and how often. In
  orange whoever was back at once: that is a tremble.
- **Tune:** a slider for each number of the source that asks for one. It is written into the file as it comes to rest, and "Back to" undoes it. In
  Blood: `const NAME: f32 = 0.62` under `/// 0..2 what it is`; or a table with `Studio:` in the comment above it, each line with
  `// low..high what it is`, or without ranges, as for the light of the hours.
- **Light:** hours, seasons, how near, and from which side.

## Models

At the top: Game or Models. There everything the game has stands on shelves, people, beasts and those seen up close too: one at a time on a
stand, in the game's own light and with its own shaders. Drag to turn, pinch or wheel to come nearer. On the right: how fine, which light,
which one of its kind, and what it does, with its time on a slider. The room itself is Life's (`life.studio`); what stands in it is in
`studio/models.blood`.

**Walking one through its states:** a building or a wall shows its machine instead of a list: whole, scarred, holed, ruined, falling, rubble, gone.
The ways that lead on from where it is stand above it; press one and it goes there, broken by the same code as in the town, with its stones, its
dust and its fire. The time can be stopped, slowed and wound back. `show/war/staged.blood` is what plays it. Beasts show theirs the same way.

**The wooden gate and the stone gate** (among the walls) have their doors in them, and are walked through what those can be at: shut, opens,
open, shuts, in a gate that is whole, scarred, holed, ruined or comes down on them. Every second one of its kind lies the other way.
`show/war/hinged.blood` hangs them with the code of `show/war/gates.blood`.

**Struck:** a soldier of each kind, walked through what blows do to a body: reels, thrown down, gets up, held by ice, dies on his feet, falls, lies dead, bones.
On the right stands with what: sword, great blow, spear, arrow, bolt, club, fire, lightning, ice. `show/war/struck.blood` plays it with the fight's own code, and
"Another" is another man, whom the same blow takes another way.

**Changing one:** take anything from the shelf and save its source: `art/models` for what stands in the land,
`art/people`, `art/beasts`, and `art/figures` for those up close, their painted skins too. Two or three
seconds later the new one stands beside the old one, with what is different in numbers: triangles, size, pieces that touch nothing, slivers,
textures out of scale. "Before", "After" and "Both" turn between them. The game has it only after "Keep it". What does not compile leaves the last
one standing and says where it is wrong.

**Textures:** each of the 71 stuffs on a slab and a ball, as the game paints it: flat faces of one colour. Colours and how a stuff is laid
are in `stuffs/stuffs.blood`; there is no picture to paint or keep.

**Effects:** fire, frost, lightning, blood, dust and the rest, one by one, in `studio/effects.blood` with the sizes and colours of the game. Their time can be
stopped, slowed and wound back like anybody's. Save `shader/flares.blood` or `shader/flames.blood` of Life and two seconds later the old and the new burn beside each
other at the same moment; "Keep it" goes on from the new one, which is in the game as soon as it is saved.

**All of a kind:** "The whole shelf" stands everything of a shelf beside each other on the same ground, each as large as it is in the game, drawn by the game
itself; tap one to have it alone.

**How they move:** what is wrong in what somebody does stands in orange over the list of what they can do, with the second it is worst at; pressed, it
shows that moment. `studio/moves.blood` plays every act as the game shows it and hands it to `life.watch.judged`; a test sees to it that there
is no fault in any of them.

## Projects: keeping everything, and getting it back

The room "Projects" lists the games and apps on this Mac: this game, and any other that vein makes, such as the music app. For each it shows what
is kept of it, with pictures. **Open** starts it, **Keep how it is now** keeps it under a name, **Go back** puts it back, **Send to GitHub** sends it.

What is kept is everything the running app saves:

- the studio: which room is open, the model on the stand with its blow, side, moment and light, the trial, and the whole realm with its town,
  armies, hour and land
- the music app: the score as it stands, with its edits

It goes into the project itself, so it goes to GitHub with the code:

    kept/APP/NAME.kept/state          everything the app saves; passwords and keys are emptied first
    kept/APP/NAME.kept/picture.jpg    what it looked like
    kept/APP/NAME.kept/about.json     what it shows, when, and at which commit the game, life and vein were (osmosis and bgpu follow from the lock)

By words, through the desk (or its MCP), `--project NAME` for another than this game:

    … desk.main -- projects                                       all of them, and what is not on GitHub yet
    … desk.main -- projects FOLDER --app sinew --name Sinew       one more
    … desk.main -- keep dusk-town "A grown town at dusk"
    … desk.main -- restore dusk-town                              what was there before is kept: restore before
    … desk.main -- push "The town before the new walls"           kept states and commits; --all takes every changed file along
    … desk.main -- gather dusk-town                               the code it was made with

**On a new Mac:** clone the game, `gather NAME` (fetches the libraries at the commits of that state), open the studio, `restore NAME`.

Before a commit: a state is a whole realm, about 1 MB. Keep the few worth going back to, and write a new one over the old name.

## Several at once

Vein Desktop (`../vein/vein desktop`) shows up to six running games beside each other, each from a checkout of its own, with the list of
what it offers. So several people or agents work on the game at the same time, each in their own worktree:

    git worktree add ../realm-two          a checkout of your own, beside `vein` and `life`
    VEIN_UNSEEN=1 ../vein/vein dev realm.bench mac     runs it without a window; the eye beside it in Vein Desktop shows it
    VEIN_UNSEEN=1 ../vein/vein dev realm.studio mac    the same for every model on the stand and the maps to draw on (studio/offers.blood)
    ../vein/vein do --app realm.bench --seat NAME open_address "/?do=settled:6"

## By words

The window is an app like any other, so `vein do` and `vein mcp` use it:

    vein do tap "Field"
    vein do state                                    what is on, and every fault of it
    vein do state everybody                          with "Who" open: where everybody stands, whom they are at and why
    vein do state machines                           with "States" open: who is at what, the ways gone and those never gone
    vein do state in_each_other                      and who stand in each other
    vein do open_address "/?do=settled:12;hour:dusk"   any step of bench/steps.blood
    vein do open_address "/?model=Swordsman:cut:45:550:3:2"   a model: what it does, from which side in degrees, how far into it in
                                                     thousandths of a second, which one, and the light (0 noon, 1 dawn, 2 dusk, 3 night)
    vein do open_address "/?model=wall.5:holed>falls:45:700"   a building or wall in a state, or on the way from one to another
    vein do open_address "/?model=Stone-gate:gate-whole>shut>opens:-20:900"      a gate, its doors 0.9 s on their way
    vein do open_address "/?model=Swordsman-struck:arrow>stands>falls:45:350:3"   a fighter struck: by what, from what, to what
    vein do picture --out FILE.png

The desk needs no window for these:

    blood run --release realm.studio.desk.main -- judge              all trials, about a minute and a half
    blood run --release realm.studio.desk.main -- judge field ram faults
    blood run --release realm.studio.desk.main -- states             every machine over all trials: how often each way is gone, which never, and who trembles
    blood run --release realm.studio.desk.main -- path stir 1 26 28      one person, picture by picture, and why they do it
    blood run --release realm.studio.desk.main -- at wall 40             where everybody is at that moment, and why
    blood run --release realm.studio.desk.main -- moves knight       what is wrong in how people move: arms too long, hands that jump, feet that slide
    blood run --release realm.studio.desk.main -- facts hall wall    the models in numbers, to find what is wrong without looking
    blood run --release realm.studio.desk.main -- pairs knight       everybody against knights at a fair price
    blood run --release realm.studio.desk.main -- sheet FILE.png hour:dawn hour:noon "hour:night;turn:90"    (with the window open)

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
