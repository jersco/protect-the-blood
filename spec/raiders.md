# Raiders

In the code: `rules/wilds/beasts.blood` (what each kind is), `rules/wilds/raiders.blood` (what they go for), `rules/wilds/omens.blood` (how many), `show/war/horde.blood` (how they fight).

<!-- table raiders -->

| Who | Life | Weapon | One blow | Between blows, s | Reach, tiles | Pace, tiles a second | Soldiers and bows frighten them |
|---|---|---|---|---|---|---|---|
| Outlaw | 500 | Edge | 15 | 1.8 | 0.54 | 1.35 | 170 % |
| Wolf | 600 | Edge | 14 | 1.4 | 0.62 | 2.30 | 90 % |
| Dead | 750 | Edge | 18 | 2.2 | 0.54 | 0.70 | nothing |
| Troll | 4400 | Weight | 170 | 3.4 | 1.00 | 0.80 | nothing |

<!-- end -->

## Blows it takes to fell a soldier

<!-- table raiders-blows -->

| Blows of ... to fell | Spearman | Pikeman | Swordsman | Archer | Crossbowman | Rider | Knight | King | Assassin |
|---|---|---|---|---|---|---|---|---|---|
| Outlaw | 23 | 62 | 94 | 17 | 23 | 44 | 160 | 900 | 400 |
| Wolf | 24 | 69 | 105 | 18 | 25 | 48 | 178 | 1000 | 429 |
| Dead | 19 | 52 | 79 | 14 | 19 | 37 | 134 | 750 | 334 |
| Troll | 3 | 3 | 5 | 2 | 2 | 4 | 8 | 43 | 36 |

<!-- end -->

## Three tempers

A band has one of three tempers, by its number. It is not told beforehand; it is seen when they are there.

<!-- table raiders-tempers -->

| Who | Seek out what they like | Break whatever is first | One house and off |
|---|---|---|---|
| Outlaw | 2 of 6 | 2 of 6 | 2 of 6 |
| Wolf | 3 of 6 | 0 of 6 | 3 of 6 |
| Dead | 2 of 6 | 4 of 6 | 0 of 6 |
| Troll | 2 of 6 | 4 of 6 | 0 of 6 |

<!-- end -->

## How many come

Outlaws, on a night without a full moon, against a town that has not been easy prey so far. Under a full moon it is half as many again. Of trolls never more than four come.

<!-- table raiders-many -->

| Town | 1st night | 3rd | 7th | 14th |
|---|---|---|---|---|
| 16 people, 0 soldiers | 3 | 4 | 4 | 4 |
| 30 people, 6 soldiers | 3 | 5 | 6 | 6 |
| 60 people, 20 soldiers | 5 | 7 | 11 | 14 |
| 120 people, 60 soldiers | 10 | 12 | 16 | 23 |

<!-- end -->

## How a raid goes

1. They come out of their lair at dusk and walk to the town as a loose band.
2. Outlaws and trolls gather 9 tiles before the wall for 15 seconds, out of reach of the bows, and then come all at once. Wolves and the dead do not wait. A wall and a shut gate are solid for everybody, so whoever comes breaks the gate down first and goes for the soldiers behind it once there is a way in.
3. Those who can be frightened come in where the fewest soldiers and bows are.
4. They go for a house, or the people at the fire, by their temper. When it is down they turn to the next, or leave.
5. Soldiers who come near enough are fought; farther off the raiders keep at the house.
6. Wolves and outlaws run when a third of them is left. The dead and trolls never run.
7. Whoever runs is a quarter faster than they came. Soldiers told to hunt run after them, as far as their leash; the others let them go. Whoever is caught turns and fights. Riders catch outlaws; nobody catches a wolf.
8. At cockcrow they go back.

One outlaw in four throws axes, over 4.6 tiles at most and with the harm of an arrow. The others fight by hand. A thrown axe turns over in the air, sticks in the ground or in wood, and glances off stone.

## What the townsfolk do

| When | They |
|---|---|
| Those who come are far, or outside a wall that stands | go on with their work |
| They are near, or in the town | run into the hall or the nearest tower |
| There is no way in | crouch where they are |
| The danger is over | go back to what they were at |

It is the same for a raid by night and for soldiers of another king, in your town and in theirs. In the code: `show/people/flight.blood`.
