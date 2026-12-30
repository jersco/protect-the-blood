# The people of a town

How those who are no soldiers go about. In the code: `show/people/` (`people.blood` what each is at, `on_road.blood` and `files.blood` how they go, `flight.blood` who runs from what, `evening.blood` the fire at night); the ways themselves are the rules', `rules/build/ways.blood`; walking, stepping aside and going on from where one was seen are `life.Walk`, which knows nothing of this game.

## What each is at

Everybody you see is one of those you count: there are no extras but a few children.

| Who | Does |
|---|---|
| Works at wood, stone, gold or food | Goes out from the camp, works, carries it home and puts it down, over and over |
| Works in a building | Goes in at its door, is in there, and comes out again |
| Builds | Stands about the site and hammers; goes over to the next one when it is done |
| Has nothing to do | Sits or stands at the fire, or strolls from place to place |
| Is told where to go | Goes there, and does what there is to do |
| Is on the walls with stones or oil | Goes up by the stairs, like everybody |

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
| One at a tree, a rock or in a field works, before they carry it home | 9.00 s | `AT_IT` |
| They put it down in | 1.20 s | `PUTS_DOWN` |
| or carry it into a store in | 1.80 s | `PUTS_AWAY` |
| Whoever has nothing to do stands about in one place for | 11.00 s | `STANDS_ABOUT` |
| Children out at once, at most | 7 | `CHILDREN` |
| At dusk come over from their houses to the fire | 5 | `COMERS` |
| They run from raiders nearer than | 7 tiles | `SCARED` |
| but leave them to soldiers who are nearer to these than | 5 tiles | `MEETS` |
| Out of one door comes somebody every | 0.55 s | `ONE_OUT` |
| and nobody waits in there longer than | 30.00 s | `LONGEST_QUEUE` |

<!-- end -->
