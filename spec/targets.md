# Who goes for whom

What soldiers and raiders do **by themselves**. An order of yours always goes before it: whoever you send somewhere goes there, whoever you call home comes home.

In the code: `show/war/mind.blood` (when each of them turns on somebody, see [minds.md](minds.md)), `show/war/choosing.blood` (whom a man picks), `show/war/drill.blood` (what companies go for), `rules/army/raze.blood` and `rules/army/onward.blood` (what comes next).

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

Every line of this can be turned in one place, `show/war/choosing.blood`; the choosing itself is `life.Taste`, which knows nothing of this game. Above all of it stands what a wall is for: who is on the piece that is stormed, who climbs, who rams.

<!-- table tastes -->

| Who picks | A foe who | Counts as so many tiles |
|---|---|---|
| Whoever turns on somebody by himself | has enough men at him | 1.6 farther |
| Whoever turns on somebody by himself | struck him | 0.9 nearer |
| Whoever turns on somebody by himself | goes for him | 0.6 nearer |
| Whoever turns on somebody by himself | is his foe already | 0.4 nearer |
| In a company, on foot | shoots or casts | 3.1 farther |
| In a company, on foot | goes for him; is close by | 4.4 nearer |
| In a company, on foot | rides; is not close by | 4.4 farther |
| In a company, on foot | has enough men at him | 7.6 farther |
| In a company, on foot | is his foe already | 2.0 nearer |
| In a company, on foot | runs away | 88.9 farther |
| In a company, on foot | is not of those he was sent against | 8.9 farther |
| In a company, on foot | each tile to the side of his own place | 3.8 farther |
| In a company, on foot | each man who is at him already | 1.1 farther |
| In a company, riding | shoots or casts | 3.6 nearer |
| In a company, riding | goes for him; is close by | 4.4 nearer |
| In a company, riding | has enough men at him | 7.6 farther |
| In a company, riding | is his foe already | 2.0 nearer |
| In a company, riding | runs away | 88.9 farther |
| In a company, riding | is not of those he was sent against | 8.9 farther |
| In a company, riding | each tile to the side of his own place | 3.8 farther |
| In a company, riding | each man who is at him already | 1.1 farther |
| In a company, with a bow | is about to be upon him | 177.8 nearer |
| In a company, with a bow | has a bow | 133.3 nearer |
| In a company, with a bow | is out of reach | last of all |
| In a company, with a bow | goes for him | 4.4 nearer |
| In a company, with a bow | rides; is not close by | 4.4 farther |
| In a company, with a bow | has enough men at him | 7.6 farther |
| In a company, with a bow | is his foe already | 2.0 nearer |
| In a company, with a bow | runs away | 88.9 farther |
| In a company, with a bow | is not of those he was sent against | 8.9 farther |
| In a company, with a bow | each tile to the side of his own place | 3.8 farther |
| In a company, with a bow | each man who is at him already | 1.1 farther |
| In a company, a sorcerer | goes for him | 4.4 nearer |
| In a company, a sorcerer | rides; is not close by | 4.4 farther |
| In a company, a sorcerer | has enough men at him | 7.6 farther |
| In a company, a sorcerer | is his foe already | 2.0 nearer |
| In a company, a sorcerer | runs away | 88.9 farther |
| In a company, a sorcerer | is not of those he was sent against | 8.9 farther |
| In a company, a sorcerer | each tile to the side of his own place | 3.8 farther |
| In a company, a sorcerer | each man who is at him already | 1.1 farther |
| On a wall, by hand | shoots or casts | 2.2 farther |
| On a wall, by hand | is out of reach | last of all |
| On a wall, by hand | goes for him; is close by | 3.1 nearer |
| On a wall, by hand | rides; is not close by | 3.1 farther |
| On a wall, by hand | has enough men at him | 5.2 farther |
| On a wall, by hand | is his foe already | 1.4 nearer |
| On a wall, by hand | runs away | 61.5 farther |
| On a wall, by hand | is not of those he was sent against | 6.2 farther |
| On a wall, by hand | each tile to the side of his own place | 2.6 farther |
| On a wall, by hand | each man who is at him already | 0.8 farther |
| On a wall, with a bow | has a bow | 92.3 nearer |
| On a wall, with a bow | is out of reach | last of all |
| On a wall, with a bow | goes for him | 3.1 nearer |
| On a wall, with a bow | rides; is not close by | 3.1 farther |
| On a wall, with a bow | has enough men at him | 5.2 farther |
| On a wall, with a bow | is his foe already | 1.4 nearer |
| On a wall, with a bow | runs away | 61.5 farther |
| On a wall, with a bow | is not of those he was sent against | 6.2 farther |
| On a wall, with a bow | each tile to the side of his own place | 2.6 farther |
| On a wall, with a bow | each man who is at him already | 0.8 farther |
| Without a company, by hand | has enough men at him | 2.6 farther |
| Without a company, by hand | goes for him | 0.6 nearer |
| Without a company, by hand | is his foe already | 0.5 nearer |
| Without a company, by hand | shoots or casts | 1.6 farther |
| Without a company, by hand | rides; is not close by | 2.0 farther |
| Without a company, by hand | each tile to the side of his own place | 0.6 farther |
| Without a company, by hand | each man who is at him already | 0.6 farther |
| Without a company, riding | has enough men at him | 2.6 farther |
| Without a company, riding | goes for him | 0.6 nearer |
| Without a company, riding | is his foe already | 0.9 nearer |
| Without a company, riding | shoots or casts | 1.6 nearer |
| Without a company, riding | each man who is at him already | 0.6 farther |
| Without a company, from afar | is his foe already | 0.5 nearer |
| A beast at a company's line | is his foe already | 1.8 nearer |
| A beast at a company's line | each tile to the side of his own place | 3.6 farther |
| A beast at a company's line | each man who is at him already | 1.6 farther |

<!-- end -->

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
