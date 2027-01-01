# The town

In the code: prices `rules/world/world.blood`, what people bring in `rules/world/pace.blood` and `rules/town/table.blood`, people `rules/town/folk.blood`, arms `rules/town/armoury.blood`, what buildings withstand `rules/army/harm.blood`.

## Where a building stands

Checked under the finger and again when it is ordered, by the same rule: `rules/build/territory.blood`.

<!-- table stands -->

| Which | Where |
|---|---|
| House, Barracks, Stable, Watchtower, Market, Armoury, Sorcerers' tower | within 48 tiles of their own hall, and walls and gates too |
| Farm, Lumber camp, Quarry, Iron mine, Smithy, Orchard, Pig yard, Bakery | anywhere |
| Storehouse, Granary | the first within 48 tiles of the hall; each further one wall to wall with another, or within 8 tiles of a place of work whose goods it takes |

<!-- end -->

Nothing at all stands on a neighbour's own ground.

No tile is shut by a mark on the map: the land itself says what can be done on it, by how steep it is (`Land.footing`).

| The ground | Who can use it |
|---|---|
| Goes up or down by a step at most from tile to tile | Everybody walks there, and where it is grass or wood one builds |
| Three steps or more to the tile beside it | Nobody climbs it and nothing is built; one may stand there |
| Five steps or more, some fifty degrees, and every face of a mountain, which are from forty to sixty | Nobody stands there |

Mountains are bodies of a few flat faces (`rules/land/mounts.blood`), and the eye sees the very shape the rules have. They grow where a land is told to have rock, and each face ends where the rock does, so that no way, water or town is buried. Whoever has room keeps a tile off a cliff or a mountain, so that ways run down the middle of a pass.

Nothing stands at the brink or the foot of a cliff, which is where open land is three steps or more higher or lower than the tile beside it. While something is held, the ground round it says where else it could stand: gold is free, pale gold is free once its trees are felled, red is taken, and what has no colour lies beyond the town's land.

## High country and low country

The vale has tables with a sheer rim (`rules/land/tables.blood`). Nobody climbs a rim, stands at its edge or foot, or builds there. One comes up by a ramp, a spur of green land with the road on it, and whoever holds the ramps holds the table. Every king has another place: Every road, over a ramp, through a pass or through a ford, leaves at least nine tiles to walk across at its narrowest, so that an army with its engines comes through.

| King | Where |
|---|---|
| North | On the high country above the lake, thirty-two steps up (some fourteen people), under the mountains |
| East | On a shelf over the sea, twenty steps up |
| South | In the low country by the bay, with open fields |
| West | In a hollow in the woods: from without one can walk up the ring round it, and looks down into the town |

Two small tables belong to nobody: one by the rich iron in the middle, and the downs between east and south.

## Buildings

*Hands* is how many find work there.

<!-- table buildings -->

| Building | Price | Takes | Tiles | Hands | Withstands |
|---|---|---|---|---|---|
| House | 50 wood | 12 s | 2 x 2 | - | 480 |
| Farm | 60 wood | 14 s | 3 x 3 | 5 | 220 |
| Lumber camp | 80 wood | 14 s | 2 x 2 | 6 | 340 |
| Quarry | 100 wood | 20 s | 2 x 2 | 6 | 420 |
| Storehouse | 120 wood, 60 stone | 20 s | 2 x 2 | - | 650 |
| Barracks | 200 wood, 100 stone | 30 s | 3 x 3 | - | 900 |
| Stable | 300 wood, 200 stone | 40 s | 3 x 3 | - | 700 |
| Watchtower | 90 wood, 60 stone | 20 s | 1 x 1 | - | 3600 |
| Iron mine | 120 wood, 40 stone | 25 s | 2 x 2 | 6 | 520 |
| Smithy | 120 wood, 100 stone | 30 s | 2 x 2 | - | 620 |
| Orchard | 40 wood | 12 s | 3 x 3 | 4 | 200 |
| Pig yard | 80 wood, 60 food | 15 s | 2 x 2 | 3 | 300 |
| Bakery | 90 wood, 40 stone | 20 s | 2 x 2 | 2 | 480 |
| Granary | 80 wood | 15 s | 2 x 2 | - | 560 |
| Market | 100 wood | 20 s | 3 x 3 | - | 400 |
| Armoury | 140 wood, 60 stone | 25 s | 2 x 2 | - | 620 |
| Sorcerers' tower | 200 wood, 260 stone, 150 gold | 45 s | 2 x 2 | - | 600 |

<!-- end -->

## The hall

Watchtowers do not count among the buildings; they have a number of their own. A young town needs one of every craft and houses for those who work there, so the first two halls give the most room.

<!-- table hall -->

| Hall | Price | Takes | Buildings | Watchtowers | Beds in the hall | Sorcerers |
|---|---|---|---|---|---|---|
| Level 1 | stands | - | 24 | 8 | 20 | 4 |
| Level 2 | 500 wood, 250 stone | 90 s | 40 | 12 | 32 | 8 |
| Level 3 | 1200 wood, 500 stone, 150 gold | 3 min 0 s | 52 | 16 | 44 | 12 |
| Level 4 | 2600 wood, 1000 stone, 400 gold | 5 min 0 s | 64 | 20 | 56 | 16 |

<!-- end -->

## Gathering

<!-- table gathering -->

| Work | One hand brings in a minute |
|---|---|
| Wood | 9 |
| Stone | 6 |
| Iron | 3 |
| Food, on a farm | 10 |
| Food, in an orchard | 8 |
| Food, with pigs | 11 |
| Food, at the oven | 30 |

<!-- end -->

## Arms

<!-- table arms -->

| Arms | Made in | Price | Takes |
|---|---|---|---|
| Spear | Armoury | 30 wood | 10 s |
| Bow | Armoury | 45 wood | 12 s |
| Lance | Armoury | 30 wood, 10 iron | 15 s |
| Pike | Armoury | 50 wood, 4 iron | 13 s |
| Crossbow | Armoury | 60 wood, 8 iron | 17 s |
| Sword | Smithy | 12 iron | 15 s |
| Armour | Smithy | 16 iron | 23 s |

<!-- end -->

## Food and mood

Several kinds of food please people more. Glad people come sooner; under the mood in the table below they leave.

<!-- table rations -->

| Rations | One eats in a minute | Mood at each meal |
|---|---|---|
| None | 0.00 | -8 |
| Half | 1.50 | -4 |
| Normal | 3.00 | 0 |
| Extra | 4.50 | 4 |
| Double | 6.00 | 8 |

<!-- end -->

## People

<!-- table people -->

| What | Number |
|---|---|
| Beds in a house | 8 |
| Most people in a town | 160 |
| Most soldiers | 200 |
| Nobody new comes while so many are at the fire | 24 |
| Mood at the start | 70 |
| Mood below which people leave | 50 |
| Most arms of a kind on the racks | 40 |

<!-- end -->
