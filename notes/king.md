# The king and the assassin (branch t3/realm-king)

Final commit `fe2b40299`, contains the framework's branch of 2026-12-26. 68 tests of rules and 24 of realm pass on GitHub.
Not yet merged with soldiers-as-groups (t3/realm): conflicts in bots, orders, shadow (see Traps).
Rules only. **No screen shows any of it yet.** Design: `BloodApp/realm/KING.md`; its shape: `realm/COURT.md`.

## Files (all in `rules` unless said)
- `king.blood` where a king is, guard, wound, death, flight, riding. `court.blood` the one order `.Court(Deed)`.
- `rooms.blood` the insides of houses (data). `shadow.blood` the assassin, signs. `odds.blood` what a try comes to.
- `moon.blood` winter, full moon, shrine gifts, crown hill, chronicle. `view.blood` what one player may know.
- `temper.blood` the neighbours' characters. `stakes.blood` **every number**. `measure/main.blood` balance games.
- Tests: `king_tests`, `shadow_tests`, `moon_tests`, `temper_tests`.

## What a screen calls
- `world.view(me)` is the only door: king (or none), guard, rooms of his house and the double's, your assassin and the
  rooms they saw, signs, attempts (to watch again), confessions, crowns (alive/sworn), guests, chronicle, glimpses
  (full moon).
- `view.king.odds(aim)` for your own house, `view.assassin.odds(aim)` for the sender. Each gives a step per room with
  what it risks: write them into the rooms. For "what if I move this guard": copy `king.rooms`, change it, call
  `reckon(rooms, aim, awake, hidden)`.
- Orders `world.order(land, me, .Court(deed))`; refusals `.Court(denied)` with `denied.words()`; `world.refusal(..)` to
  grey a button. Deeds: Put(who, spot), Refuge, Shelter, Welcome, Ride, Gates, Quiet, Swear, Hire, Raise, Send, Enter,
  Probe, Strike, Withdraw, Rout, Stay. Rooms and places: `Layout.of(kind, level).rooms() / places(room) / doors()`.

## The odds, and why
A try is a product: one factor for each room passed, then the taster (poison only), then the blow. Each factor is
100 minus the chance to be seen. So both sides can see what the number is made of.
- Seen in a room: 2, plus who stands there (guard at door 12, table 10, floor 12, stair 17, by bed 17; taster or double
  6), plus 3 through window or cellar on the first room, plus 5 once the house is awake. A hiding shrine takes a third.
- Blow: knife and poison 96 (10 less when awake). Taster stops poison 40 in 100. Fire passes one room and asks the
  building: wood 70, timber hall 50, stone hall 30, keep 12, less 6 per guard.
- Looking through a house risks 1/8 (careful, a day) or 1/5 (hasty, 8 h) of a strike's chance per room.
- On the way: highway 40 to leave tracks, woods 15 (and half again as slow), +10 if the town has a scout, +30 seeing
  shrine, +30 in winter. Gate: caught 1 + 1 per soldier, at most 8. Wall (waits for night): 4 + 4 per wall level.
- A blow lands 12 h after the first sign at the soonest, never in quiet hours. First hit wounds (heals 2 days, 1 with
  the healing shrine), a second while wounded kills. The house stays awake for that assassin.
- No assassin before day 9 (so no first king falls early). Raise 100 gold, one day. Rout catches 18 in 100, 80 food,
  once in 12 h. Caught: tells truly 45, lies 20, silent 35.

## The year and the end
Realm = 4 years of 10 days. Winter ends each year (1/6 of it, 1/10 of a year longer each time): fields give nothing,
soldiers eat 30% more each winter after the first; regrowth falls 25% a year far out, 8% within 40 tiles of the middle.
Full moons days 6,12,17,21,25,28,31,33,35,37,39, one night, a 6-tile square per king (3 with the seeing shrine).
Two kings left after day 30 are called to the crown hill; a day before the end all are. One comes back. Who stays
away lives and cannot win.

## How to run the balance games
On a machine with `vein` done once (it fetches the compiler), from BloodApp:

    ./.toolchain/blood-0.0.23/blood run --release measure -- 500 4      # worlds, maps

500 worlds take about a minute on 4 cores; 3000 about six. On GitHub:
a run on GitHub
(git add first: only what git knows is sent). To find why a number is off, add counters to World for a run and
take them out again: that is how the double was found to be swallowing blows.

## What 3000 realms of ten neighbours gave
Wins by starting place 9-11% (wanted 5-17). Kings dying by assassin 66% (33-67), army 10, hill 24. Assassins failing at
careful kings 52% (50), reaching careless ones 74% (75). Unwarned deaths 0 of 27000. Realms ending in time 99%, first
king falling after day 10 in 98%.

## Not balanced yet
- Temper wins are lopsided: treacherous 58%, careful 32%, bold 10%. The double is the reason; it draws most blows.
- The end is mostly the hill: half of all realms run to day 40. More should be decided before.
- Kings dying by assassin sit at the top of the wanted band (66 of 33 to 67).
- Only neighbour habits were measured, never people. Bots never use Shelter, Welcome, Hire, Quiet or Stay, so those
  are tested but not balanced.

## Open, most wanted first
1. Screens: the lens (rooms, people, odds written in), signs, assassin's steps, watching a try, crown hill, full moon.
2. The server must grow the View: today a screen can still read towns, parties and reports whole. Kings are safe.
3. Left out on purpose: pacts, the beast, turning a caught assassin, towers/dogs/patrols seeing, night hiding a
   traveller, a moving king visible on the road, the crown hill and the hidden house as places on the map.
4. Speed: about 10 realms a second on 4 cores. 3/4 of the time is `World.seek` (growth.blood) and path search.

## Traps
- `priv fn` is private to its **file**. Type names must be unique in the whole package (my `Plan` hit shape.blood).
- Never put a secret in a `pub` field of World. Anything about another town goes through `view`.
- Room numbers come from players and from before a house grew: check them against `Layout` (two traps found so).
- `advance` stops at `w.ends` (40 days); a test that needs longer sets it.
- The random month (`rules_tests`) finds the bugs. Run it after any change to guards, rides or houses.
- Check with `vein check` (there is no app "rules"); test with `vein test rules`.
- With soldiers as groups (t3/realm), every read of `towns[..].army` for soldiers must become `garrison()`, and guards
  must still eat and take room.
