# The people of a town

How those who are no soldiers go about. In the code: `show/people/` (`people.blood` what each is at, `on_road.blood` and `files.blood` how they go, `flight.blood` who runs from what, `evening.blood` the fire at night); the ways themselves are the rules', `rules/build/ways.blood`; walking, stepping aside and going on from where one was seen are `life.Walk`, which knows nothing of this game.

## What each is at

Everybody you see is one of those you count: there are no extras but a few children, the smith, the fletcher, and one person at home in every house. From near, a house opens: its roof and front are cut away and one sees the room and who is in it. That is only to look at; nothing is ordered there.

| Who | Does |
|---|---|
| Works at wood, stone, iron or food | Goes the whole round of it, over and over: see below |
| Is a smith or a fletcher | While something is being made: fetches iron or wood from the store, works it at the anvil or the bench in the house, where one sees them at it from near, and hangs the arms on the racks in the armoury. Else stands before the house by day |
| Works where nothing comes in | Stands by the house: the store is full, or the house sleeps |
| Builds | Stands about the site and hammers; goes over to the next one when it is done |
| Has nothing to do | Sits or stands at the fire, or strolls from place to place |
| Is told where to go | Goes there, and does what there is to do |
| Is on the walls with stones or oil | Goes up by the stairs, like everybody |

## Who gathers, step by step

| What | From | There | On the way | At the house | Into the store |
|---|---|---|---|---|---|
| Wood | Hall or storehouse | Fells the tree | 2 trunks | Saws each into 6 boards at the camp | 12 wood |
| Stone | Hall or storehouse | Breaks the rock | A rough block | Squares it at the quarry | 8 stone |
| Iron | Hall or storehouse | Breaks the vein | A sack of ore | Smelts it in the mine | 4 iron, as bars |
| Grain, apples, meat, what grows wild | Hall or granary | Works there | A sack | - | 12 food |
| Bread | Hall or granary, with a sack | Bakes, indoors | A tray | - | 24 food |

1. **What is seen is what is counted.** The stores grow as a flow ([economy.md](economy.md)); a round takes as long as that flow needs for one load. What the way leaves of it they are at the tree. Rounds do not change what comes in.
2. **The store is the one the rules count the way to**: the nearest that takes the good.
3. **Hands full, they finish**: when the tree falls meanwhile, they bring home what they have, and only then go to the next.
4. **No two in one track**: each of a gang has a lane, a place at the tree and a place at the camp.
5. **Who may bring nothing stands by the camp**: the store is full. What is in their hands goes in first.
6. **What a town has lies in its stores, and beside its keep** in five steps, from an empty pallet to nearly full (from 8, 30 and 65 in a hundred of the room): boards, sacks, stone and iron beside the keep; boards, stone and iron on the floor of every storehouse; sacks in a granary and grain in its two bins. One sees in from near, and whoever brings something walks in, puts it there and comes out (`show/people/indoors.blood`). Where a store is as near as the keep they go to the store. Arms hang on a rack beside the armoury (from 1, 4, 9 and 18). At a camp, a quarry or a mine the pile is high only while the stores are full. Another king's piles always look the same, so they give nothing away. `show/town/piles.blood`.
7. **Nothing left to dig**: they pick over what lies about the house, and bring that.

The studio has a glade for each of these, with nothing else in it: trials "glade wood", "glade stone", "glade iron", "glade food", "glade bread", "glade all", "glade full" (every store full) and "glade pits" (the four looks of a quarry and of a mine, `art/models/diggings.blood`) (`rules/town/glade.blood`). In the code: `show/people/rounds.blood`, `smiths.blood`, `rules/town/trips.blood`.

## How they go

1. **On the shortest way that is one**: round houses, walls, water and rocks, over bridges, through gates and doorways. Roads are quicker and are taken when they save time.
2. **Never through anything solid.** Who comes to a door goes in at it and is not seen any more; who comes out steps out of it.
3. **On the right side of the way**, and each a little differently, so that two of them are never one.
4. **They step aside** for whoever they meet or pass. Two who go the same way in one place come apart.
5. **They go on from where they are.** Whatever changes, an order, a fight, a new building, a game opened again: they turn and walk from where they were last seen, in the same step.

## When somebody comes who should not

1. Raiders near: whoever is out runs into the hall, or into a watchtower that is nearer.
2. Whoever has no way there crouches where he is.
3. Soldiers near the raiders: the people leave it to them and go on with their work, or run if the fight comes to them.
4. When it is over they come out one after another and go back to what they were at.
5. Whoever is killed is dead. The town has one less, and another comes when there is a bed.

## The numbers

<!-- table folk -->

| Rule | Number | In the code |
|---|---|---|
| People walk in a second | 0.57 tiles | `PACE` |
| They keep off walls and houses about their way by | 0.24 tiles | `STRAYS` |
| They step aside for whoever they meet by up to | 0.29 tiles | `YIELDS` |
| Whoever gathers is at a tree, a rock or in a field at least | 7.00 s | `LEAST_AT_IT` |
| and at most, however seldom a load is counted | 75.00 s | `MOST_AT_IT` |
| They saw or square it at the camp or the quarry, or are in the mine with it | 8.00 s | `Shop.secs` |
| Who brings something to a site puts it down in | 1.20 s | `PUTS_DOWN` |
| Whoever brings a load into a store is in there | 1.80 s | `PUTS_AWAY` |
| Whoever has nothing to do stands about in one place for | 11.00 s | `STANDS_ABOUT` |
| Children out at once, at most | 7 | `CHILDREN` |
| At dusk come over from their houses to the fire | 5 | `COMERS` |
| They run from raiders nearer than | 7 tiles | `SCARED` |
| but leave them to soldiers who are nearer to these than | 5 tiles | `MEETS` |
| Out of one door comes somebody every | 1.10 s | `ONE_OUT` |
| and nobody waits in there longer than | 45.00 s | `LONGEST_QUEUE` |

<!-- end -->
