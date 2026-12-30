# Soldiers

In the code: life and what a soldier is good against `rules/army/battle.blood`, armour and weapons `rules/army/blows.blood`, prices `rules/world/world.blood`, reach and speed `show/war/field.blood`.

## Who there is

<!-- table soldiers -->

| Who | Price | Made in | Waits for | Takes | Armour | Weapon | Life |
|---|---|---|---|---|---|---|---|
| Spearman | 30 wood, 20 food, 12 gold | Barracks | - | 6 s | Cloth | Point | 400 |
| Pikeman | 25 food, 22 gold | Barracks | Pike | 12 s | Metal | Point | 620 |
| Swordsman | 40 food, 45 gold | Barracks | Sword, Armour | 20 s | Metal | Edge | 940 |
| Archer | 45 wood, 20 food, 16 gold | Barracks | - | 7 s | Cloth | Arrow | 300 |
| Crossbowman | 25 food, 28 gold | Barracks | Crossbow | 14 s | Leather | Bolt | 340 |
| Rider | 60 food, 50 gold | Stable | - | 13 s | Leather | Point | 660 |
| Knight | 90 food, 120 gold | Stable | Sword, Armour | 35 s | Metal | Weight | 1600 |
| King | not made here | - | - | - | Metal | Edge | 9000 |
| Assassin | not made here | - | - | - | Leather | Edge | 6000 |
| Ladder man | 30 wood, 15 food | Barracks | - | 6 s | Cloth | Edge | 240 |
| Ram | 160 wood, 20 gold, 8 iron | Barracks | - | 25 s | timber | - | 4200 |
| Siege tower | 260 wood, 40 gold, 10 iron | Barracks | - | 35 s | timber | - | 6000 |
| Catapult | 200 wood, 40 stone, 60 gold, 12 iron | Barracks | - | 35 s | timber | - | 3800 |
| Mender | 60 food, 90 gold | Sorcerers' tower | - | 20 s | Cloth | Spell | 300 |
| Pyromancer | 60 food, 120 gold | Sorcerers' tower | - | 25 s | Cloth | Spell | 300 |
| Warder | 60 food, 100 gold | Sorcerers' tower | - | 20 s | Cloth | Spell | 300 |
| Gravecaller | 60 food, 160 gold | Sorcerers' tower | - | 30 s | Cloth | Spell | 300 |
| Cryomancer | 60 food, 130 gold | Sorcerers' tower | - | 25 s | Cloth | Spell | 300 |
| Stormcaller | 60 food, 140 gold | Sorcerers' tower | - | 28 s | Cloth | Spell | 300 |

<!-- end -->

Whoever waits for arms stands in line until they hang on the town's racks: see [town.md](town.md#arms).

## On the field

The three blows are what one blow does to a man clad so, with what the soldier is good against counted in. Riders and knights start their charge farther off: their first blow at a gallop is worth much more, see below.

<!-- table soldiers-in-the-field -->

| Who | Reach, tiles | Pace, tiles a second | Between blows, s | One blow on cloth (spearman) | on leather (crossbowman) | on metal (swordsman) |
|---|---|---|---|---|---|---|
| Spearman | 0.70 | 1.35 | 1.8 | 33 | 30 | 25 |
| Pikeman | 0.95 | 1.15 | 2.1 | 46 | 42 | 35 |
| Swordsman | 0.54 | 1.35 | 1.8 | 120 | 57 | 39 |
| Archer | 11.00 | 1.35 | 2.8 | 75 | 60 | 40 |
| Crossbowman | 9.00 | 1.35 | 5.6 | 300 | 240 | 200 |
| Rider | 0.74 | 2.50 | 1.9 | 48 | 74 | 37 |
| Knight | 0.74 | 2.50 | 2.0 | 120 | 120 | 100 |
| King | 0.78 | 1.35 | 1.6 | 300 | 240 | 168 |
| Assassin | 0.62 | 1.75 | 1.3 | 216 | 294 | 121 |
| Ladder man | 0.70 | 1.35 | 1.8 | 18 | 15 | 10 |
| Mender | 4.20 | 1.35 | 5.0 | 0 | 0 | 0 |
| Pyromancer | 4.20 | 1.35 | 5.0 | 177 | 141 | 99 |
| Warder | 4.20 | 1.35 | 5.0 | 0 | 0 | 0 |
| Gravecaller | 4.20 | 1.35 | 5.0 | 41 | 33 | 23 |
| Cryomancer | 4.20 | 1.35 | 5.0 | 93 | 75 | 52 |
| Stormcaller | 4.20 | 1.35 | 5.0 | 135 | 108 | 127 |

<!-- end -->

## Weapon against armour

How much of a blow comes through. Swords slide off iron, points go in better, heavy weapons break what is under it.

<!-- table armour -->

