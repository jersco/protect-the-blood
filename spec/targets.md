# Who goes for whom

What soldiers and raiders do **by themselves**. An order of yours always goes before it: whoever you send somewhere goes there, whoever you call home comes home.

In the code: `show/war/mind.blood` (when each of them turns on somebody, see [minds.md](minds.md)), `show/war/drill.blood` (what companies go for), `rules/army/raze.blood` and `rules/army/onward.blood` (what comes next).

## What a company goes for, the first that fits

| | When | It goes for |
|---|---|---|
| 1 | Somebody is upon it, though it was sent to somebody farther off | Those who are upon it, and then on to where it was sent |
| 2 | It was sent against a company, a building or a piece of wall | That |
| 3 | It is at a building and is attacked | **A part of it** turns on the attackers, the others go on with the building |
| 4 | It has broken through a wall | The nearest building of the town behind the gap |
| 5 | Its building is down | The next one near by |
| 6 | It is shot at, and is not told to hold | Whoever shoots, even if he stands farther off than it would go otherwise |
| 7 | Others of its side near by are hand to hand and too few | Whoever they fight, through a gate too |
| 8 | A foe it can beat is near, and nothing is left to do | Him |
| 9 | None of these | It stands where it is |

A company told to **Hold** does 1 and 2 only, and turns on those who come right up to it.

## Attacked while at a building

The same for your soldiers, for those of another king and for raiders. Nobody asks the company: each does it for himself.

1. Whoever is struck turns on whoever struck him, at once.
2. Whoever sees a foe near who has not two men at him yet goes for him.
3. The others go on breaking. So one attacker draws two men off, and ten draw them all.
4. When nobody is at him any more he looks about for a moment and goes back to the building.

Raiders heed who comes by their temper: those who came for one house only when he is right behind them, those who break whatever is first from far off. See [raiders.md](raiders.md#three-tempers).

## Whom a man picks

Each looks about three times a second. The nearest is best, and this moves somebody up or down:

| Who looks | Goes first for | Goes last for |
|---|---|---|
| Everybody | Whoever strikes at him; whoever he fights already; whoever stands before his own place in the line | Somebody who has enough men at him; whoever runs away (not when told to hunt) |
| On foot, hand to hand | Those who fight hand to hand | Bows behind them, and horses that ride by |
| Riders | Bows and others who cannot hold a line | Set spears and pikes |
| Bows | Whoever is about to be upon them; then other bows | Whoever is out of their reach |
| On a wall, with a bow | Rams, ladders and climbers; then those at the foot of the wall | Those far off |
| On a wall, by hand | Whoever is up there too; then climbers | |

<!-- table targets -->

| Rule | Number | In the code |
|---|---|---|
| Another company is upon one that was sent farther at | 2.5 tiles | `UPON` |
| Who is shot at goes after the bows, from its post, for | 11.0 tiles | `ANSWERS` |
| And so far to help others of its side who are hand to hand, until there are so many of them to each foe | 2 | `HELPED_BY` |
| It goes round a house or through a gate where that way is at most so many times the straight one | 1.6 | `WAY_ROUND` |
| A bow is turned on whoever comes nearer than | 4.0 tiles | `COMES_NEAR` |
| The next building is looked for within | 6 tiles | `NEARBY` |
| Arrows from high ground go farther by | 33 % | `FROM_ABOVE` |

<!-- end -->

## Arrows

- Each bow shoots when it is ready and has somebody in reach.
- An arrow hits whoever is in its way. In the thick of a fight that can be one of its own side.
- From a hill or a wall it goes a third farther and comes down on heads: twice the harm. From below it does a third.
