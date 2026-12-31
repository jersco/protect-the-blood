# The art

Everything seen in the game is modelled and painted by the code in this folder. Nothing is taken from another game or from any pack of models or textures.

**In Blood**, all of it with one program and in seconds. The tools under it (shapes, dice, noise, paint, WebP) are `life.craft`, for any game:

    blood run --release realm.art.main -- solids FOLDER [KIND]     # the shapes of all that stands in the land: roster.blood, models/
    blood run --release realm.art.main -- kept                     # the houses made otherwise, of keep/recipes.blood
    blood run --release realm.art.main -- wall OF SEED FILE        # twelve new ones to choose from
    blood run --release realm.art.main -- measures                 # how high all of them stand: after `solids`
    blood run --release realm.art.main -- spots FILE               # lamplight, dust and ash on the ground: ../assets/spots.webp
    blood run --release realm.art.main -- signs FILE CODE          # plates, bars, letters: ../assets/signs.webp, ../show/pieces/signs.gen.blood
    blood run --release realm.art.main -- clouds FILE              # the clouds seen from above: ../assets/clouds.webp
    blood run --release realm.art.main -- leaves FILE              # painted leaves for the crowns of leaf trees: ../assets/leaves.webp
    blood run --release realm.art.main -- pictures FOLDER [NAME]   # what the panels show: ../assets/pictures
    blood run --release realm.art.main -- people FOLDER [NAME]     # people, horses, siege engines: ../assets/folk
    blood run --release realm.art.main -- beasts FOLDER [NAME]     # the wild animals: ../assets/beasts
    blood run --release realm.art.main -- figures FOLDER PICTURES [NAME]   # those seen up close: ../assets/models, their skins in ../assets
    blood run --release realm.art.main -- moves FILE               # how people move: ../scene/moves.gen.blood

- **No shadows are painted.** Whatever stands throws its own, from its shape (`life.Show.casts`). People and beasts bring a simple one along.
- **People:** `people/` makes the townsfolk, soldiers, sorcerers and horses, the siege engines and what is left of somebody, all on the
  same bones, each shape in three steps from near to far. `body.blood` is a body and what it wears, `iron.blood` beats plates, spikes
  and torn strips, `fighter`, `heavy` and `mage` put the armour together. How cloth hangs is read from `folds.bin`, the folds that a coat,
  a gown, a sleeve and breeches took when a cloth simulation let them drop on a body. The marks of the hammer, rust and scratches are drawn
  by `scene/shader/folk.blood`, where `face_at` of `person.blood` also knows how large a head is drawn (`HEADS`).
- **Beasts:** `beasts/kinds.blood` says how each wild animal is built, `beasts/walking.blood` what all that walk have in common.
- **Figures seen up close:** `figures/` makes the king and all who fight by hand or stand in a room, some thousand triangles each with a
  painted skin. `king.blood` puts him together piece by piece, each by its name; `guards.blood` and `foes.blood` keep some of his pieces,
  paint and bend them otherwise and add their own. The assassin and the wolf have bodies of their own. `coats.blood` has the paints all of
  them mix from, `bones.blood` how a piece hangs on the bones. A new one is a function there and a name in `build.blood`.
- **Letters:** both faces in `../assets/fonts` are changed copies, which their licence allows: capitals and figures stand in the
  middle of their line (`hhea` and `OS/2`), and figures are as tall as capitals (`cmap` leads to those of `lnum`).
- **Moves:** how people walk, stand on guard, strike and fall is written in `moves/` (`gaits.blood`, `fights.blood`, on the body of
  `body.blood`); `realm.art.main -- moves scene/moves.gen.blood` tells them to the game.
- **The studio's icon:** `mark.film`, a drop of blood cast in thick glass with a pale keep set through it; built with Bloodshot it gives `studio/icon.png`.
- **The emblem:** `emblem.film` is one tower that wears a crown and weeps blood. Built with Bloodshot it gives `icon.png`
  (`EMBLEM_LOOK=0`), the emblem alone (`1`) and its mask (`2`); `icon-dark.png` and `icon-tinted.png` are made of those two.
  The picture that stands while the game loads, `launch.png` and `launch.webp`, is `launch.html` taken with a browser.
