# Walls

In the code: `rules/build/breach.blood` (what they withstand), `rules/build/fence.blood` (prices), `rules/build/parapet.blood` (who stands on them), `rules/army/raze.blood` (how they are hacked down), `show/war/siege.blood` (ladders, rams, towers), `show/war/stormers.blood` (who does what at a storm).

<!-- table walls -->

| Piece | Price | Withstands | 10 spearmen need | 30 spearmen | 1 ram | 1 catapult |
|---|---|---|---|---|---|---|
| Palisade, a tile | 4 wood | 1125 | 75 s | 28 s | 25 s | 4 stones, 28 s |
| Stone wall, a tile | 1 wood, 7 stone | 3150 | 600 s | 230 s | 70 s | 9 stones, 63 s |
| Gate | 20 wood; in stone 15 wood, 20 stone | 1350 | 90 s | 34 s | 30 s | 4 stones, 28 s |
| Tower | 90 wood, 60 stone | 3600 | 685 s | 263 s | 80 s | 10 stones, 70 s |

<!-- end -->

No more than 24 find room to hack at one place, so a hundred spearmen are not much faster than thirty. From inside, a gate is opened about six times as fast.

## What a blow does to it

In the code: `show/war/things.blood`. A gate is of wood, whatever the wall beside it is. What is stone of a wall or a tower is work for a ram, a catapult or a ladder.

<!-- table answers -->

| Struck by | On | It feels | One sees |
|---|---|---|---|
| Arrow, bolt | Wood | nothing | it sticks, splinters |
| Arrow, bolt | Stone | nothing | it glances off |
| Sword, spear, axe | Wood | 100 % | splinters |
| Sword, spear, axe | Stone | 35 % | chips, sparks, dust |
| Troll | Wood | 100 % | splinters, dust |
| Troll | Stone | 100 % | chips, dust |
| Ram | Wood | 100 % | splinters, a cloud of dust |
| Ram | Stone | 100 % | chips, a cloud of dust |
| Catapult's stone | Wood | 100 % | splinters, a cloud of dust |
| Catapult's stone | Stone | 100 % | chips, a cloud of dust |
| Fire that bursts | Wood | 90 points | splinters, it burns |
| Fire that bursts | Stone | nothing | soot |

<!-- end -->

Fire bursts harm only what is another town's. How a wall goes from whole to rubble, and when a gate opens, is on [minds.md](minds.md).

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
| The roof of a tower | 10 tiles | 10 tiles |
| High ground makes it | x1.33 | x1.33 |
| Shot up at a wall it does only | 30 % | 30 % |

<!-- end -->

## Who stands where at a storm

<!-- table storm -->

| Rule | Number | In the code |
|---|---|---|
| So many wait at one ladder | 6 | `AT_A_LADDER` |
| So many about a siege tower | 10 | `AT_A_TOWER` |
| So many at the gate or the ram | 8 | `AT_A_GATE` |
| Those there is no room for yet stand ready at | 3.9 tiles | `READY_AT` |
| Bows and sorcerers stand at | 5.6 tiles | `SHOOTS_AT` |
| Riders wait at | 7.4 tiles | `RIDES_AT` |
| Side by side they keep | 0.48 tiles | `ELBOW_ROOM` |
| Up on the wall one goes for whoever is nearer than | 7.0 tiles | `UP_HERE` |
| An archer leaves his merlon along the walk for a shot by at most | 2.5 tiles | `ALONG_THE_WALK` |
| By one ladder there are at most so many up on the walk | 6 | `UP_BY_ONE` |
| So much of a wall's length its merlons cover against arrows | 72 % | `MERLONS` |
| Arrows shot upward go wider, for each metre of height, by | 12 cm | `UPHILL` |
| The doors of a gate that fell are gone after | 1.1 s | `DOORS_GO` |
| What fell lies there for | 4 s | `LIES_IN` |
| Townsfolk run from who comes nearer than | 7 tiles | `SCARED` |

<!-- end -->

Everybody has a place that is his until he falls or another way up is free. Nobody carries a ladder about once they are in the town.

Over the passage of a great gate lies a bridge between its towers: it belongs to the walk, higher than the rest of it, and whoever goes from one side of the wall to the other crosses it. Inside the towers nobody has a post.

Bowmen shoot from their line while the others climb. Whoever stands on a wall shows only head and shoulders: the merlons and the wall stop about half of what is shot at them, and an arrow that comes over strikes in full.

## How a storm goes

1. Ladders are set up side by side, a siege tower rolls up and drops its bridge, a ram swings at the gate.
2. Men go up one after another. Whoever is up goes at whoever else is on the walk.
3. When the walk is theirs, some go down the steps inside and open the gate; more than four at the gate go up again behind the last archers. Nobody jumps off a wall.
4. When the gate or a piece of the wall is down, everybody goes in through it, and breaks what stands nearest in the town. Whoever stood on what fell goes down with it.
5. Up on the wall one fights only whoever the walk leads to. When nobody is left on that side of a gap, one goes down the steps and follows the others.
6. The defenders with bows have a place each, two to a tile; those with swords stand half on the walk and half behind the gate.
