# The king and the assassin, as the rules have them

[KING.md](KING.md) is the design. This is its shape in `rules`: `rules/court/king.blood` (the king), `rules/court/court.blood` (the
orders), `rules/court/rooms.blood` (the insides of the houses), `rules/court/shadow.blood`
(the assassin), `rules/minds/odds.blood` (what a try comes to), `rules/land/moon.blood` (the chronicle and the end), `rules/world/view.blood` (what one
player may know), `rules/minds/temper.blood` (the neighbours), `rules/world/stakes.blood` (every number). `trials` plays whole
worlds and shows how they go: `notes/trials.md`.

## Types
- **King** (private to the rules): where he is (a house, a room and a place in it, or on the road with a party), the
  guard (soldiers set aside, each in a room), taster and double, when a wound heals, death, whom he swore to.
- **Room**: a house has a few rooms joined by doors, ways in by door, window or cellar, and in each room one to three
  places. It is data, nothing generated.
- **Assassin** (a `Blade` inside): owner, target, what they are at (raised, ready, on the road, outside, going in,
  inside, looking, striking, going home), the rooms they have seen.
- **Sign**: when, whose town, what (a stranger, a dead dog, a missing key, tracks, gold into a house, poison tasted,
  riders on the way, blood).
- **Odds**: room by room, each with what it risks; they multiply to the whole. The same sum serves the sender, from
  what was seen, the defender, from their own house, and the blow itself.
- **View** (`w.view(me)`): your king, guard and rooms whole; your assassin and what they saw; your signs, the tries in
  your town and what caught assassins said; of every other town only alive, dead or sworn; the chronicle. No other
  field can hold another king's place. The server will later send the View only; towns, parties, reports and news
  move into it, and the screens draw from it alone.

## Orders and refusals
One new order, `Order.Court(Deed)`, and one new refusal, `Refused.Court(Denied)`. `Put(who, spot)` puts the king, the
double, the taster or a guard in a room, or sends a guard home. `Refuge`, `Shelter`, `Welcome`, `Ride`, `Gates`,
`Quiet`, `Swear`, `Hire`, and for the assassin `Raise`, `Send`, `Enter`, `Probe`, `Strike`, `Withdraw`, against one
`Rout`. Called to the crown hill, `Stay`.

## The year and the end
A realm is four years of ten days, and renown is gone. Each year ends in a winter, the same for everybody: fields give
nothing, and it is longer and hungrier than the last. A full moon rises on set nights, closer together, and shows a
rough square for every king. Each shrine gives a gift: seeing farther, healing faster, or hiding your assassin.

The last king alive wins, and those sworn to them win too. Two kings left after 30 days are called to the crown hill;
a day before the end every living king is. Whoever comes fights and one is left. Whoever stays away lives and gives up
the crown, so waiting wins nothing.

## Where this does otherwise than KING.md, and why
1. **An assassin who wounds may stay hidden and strike again, twelve hours later at the soonest.** Raising and travel
   do not fit in a two-day wound, so otherwise no assassin could ever kill. The house is awake then, and both sides are
   shown the worse odds.
2. **The night flight goes to a refuge chosen beforehand.** Being asleep is never why a king dies.
3. **A riding king whose army is wiped out is wounded, not killed**: the first blow only wounds.
4. **The assassin's hidden house is one of your own houses.** Nobody can find it yet.
5. **The guard is your own soldiers**, set aside. No new unit to train, feed or draw.
6. **The long winter is the same for everybody**, each longer and hungrier than the last, so that what is stored must
   last; what grows back comes back less each year, last of all around the middle of the map.
7. **A friend's castle** needs their welcome, as there are no pacts yet. They know where your king sleeps.

## The neighbours
Each town has a character. The bold keep two soldiers at the door, ride with their army and strike at once. The careful
guard the rooms, keep a taster, search and move at a sign, shut their gates, and strike when sure. The treacherous lay a
double in the hall and sleep elsewhere, and send assassins at whoever was just struck.
