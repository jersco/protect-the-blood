# Who decides what: the machines

Everything in a fight is a small machine of its own: it is in one state, and only something that happens to it brings it into another. **Each fighter has one**, soldier, raider and beast alike; so has each company, each wall, tower and house, and so have the doors of each gate. A company only hands out orders and places.

In the code: `show/war/mind.blood` (fighters), `show/war/duties.blood` (companies), `show/war/things.blood` (what is built), `show/war/gates.blood` (doors). A machine is a table of three columns, `life.Shift`, and runs as a `life.Now`; to change what somebody does, change a line of it. The pictures here are drawn from the same tables.

## A fighter

<!-- table mind-picture -->

```mermaid
stateDiagram-v2
    s0: Does what he was sent for
    s1: Fights
    s2: On his guard
    [*] --> s0
    s0 --> s1: He is struck; A foe is near and has not enough men at him
    s1 --> s2: Nobody is at him any more
    s2 --> s1: He is struck; A foe is near and has not enough men at him
    s2 --> s0: A moment has gone by
```

<!-- end -->

<!-- table mind-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| Does what he was sent for | He is struck | Fights |
| Does what he was sent for | A foe is near and has not enough men at him | Fights |
| Fights | Nobody is at him any more | On his guard |
| On his guard | He is struck | Fights |
| On his guard | A foe is near and has not enough men at him | Fights |
| On his guard | A moment has gone by | Does what he was sent for |

<!-- end -->

He is not asked while he is on a ladder or a stair, thrown to the ground, frozen, led by your own hand, or running away with his company. The people of the town have their own way: they run, or take up what lies at hand ([raiders.md](raiders.md)).

<!-- table minds -->

| Rule | Number | In the code |
|---|---|---|
| Whoever comes nearer than this is met, whatever the order was | 1.5 tiles | `COMES_UP` |
| Who struck him he turns on from | 3.5 tiles | `STRUCK_FROM` |
| He looks about for a foe: sent against a company | 5.0 tiles | `EYES_FIGHT` |
| at work on a building | 3.5 tiles | `EYES_WORK` |
| on guard | 4.0 tiles | `EYES_GUARD` |
| told to hunt, and wild beasts | 8.0 tiles | `EYES_HUNT` |
| up on a wall | 7.0 tiles | `EYES_WALL` |
| So many go at one foe before the next man leaves his work for him | 2 | `ENOUGH` |
| He lets a foe go who is farther than | 3.2 tiles | `LOSES_HIM` |
| He knows who struck him for | 3.0 s | `REMEMBERS` |
| He stays on his guard when nobody is left for | 0.8 s | `ON_GUARD` |

<!-- end -->

## A company

It is at one of eight things. Of all that befalls it at once, what stands first in `Befell` counts.

<!-- table duty-picture -->

```mermaid
stateDiagram-v2
    s0: On the march
    s1: Ready
    s2: At ease
    s3: At blows
    s4: Goes in
    s5: Falls back
    s6: Dresses its ranks
    s7: Runs
    [*] --> s0
    s0 --> s1: A foe is near
    s0 --> s2: Everybody is in his place
    s2 --> s1: A foe is near
    s2 --> s0: Its place is elsewhere
    s1 --> s3: The first ranks meet
    s1 --> s4: It is to go in, and has stood 0.9 s
    s4 --> s5: Called away
    s4 --> s3: The first ranks meet
    s3 --> s5: Called away
    s3 --> s4: Nobody is in reach any more
    s5 --> s6: Clear of the foe; No foe is near
    s6 --> s1: A foe is near
    s6 --> s0: Its place is elsewhere
    s6 --> s2: Everybody is in his place
    s7 --> s6: Nobody is after them any more
    s1 --> s7: Two thirds are down and it is no fair fight
    s1 --> s6: The foe runs; No foe is near
    s4 --> s7: Two thirds are down and it is no fair fight
    s4 --> s6: The foe runs; No foe is near
    s3 --> s7: Two thirds are down and it is no fair fight
    s3 --> s6: The foe runs; No foe is near
```

<!-- end -->

