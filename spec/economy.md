# What a town lives on

What is gathered, what it costs, what is eaten and paid, and how it holds together. Prices of buildings, arms and the hall are in [town.md](town.md), those of soldiers in [soldiers.md](soldiers.md).

In the code: `rules/world/pace.blood` (what one hand brings in), `rules/land/growth.blood` (what runs out and grows back), `rules/land/digs.blood` (one dig to a camp or quarry, and hands shared over them), `rules/town/stores.blood` (how much the stores hold), `rules/town/table.blood` (food), `rules/town/market.blood` and `rules/town/pay.blood` (gold), `rules/town/folk.blood` (who comes and who leaves), `rules/minds/bots.blood` (how a king of the computer's keeps house).

## How it goes round

1. People come to the fire while there are beds and they are glad. Whoever has nothing to do goes to work by himself, unless you have set the numbers.
2. They bring in wood, stone, iron and food. Nobody digs for gold: it comes from taxes, and from what is sold at a market.
3. Wood and stone become buildings, and buildings make room for more people and more work.
4. Iron, wood and gold become soldiers. Those eat nothing from the store but want gold, so a great army lives on taxes, on trade or on war, and iron lies in the land where kings meet.
5. Nothing but your own orders spends anything. What a store has too much of can go to market.

## What it is worth

One coin for everything: the minutes one hand works for it.

<!-- table worth-goods -->

| 20 of | One hand brings them in | Sold for | so a hand selling it earns in a minute | Bought for |
|---|---|---|---|---|
| wood | 2.22 min | 5 gold | 2.25 gold | 10 gold |
| food | 2.00 min | 5 gold | 2.50 gold | 10 gold |
| stone | 3.33 min | 8 gold | 2.40 gold | 16 gold |
| iron | 6.67 min | 16 gold | 2.40 gold | 32 gold |

<!-- end -->

All goods earn about the same at a market, so a town sells what its land has most of, and buying costs twice what selling brings. Where gold is reckoned in work, here and below, it is that of a quarryman whose stone is sold. Taxes bring gold without any hands, but the people like them less the higher they are.

<!-- table worth-soldiers -->

| Soldier | With his arms | One hand works for it | Against a spearman | Counts for, at pay and in a battle nobody sees |
|---|---|---|---|---|
| Spearman | 30 wood, 20 food, 12 gold | 10.33 min | 1.00 x | 1 |
| Archer | 45 wood, 20 food, 16 gold | 13.67 min | 1.32 x | 1 |
| Pikeman | 50 wood, 25 food, 22 gold, 4 iron | 18.56 min | 1.80 x | 1 |
| Crossbowman | 60 wood, 25 food, 28 gold, 8 iron | 23.50 min | 2.27 x | 1 |
| Rider | 60 food, 50 gold | 26.83 min | 2.60 x | 1 |
| Swordsman | 40 food, 45 gold, 28 iron | 32.08 min | 3.10 x | 2 |
| Knight | 90 food, 120 gold, 28 iron | 68.33 min | 6.61 x | 3 |

<!-- end -->

One for one the dear ones win, and they save beds, blood and time in the field. For the same work there are more of the cheap ones, and then it is a matter of who stands against whom. Nobody is good for everything:

<!-- table matches -->

| For the same work | Beats | Is about even with | Loses to |
|---|---|---|---|
| Spearman | Rider, Knight | Archer, Pikeman | Crossbowman, Swordsman |
| Archer | - | Spearman | Pikeman, Crossbowman, Rider, Swordsman, Knight |
| Pikeman | Archer, Rider, Swordsman, Knight | Spearman, Crossbowman | - |
| Crossbowman | Spearman, Archer, Swordsman | Pikeman | Rider, Knight |
| Rider | Archer, Crossbowman | Knight | Spearman, Pikeman, Swordsman |
| Swordsman | Spearman, Archer, Rider | - | Pikeman, Crossbowman, Knight |
| Knight | Archer, Crossbowman, Swordsman | Rider | Spearman, Pikeman |

<!-- end -->

This is measured, not written: two bands that cost the same fight it out in the open field, once small and once large. Archers alone lose to nearly everybody who gets to them. They are for behind a line, or up on a wall. Battles nobody watches are reckoned by the rules and come out the same way, but for those that are about even (`blood run --release realm.arena.main -- worth 240`).

## What there is, and what comes back

<!-- table grows -->

| Thing | Holds | Is there again after |
|---|---|---|
| Tree | 160 wood | 1.5 days |
| Berry bushes | 300 food | 2.0 days |
| A herd | 450 food | 2.0 days |
| Fish | 700 food | 2.0 days |
| Rock | 1200 stone | a new one farther out after 1.0 days |
| Iron ore | 750 iron | a new one farther out after 1.0 days |

<!-- end -->

Rock and ore hold twice as much far from every hall. A worked-out vein always brings a new one farther out, one tile for certain and sometimes a rich three side by side. When nothing is left within reach they go on slowly with deadwood, roots and rubble, at fifteen in a hundred of full pace, and each town has a deep vein at home that never ends, at twenty in a hundred. So nobody is ever stuck, only slow, and going farther pays better than staying home.

Work slows down with the way: at full pace close by, a little less with every tile, never under two fifths. That is the way from the camp to the tree. The way from the camp to the store is a second one:

<!-- table hauled -->

| Tiles to the next store | Wood, stone, gold, iron | Food |
|---|---|---|
| 5 | 100% | 100% |
| 12 | 100% | 77% |
| 20 | 88% | 61% |
| 34 | 73% | 45% |
| 60 | 55% | 30% |
| 90 | 43% | 22% |
| 120 | 35% | 17% |

<!-- end -->

Goods go to the hall or the nearest storehouse, food to the hall or the nearest granary. They go there in loads: 12 wood (two trunks, six boards out of each), 8 stone, 4 iron, 12 food, 24 bread. The stores are counted as a flow, and whoever is seen with a load comes as often as that flow makes one (`rules/town/trips.blood`; who goes where: [people.md](people.md)). So a storehouse beside a far camp is worth its price, and is at risk out there. People at work run from a foe who comes within eight tiles and is not kept off by a whole wall; nothing is made there until it is clear. What comes out of the wilds likes a building better the farther it lies outside the ground its town defends. A store brought down loses its share of what is not safe under the hall: half is spoilt, half lies about for half a minute, and the first company to come by takes it up.

A camp by the wood and a granary by the fields are worth their price. Every camp and every quarry works its own nearest tile, its own wood or vein, so a second camp in a second wood is a second gang in its own wood, and the near ground is used up where the camps stand while the far ground still stands.

## Room in the stores

The hall holds 3,000 of each good, 5,000 at its second level, 8,000 at its third and 12,000 at its fourth. Every storehouse holds 2,500 more of each good, and every granary 2,500 more of food. Gold has no limit. When a good is full its gatherers stop where they are, their digs keeping what is left in them, and they start again by themselves once there is room for a twentieth more. What comes by trade, plunder or a refund may go over the limit; nothing is ever taken away for being over it. So a storehouse is worth building before the stores are full, and what is over can always go to market.

## Food

<!-- table fed -->

| One hand | Brings in a minute | Feeds, normal | Extra | Double |
|---|---|---|---|---|
| On a farm | 10.00 | 3.33 | 2.22 | 1.67 |
| On a farm, all of it baked, the baker counted | 15.00 | 5.00 | 3.33 | 2.50 |
| In an orchard | 8.00 | 2.67 | 1.78 | 1.33 |
| With pigs | 11.00 | 3.67 | 2.44 | 1.83 |

<!-- end -->

In winter fields and orchards give a third in the first year, and less each year after; pigs do not mind. Several kinds of food please people more.

## Gold

<!-- table taxes -->

| Tax | A hundred people pay in a minute | Mood at each meal |
|---|---|---|
| Alms | -30 gold | 4 |
| None | 0 gold | 1 |
| Low | 20 gold | -1 |
| Fair | 40 gold | -2 |
| High | 60 gold | -4 |
| Cruel | 80 gold | -8 |

<!-- end -->

A meal is every half minute. Twelve soldiers serve for their bread. The others are paid at each meal, and when the chest is empty one of them after another lays down his arms and goes to the fire.

<!-- table pay -->

| Soldiers, a swordsman counted twice and a knight three times | Pay in a minute | Fair tax of so many people |
|---|---|---|
| 12 | 0.00 gold | 0.00 |
| 24 | 6.00 gold | 15.00 |
| 48 | 18.00 gold | 45.00 |
| 96 | 42.00 gold | 105.00 |
| 192 | 90.00 gold | 225.00 |

<!-- end -->

## Who comes and who goes

<!-- table comes -->

| Mood | What happens | Every |
|---|---|---|
| 10 | somebody leaves | 26 s |
| 30 | somebody leaves | 35 s |
| 49 | somebody leaves | 43 s |
| 50 | somebody comes | 43 s |
| 70 | somebody comes | 39 s |
| 85 | somebody comes | 36 s |
| 100 | somebody comes | 33 s |

<!-- end -->

Nobody comes while there is no bed, or while too many sit at the fire already.

## How a king of the computer's keeps house

He plays by the same rules and prices, and sees no more than a player does. Every few minutes he looks at his town:

| He asks | And does |
|---|---|
| What is the dearest thing I plan? | Hands go first to the good he is shortest of for that, then to what there is not yet plenty of |
| Do my people eat? | A quarter of them work for food, half in winter |
| Have I iron for the men I mean to arm? | He opens a mine by the nearest red rock and keeps a gang there; what gold is over buys the rest |
| Is there more than the plan and a reserve? | It goes to market; half the reserve too while he is short of gold for his soldiers |
| Is a store full? | It builds a storehouse, or a granary for food, and sells what is over |
| Is there more gold than any plan needs? | It buys iron, then a whole band of soldiers at once |
| Has a company nothing left to do abroad? | It is called home. Walled in, it breaks out |

## Checking that it holds

`blood run --release realm.arena.main -- growth 210` lets ten kings of the computer's play three and a half hours by themselves and tells how their towns stood, what lay in store, who was at work and who stood in whose streets. `-- resumes 10` plays the same realm twice, once in one go and once saved and read back every hour, and says whether both are the same.

What to look for in it:

| Healthy | Sick |
|---|---|
| Halls of level 3 after about an hour, of level 4 after an hour and a half to three hours | A town stands still for half an hour with goods in store |
| Every store moves up and down | One good lies in thousands while another is always at nothing |
| Half of an old army wears armour | Only spears and bows after two hours |
| Beaten towns arm again within the hour | A town without a soldier for longer |
