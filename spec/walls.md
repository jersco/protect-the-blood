# Walls

In the code: `rules/build/breach.blood` (what they withstand), `rules/build/fence.blood` (prices), `rules/build/parapet.blood` (who stands on them), `rules/army/raze.blood` (how they are hacked down), `show/war/siege.blood` (a storm that is seen).

<!-- table walls -->

| Piece | Price | Withstands | 10 spearmen need | 30 spearmen | 1 ram | 1 catapult |
|---|---|---|---|---|---|---|
| Palisade, a tile | 4 wood | 1125 | 75 s | 28 s | 25 s | 4 stones, 28 s |
| Stone wall, a tile | 1 wood, 7 stone | 3150 | 210 s | 80 s | 70 s | 9 stones, 63 s |
| Gate | 20 wood; in stone 15 wood, 20 stone | 1350 | 90 s | 34 s | 30 s | 4 stones, 28 s |
| Tower | 90 wood, 60 stone | 3600 | 240 s | 92 s | 80 s | 10 stones, 70 s |

<!-- end -->

No more than 24 find room to hack at one place, so a hundred spearmen are not much faster than thirty. From inside, a gate is opened about six times as fast.

## The catapult

In the code: `rules/army/engines.blood`, `show/war/catapults.blood`.

| Rule | Number |
|---|---|
| Stands from the wall | 8.4 tiles |
| Throws | a stone every 7 seconds |
| A stone takes off a wall or gate | 360 |
| Stones for a gate | 4 |
| Stones for a tile of stone wall | 9 |
| Whoever a stone comes down on | is felled, as a rule |

It does no harm to anybody close by, so it needs soldiers with it.

## Room on the wall

<!-- table wall-room -->

| Place | Soldiers |
|---|---|
| Palisade, a tile | 3 |
| Stone wall, a tile | 6 |
| Over a gate | 12 |
| Roof of a tower | 4 |

<!-- end -->

## How far one shoots

<!-- table shooting -->

| From | Bow | Crossbow |
|---|---|---|
| Open ground, in a fight that is seen | 9.00 tiles | 7.50 tiles |
| A wall | 9 tiles | 9 tiles |
| A tower by itself | 10 tiles | - |
| High ground makes it | x1.33 | x1.33 |
| Shot up at a wall it does only | 30 % | 30 % |

<!-- end -->

## How a storm goes

1. Ladders are set up side by side, a siege tower rolls up and drops its bridge, a ram swings at the gate.
2. Men go up one after another. Whoever is up goes at whoever else is on the walk.
3. When the walk is theirs, some climb down inside and open the gate; more than four at the gate go up again behind the last archers.
4. When the gate or a piece of the wall is down, everybody goes in through it.