<!-- table duty-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| On the march | A foe is near | Ready |
| On the march | Everybody is in his place | At ease |
| At ease | A foe is near | Ready |
| At ease | Its place is elsewhere | On the march |
| Ready | The first ranks meet | At blows |
| Ready | It is to go in, and has stood 0.9 s | Goes in |
| Goes in | Called away | Falls back |
| Goes in | The first ranks meet | At blows |
| At blows | Called away | Falls back |
| At blows | Nobody is in reach any more | Goes in |
| Falls back | Clear of the foe | Dresses its ranks |
| Falls back | No foe is near | Dresses its ranks |
| Dresses its ranks | A foe is near | Ready |
| Dresses its ranks | Its place is elsewhere | On the march |
| Dresses its ranks | Everybody is in his place | At ease |
| Runs | Nobody is after them any more | Dresses its ranks |
| Ready | Two thirds are down and it is no fair fight | Runs |
| Ready | The foe runs | Dresses its ranks |
| Ready | No foe is near | Dresses its ranks |
| Goes in | Two thirds are down and it is no fair fight | Runs |
| Goes in | The foe runs | Dresses its ranks |
| Goes in | No foe is near | Dresses its ranks |
| At blows | Two thirds are down and it is no fair fight | Runs |
| At blows | The foe runs | Dresses its ranks |
| At blows | No foe is near | Dresses its ranks |

<!-- end -->

At ease the men let their weapons sink and stand as they do in the town. A foe who comes near has them up again in a quarter of a second.

## What is built

A house and a wall come apart in the same steps. Each has a look of its own, and goes over to the next before your eyes. The practice ground shows them side by side under **States**; Strike takes each to the next.

<!-- table looks -->

| State | What is left | What one sees | Drawn as gone |
|---|---|---|---|
| Whole | 100 to 76 % | Nothing | 0 %, in 0.0 s |
| Scarred | 75 to 51 % | Blocks out of its face | 15 %, in 0.35 s |
| Holed | 50 to 26 % | Holes in it, its edges bitten | 34 %, in 0.45 s |
| Ruined | 25 to 1 % | Its top is off | 60 %, in 0.6 s |
| Falls | 0 % | Comes down, course by course, in its own dust | all |
| Rubble | 0 % | Lies there; whoever wants to walks over it | all |
| Gone | 0 % | The ground has closed over it | all |

<!-- end -->

<!-- table stands-picture -->

```mermaid
stateDiagram-v2
    s0: Whole
    s1: Scarred
    s2: Holed
    s3: Ruined
    s4: Falls
    s5: Rubble
    s6: Gone
    [*] --> s0
    s0 --> s1: A quarter is gone
    s0 --> s2: Half is gone
    s0 --> s3: Three quarters are gone
    s0 --> s4: Nothing is left
    s1 --> s0: Mended
    s1 --> s2: Half is gone
    s1 --> s3: Three quarters are gone
    s1 --> s4: Nothing is left
    s2 --> s0: Mended
    s2 --> s1: A quarter is gone
    s2 --> s3: Three quarters are gone
    s2 --> s4: Nothing is left
    s3 --> s0: Mended
    s3 --> s1: A quarter is gone
    s3 --> s2: Half is gone
    s3 --> s4: Nothing is left
    s4 --> s5: All of it is down
    s5 --> s6: 6 s later
    s4 --> s0: Mended
    s5 --> s0: Mended
    s6 --> s0: Mended
```

<!-- end -->

<!-- table stands-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| Whole | A quarter is gone | Scarred |
| Whole | Half is gone | Holed |
| Whole | Three quarters are gone | Ruined |
| Whole | Nothing is left | Falls |
| Scarred | Mended | Whole |
| Scarred | Half is gone | Holed |
| Scarred | Three quarters are gone | Ruined |
| Scarred | Nothing is left | Falls |
| Holed | Mended | Whole |
| Holed | A quarter is gone | Scarred |
| Holed | Three quarters are gone | Ruined |
| Holed | Nothing is left | Falls |
| Ruined | Mended | Whole |
| Ruined | A quarter is gone | Scarred |
| Ruined | Half is gone | Holed |
| Ruined | Nothing is left | Falls |
| Falls | All of it is down | Rubble |
| Rubble | 6 s later | Gone |
| Falls | Mended | Whole |
| Rubble | Mended | Whole |
| Gone | Mended | Whole |

<!-- end -->

What a weapon does to wood and to stone is on [walls.md](walls.md#what-a-blow-does-to-it).

## The doors of a gate

<!-- table door-picture -->

```mermaid
stateDiagram-v2
    s0: Shut
    s1: Opens
    s2: Open
    s3: Shuts
    [*] --> s0
    s0 --> s1: A company of its own comes to go through
    s1 --> s2: The leaves have swung
    s2 --> s3: Nobody of its own is near, or a foe is
    s3 --> s0: The leaves have swung
```

<!-- end -->

<!-- table door-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| Shut | A company of its own comes to go through | Opens |
| Opens | The leaves have swung | Open |
| Open | Nobody of its own is near, or a foe is | Shuts |
| Shuts | The leaves have swung | Shut |

<!-- end -->

From one swing to the next at least five seconds go by, so that no gate swings to and fro. With a foe near they open only for whoever of their own stands right before them. When the gate falls they fall with it.