- **Sculptures and dead trees:** `sculpt.film`, in Blood too, carves the weeping saint, the gargoyle, the hand, the drowned cathedral, the
  basin of blood and three dead trees out of distance fields with Bloodshot's own mesher and thins them. In a checkout of Bloodshot at 2d430d9:
  copy it to `src/examples/flagship/sculpt.blood`, `./scripts/bloodshot build sculpt`, and for each of its `PLANS` and each step from near to far
  `LEVEL=0 SCULPT=5 ./target/sculpt --export-glb sculpts/dead_0.0.glb --at f0`. `models/sculpt.blood` lays the stuffs of the land on them, and
  `solids FOLDER gloom` (or `dead`, `hall`) makes them shapes. A new one is a function in `sculpt.film` and a line in its `PLANS`.
- **Leaf trees:** `leafy.film` grows the seven trees with leaves: round masses cut out of a distance field, dabs of leaves laid over them, a
  ribbed trunk, and how much of the sky each leaf sees kept with it. Made like the sculptures (`src/examples/flagship/leafy.blood`):
  `TREE=0 LEVEL=0 ./target/leafy --export-glb sculpts/leafy.0.0.glb --at f0` for each of its `KINDS` and the four levels, then `solids FOLDER tree`.
- **The music:** `music/` has its notes and its players, see "Music" in `../README.md`.
- **The mood:** `bake.blood` blackens stone with soot and leans the small houses, `models/gothic.blood`
  makes needles of the spires (`NEEDLE`), and `ground.blood` has the colours of the ashen ground.
- **The banners:** `models/banners.blood` makes the banner of a company as a shape: pole, cloth in the town's colour, the sign sewn on it.
- **The fire before the hall:** `models/hearth.blood` makes its stones and charred logs and the trunks round it. How high one sits there is `SEAT`,
  which the pose for it in `../scene/doing.blood` goes with: change both together.
- **Small things of the wild:** `models/undergrowth.blood` makes grass, tufts, flowers, heather and reeds of single blades, each in four files
  from near to far, and stumps, pits and fish. `solids FOLDER grass` makes them anew.
- **The castle:** `models/castle.blood` is the town's hall in three steps, timber hall, stone hall and keep, in limestone (on the
  map), red sandstone or basalt.
- **The rooms inside:** `models/rooms.blood` has the ten there are, cut open to look into: floor, the two far walls, furniture, where
  the fires burn and where the king lies or sits. `solids FOLDER room` makes their shapes and `rooms ../show/house/rooms.gen.blood` tells the
  game the rest. They are lit in the game itself, by their own hearths and candles (`show/house/lit.blood`). Where furniture stands is also
  written in `rules/court/rooms.blood` (`Layout.furniture`), by cells: change both together.
- **Gothic parts:** `models/gothic.blood` has the pointed windows, doors, roses, spires, pinnacles and buttresses that the buildings
  and rooms share.
- **Pictures in the panels:** `pictures.blood` photographs what stands in the land from its own shape (a line in `SHOWN` for each), and
  casts the emblems of people, arms and buttons in metal from the strokes in `emblems.blood`. All of them take eight seconds.
  The forged corners of the menus come with them (`corner` in `signs.blood`).
- **What everything is made of:** `../stuffs/stuffs.blood` has one line for each stuff: its name, how rough it is, and its colour as light
  (the town's mood is kept there). `laid` in the same file says how it is laid: in courses, stones, boards, tiles, straw. There is no
  picture of it: Life paints each stone and board as one flat face (`Shapes.hewn`). `hues.blood` paints the same for the panels' pictures.
- **The ground** has no picture either: flat triangles, with two colours for each sort of ground in `../show/land/ground.blood` (`PLAIN`).
- **Signs:** `signs.blood` paints what is meant to be flat, each piece one function of the place: the plates under a building that
  is being placed, the bars, numbers and words over a fight, arcs, sights and arrows. It writes the code that knows where each lies.
- **Houses made otherwise:** `keep/recipes.blood` says how each of the kept ones differs from its model, `keep/adapt.blood` bends
  it, `keep/kit.blood` has the pieces that may be put to one, and `keep/roll.blood` throws new ones (`../notes/studio.md`).
