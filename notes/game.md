# The game: app, rules, soldiers (branch t3/realm)

Hand-over hash: **12a01c5e6** (king, land, the framework's branch of that time, soldiers and their screens). On GitHub Linux at that
commit: `vein check`, 78 rules tests, 26 app tests, all green. The balance program ran before land came in. The
fight fingerprint was last run on macOS before the merges (8ac26a101). One picture of the chosen soldiers was looked at.

The game is `BloodApp/realm` (public repo: no private name, path of a Mac or address in it). `realm/PLAN.md` is the plan,
`realm/KING.md` wins over it. King and assassin: see king.md. Land and art have their own notes.

## Files
- App (`realm/`): `app.blood` state, messages, clock, save. `controls.blood` screen, cards. `map.blood` standing things,
  `ground.blood` the ground, `war.blood` soldiers, walls, fights, `people.blood` villagers, `placing.blood` the build
  board, `troops.blood` choosing and sending soldiers, `warroom.blood` neighbour sheet, `season.blood` season and away.
- Rules (`rules/`, no screen, clock or network; app and server play the same): `world` state, `advance` the event
  loop, `orders` the one way in, `troops` groups on tiles, `fights` who meets whom and the rounds, `battle` one round's
  dice, `parties` carts and reports, `path` ways, `walls` the ring, `lots` footprints, `growth` gathering, `bots`
  neighbours, `season` shrines and the end; `pace` and `stakes` hold the numbers.
- Land: `land`, `shape`, `water`, `homes`, `stock` (their notes).
- `measure` plays many realms for balance. `art` draws the sheet (art notes).

## How to run
From `BloodApp`, on a Mac through the queue: `vein check`, `vein test rules`,
`vein test -k WORDS [--pictures --update]` (pictures stay on the Mac), `vein build web`.
Everything on GitHub: a run on GitHub (git add new files first).

## Decided, with the numbers
- Time: events, no ticks, seconds. A tile takes 600 s outside one's wall, 10 s inside (RING 11), riders alone half,
  carts 1.5×. Climbs and fords add (`land.toll`). Season/realm lengths in `pace.blood`.
- **Troops**: every soldier is in a group on a tile (not the king's guard, who are drafted). 12 groups a town. One order
  `.Send(from, troops, goal)`, goal = Home | Tile | Town | Shrine | Group. Sending part splits (floor 1); same tile and
  same goal joins. A group sees 5 tiles. Orders go on with the app closed.
- **War**: two groups fight only if one is out against the other (group, town, shrine) or the towns are at war (struck in
  the last 3 days, no pact). A pact: sworn either way, or both welcome. Rounds every 300 s, at most 16; attackers who
  have lost 2 in 3 go home; one army at a wall; who is called out takes one blow and does not rejoin that fight. Within
  a town's quiet hours an army waits outside. Fingerprint test: same fights on Linux and macOS.
- **Undo**: a building not finished can be taken back, whole for 1.5 h of world time unless raided, then 3/4.
- Refused orders are said in words; the rules say why (`Refused`, `why_not`).

## Plan of what comes next, most wanted by a player first
1. **Troop screens, the rest.** Now: tap a group of yours, tap the map (ground, enemy, shrine, your hall), card with Stay,
   Home, Let go; a light under the chosen and on where they are bound. Next, when `v.pan(.Frame)` and `v.tap()` land
   (coming): finger rests then draws a frame, mouse left drag draws, right/middle/wheel move the
   map (pass `taps: false` to the camera so double tap does not zoom); right click on the Mac sends; double tap takes all
   of a kind in view; several groups chosen; strip at the foot with kinds, numbers, "half"; ring in the town's colour
   and a strength bar; dotted way with arrival time drawn before letting go; a mark where a guard will stop them; keys
   1-9, escape; a list of groups for screen readers. A formation (spears front, archers behind, riders sides) that
   opens at narrow places. All of it in `troops.blood`; which sprites lie in a rectangle belongs in `life` (`within`).
   Films on a phone and a Mac.
2. **Walls** (decided, not code). Replace the ring: drag a line, builders put it up piece by piece, gates and towers are
   set INTO it. Walls, gates, towers are the heart; before decoration. All 8 directions, no X crossing, a gate is one cell
   on a straight run, progress and damage per cell; art draws a piece from material, 8 join bits, piece, state, gate open
   (the agreed interface is in art.md; no wall pictures are made yet).
   First one page: cost and strength per piece, what a gap means in battle, what blocks whose way (path.blood with land).
   On a gate or tower, soldiers man it.
3. **Castle in three steps**: timber hall, stone hall, keep with towers. A building's step costs wood, stone, gold and
   time and gives health, room, work rate; the town visibly grows. First half a page with numbers for a season. Materials
   differ; maps scale with players; no loop over the whole land each tick (768 a side is 590,000 tiles).
4. **Lens**: a round window that opens into a building with a soft spring. A ten-second browser trial film before code,
   made of general Vein parts.
5. **King and assassin screens** (rules done, no screen; `world.view(me)`): first one page of sketches: the king's screen,
   the assassin's board with odds written into rooms, the full moon evening, what a player sees whose king is dead.
6. Friends in one world: server, join link, `view` for towns too, push (PLAN.md, FRIENDS.md). Nothing is deployed and no
   account was touched; ask first.
- With `stage`/`life`: walkers and sprites move there; a change of namespace, done when it is ready.

## Faults
- A walking chosen group is marked only where it is bound, not under its walkers.
- A chosen group that joins an older one is no longer chosen.
- Defenders in a clash in the open never give way.
- Soldiers walk through their own hall's lot when the way starts or ends in it.
- About 10 realms a second in `measure`; 3/4 of it is `World.seek` and path search.
- Balance moved when soldiers became groups (200 realms of ten; king.md has 3000 before it): treacherous neighbours win
  74% (bold 9%, careful 18%), and 69% of kings die by assassin (wanted 33-67). All other targets hold. Measure again with
  3000 before tuning `stakes.blood`.

## Never tried
iPhone, Android, a simulator, the Mac app, a film of the merged game, a long play by a person. Numbers asked and never
measured: a rules step under 2 ms in the browser with 10 towns × 200 soldiers and 40 groups moving, a path under 1 ms,
120 fps with 300 soldiers. Time only on a calm Mac (alone, nothing else running), never on a server.

## Traps
- `priv fn` is private to its file; names must be unique over a whole folder. `.Some(..)` needs a known type. A binding
  of `is .Some(x)` does not live past its `assert`.
- Change the saved shape or what a saved world means: raise `RULES` (old saves are dropped).
- Run the random month (rules_tests) after any change to groups, guards, rides or houses; it finds the bugs.
- Read soldiers as `towns[t].garrison()` (at home), `.armed()` (all who eat), never count groups yourself.
- A group's way is kept next tile last (`way[len-1]`), its end first (`way[0]`).
- Room numbers from players or from before a house grew: check against `Layout`.

## Wanted of others
Vein: `v.pan(.Frame)`, `v.tap()`, `zoom_by_fingers(taps: false)`, the Mac host sending the right button.
life (branch `first` of its own repository): `world.within(x0, y0, x1, y1, time)` exists (places in sprites and walks,
flat sprites left out; `time` of a `life.Tap`); it applies once the game is on life. Walkers that can be marked.