| Weapon | on cloth | on leather | on metal |
|---|---|---|---|
| Edge | 125 % | 100 % | 70 % |
| Point | 110 % | 100 % | 85 % |
| Weight | 100 % | 100 % | 125 % |

<!-- end -->

What one arrow or bolt does:

<!-- table arrows -->

| Shot | on cloth | on leather | on metal | on an engine |
|---|---|---|---|---|
| Arrow | 75 | 60 | 40 | 6 |
| Bolt | 300 | 240 | 200 | 24 |

<!-- end -->

## Who is good against whom

<!-- table prey -->

| Who | Is good against | By how much |
|---|---|---|
| Spearman | Rider, Knight | x2.50 |
| Pikeman | Rider, Knight | x3.00 |
| Swordsman | Spearman, Pikeman | x1.70 |
| Archer | Spearman | their shots, see above |
| Crossbowman | Pikeman, Swordsman, Knight | their shots, see above |
| Rider | Archer, Crossbowman | x1.70 |
| Knight | Spearman, Archer, Crossbowman | x1.50 |
| Assassin | Archer, Crossbowman, King, Mender, Pyromancer, Warder, Gravecaller, Cryomancer, Stormcaller | x1.70 |
| Pyromancer | Ram, Siege tower, Catapult | x1.70 |
| Stormcaller | Pikeman, Swordsman, Knight | x1.70 |

<!-- end -->

## Blows it takes

Two whole men on flat ground, with no blow that is worth more. Nothing is rolled: the same two always need the same number.

<!-- table blows-to-fell -->

| Blows or shots of ... to fell | Spearman | Pikeman | Swordsman | Archer | Crossbowman | Rider | Knight | King | Assassin |
|---|---|---|---|---|---|---|---|---|---|
| Spearman | 13 | 25 | 38 | 10 | 12 | 9 | 26 | 360 | 200 |
| Pikeman | 9 | 18 | 27 | 7 | 9 | 6 | 16 | 258 | 143 |
| Swordsman | 4 | 10 | 25 | 5 | 6 | 12 | 42 | 231 | 106 |
| Archer | 6 | 16 | 24 | 4 | 6 | 11 | 40 | 225 | 100 |
| Crossbowman | 2 | 4 | 5 | 1 | 2 | 3 | 8 | 45 | 25 |
| Rider | 9 | 17 | 26 | 4 | 5 | 15 | 44 | 244 | 137 |
| Knight | 4 | 7 | 10 | 3 | 3 | 9 | 16 | 90 | 75 |
| King | 2 | 4 | 6 | 1 | 2 | 3 | 10 | 54 | 25 |
| Assassin | 2 | 6 | 8 | 1 | 2 | 4 | 14 | 44 | 35 |

<!-- end -->

## Blows that are worth more

They are earned by where and how one strikes, never by luck. Two never add up; the greater counts.

<!-- table feats -->

| Blow | Is worth |
|---|---|
| Struck from behind | x2.00 |
| A rider's blow at a gallop, on foot soldiers | x2.50 |
| A set spear or pike, on a horse that runs into it | x2.00 |
| First blow out of hiding | x2.00 |
| An arrow from high ground on the head | x2.00 |
| Every 5th blow in a row, with none taken between | x2.00 |

<!-- end -->

## The forge

Up to three steps of each. The second step costs 2.5 times the first and the third 6.5 times.

<!-- table forge -->

| Craft | Each step gives | First step costs | Takes |
|---|---|---|---|
| Dagger | Blows cut 15% deeper | 30 iron | 3 min 0 s |
| Cloak | Seen a quarter less on the way and in town | 80 food, 50 gold | 3 min 0 s |
| Boots | Travels 12% faster | 60 food, 40 gold | 2 min 0 s |
| Climbing hooks | Caught a quarter less on a wall | 40 wood, 80 stone, 30 gold | 2 min 0 s |
| King's sword | The king strikes 15% harder | 40 iron | 3 min 0 s |
| King's mail | The king bears 20% more | 60 iron | 4 min 0 s |
| Spears | Spearmen, pikemen and riders hit 12% harder | 100 wood, 40 iron | 3 min 0 s |
| Bows | Archers, crossbowmen and towers hit 12% harder | 140 wood, 40 food, 20 iron | 3 min 0 s |
| Shields | Soldiers take 10% less | 120 wood, 40 iron | 4 min 0 s |
| Axes | 15% more wood from each hand | 60 wood, 80 stone | 2 min 0 s |
| Picks | 15% more stone and gold from each hand | 100 wood, 60 stone | 2 min 0 s |
| Ploughs | 15% more from every field | 120 wood, 40 stone | 2 min 0 s |
| Battlements | The wall holds 30% longer | 80 wood, 200 stone | 5 min 0 s |
| Swords | Swordsmen and knights deal 10% more | 50 iron | 3 min 0 s |
| Plate | Soldiers take 8% less | 60 iron | 4 min 0 s |

<!-- end -->
