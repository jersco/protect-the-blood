# The art

Everything seen in the game is modelled and painted by the code in this folder. Nothing is taken from another game or from any pack of models or textures.

**In Blood**, all of it with one program and in seconds. The tools under it (shapes, dice, noise, paint, WebP) are `life.craft`, for any game:

    blood run --release realm.art.main -- solids FOLDER [KIND]     # the shapes of all that stands in the land: roster.blood, models/
    blood run --release realm.art.main -- stuffs FILE [NUMBER …]   # what they are made of: ../assets/solids.webp
    blood run --release realm.art.main -- ground FILE              # the ground: ../assets/ground.webp
    blood run --release realm.art.main -- spots FILE               # lamplight, dust and ash on the ground: ../assets/spots.webp
    blood run --release realm.art.main -- signs FILE CODE          # plates, bars, letters: ../assets/signs.webp, ../show/pieces/signs.gen.blood
    blood run --release realm.art.main -- clouds FILE              # the clouds seen from above: ../assets/clouds.webp
    blood run --release realm.art.main -- pictures FOLDER [NAME]   # what the panels show: ../assets/pictures
    blood run --release realm.art.main -- moves FILE               # how people move: ../scene/moves.gen.blood

**Still in Python, and on its way to Blood:** the people, beasts, engines and figures seen up close, and the rooms inside the houses. The Python models of buildings are kept only for the forge (`raw.py`) and for the rooms;
to change a building, change `models/`.

- **No shadows are painted.** Whatever stands throws its own, from its shape (`life.Show.casts`). People and beasts bring a simple one along.
- **People and beasts:** `life.py` makes the wild animals, `folk.py` the townsfolk, soldiers and horses, and `models.py FOLDER [NAME ...]` the figures
  seen up close (king, guards, archers, servants, assassin, outlaws, monsters). `make.sh` does not run these.
- **Siege engines, skeleton:** `python3 engines.py ../assets` makes the ladder, the ram and the tower as one shape in three
  pieces, and `python3 skeleton.py ../assets` what is left of somebody, on the same bones as `folk.py`. `scene/folk` draws
  both with the people.
- **Letters:** both faces in `../assets/fonts` are changed copies, which their licence allows: capitals and figures stand in the
  middle of their line (`hhea` and `OS/2`), and figures are as tall as capitals (`cmap` leads to those of `lnum`).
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
- **The mood:** `solid.py` blackens stone with soot (`SOOT`) and leans and draws up the small houses (`CROOKED`), `gothic.py`
  makes needles of the spires (`NEEDLE`), and `ground.blood` has the colours of the ashen ground.
- **The banners:** `banners.py` makes the banner of a company as a shape: pole, cloth in the town's colour, the sign sewn on it.
- **The fire before the hall:** `hearth.py` makes its stones and charred logs and the trunks round it. How high one sits there is `SEAT`,
  which the pose for it in `../scene/doing.blood` goes with: change both together.
- **Small things of the wild:** `undergrowth.py` makes grass, tufts, flowers, heather and reeds of single blades, each in four files
  from near to far, and stumps, pits and fish. `python3 solid.py WORK ../assets --only grass,stump` makes them anew.
- **The castle:** `castle.py` is the town's hall in three steps, timber hall, stone hall and keep, in limestone (on the
  map), red sandstone or basalt. `interior.py` is the rooms inside, cut open for the lens: floor, the two far walls,
  furniture, and where the king lies or sits. A room is lit by its own hearth and candles, which a shot carries as lamps
  (`job.Shot.lamp`). `rooms.py` draws them with those who stand in them into a sheet of their own,
  `../assets/rooms.webp` with `../rooms.blood`. Where furniture stands is also written in `rules/court/rooms.blood`
  (`Layout.furniture`), by cells: change both together.
- **Gothic parts:** `gothic.py` has the pointed windows, doors, roses, spires, pinnacles and buttresses that the buildings
  and rooms share.
- **Pictures in the panels:** `pictures.blood` photographs what stands in the land from its own shape (a line in `SHOWN` for each), and
  casts the emblems of people, arms and buttons in metal from the strokes in `emblems.blood`. All of them take eight seconds.
  The forged corners of the menus come with them (`corner` in `signs.blood`).
- **What everything is made of:** `stuffs FILE` paints `../assets/solids.webp`, a square for each of `STUFFS` (`stuffs.blood`), in
  ten seconds; `stuffs FILE 0 37` only those two. `paints.blood` has stone, plaster, wood, tiles and straw, `weaves.blood` cloth,
  leather, metal, leaves and coals. `squares.blood` says which is which, what colour each is on the whole (`TONES`: the town's mood
  is kept there) and how much height it may use. The rooms still have those of `mats.py`.
- **The continuous ground's textures:** `ground ../assets/ground.webp` paints ten textures (`ground.blood`), three to a row, each a square that repeats
  over 7 by 7 tiles, lit from its left. Alpha is not clearness: it says which parts show first where a layer fades in.
- **Signs:** `signs.blood` paints what is meant to be flat, each piece one function of the place: the plates under a building that
  is being placed, the bars, numbers and words over a fight, arcs, sights and arrows. It writes the code that knows where each lies.
- **Adaptions:** `raw.py` hands models and single pieces to the forge (`notes/workshop.md`); `adaptions.json` has the recipes
  kept there, `bodies/` the corners of the people as `folk.py` made them, `sheet.json` the stuffs of `solids.webp` in their
  order. `solid.py --only` paints that sheet anew only with `--stuffs`. After a change: `node workshop/forge/store.mjs`.
