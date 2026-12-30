# Who decides what: the machines

Everything in a fight is a small machine of its own: it is in one state, and only something that happens to it brings it into another. **Each fighter has one**, soldier, raider and beast alike; so has each company, each wall, tower and house, and so have the doors of each gate. A company only hands out orders and places.

In the code: `show/war/mind.blood` (fighters), `show/war/duties.blood` (companies), `show/war/things.blood` (what is built), `show/war/gates.blood` (doors), `show/war/siege.blood` (ladders and towers), `show/land/roaming.blood` (beasts), `rules/wilds/moods.blood` (hordes), `show/people/day.blood` (townsfolk). A machine is a table of three columns, `life.Shift`, and runs as a `life.Now`; to change what somebody does, change a line of it. The pictures here are drawn from the same tables.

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
    s2 --> s0: A moment has gone by; He is down, climbs, or runs with his company
    s1 --> s0: He is down, climbs, or runs with his company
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
| Fights | He is down, climbs, or runs with his company | Does what he was sent for |
| On his guard | He is down, climbs, or runs with his company | Does what he was sent for |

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
    s3 --> s4: It is not at its meeting place, and nobody is in reach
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
| At blows | It is not at its meeting place, and nobody is in reach | Goes in |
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

## A ladder, a siege tower

<!-- table stage-picture -->

```mermaid
stateDiagram-v2
    s0: On its way
    s1: Goes up
    s2: Stands
    s3: Goes over
    s4: Lies on the ground
    [*] --> s0
    s0 --> s1: It is at its place before the wall
    s1 --> s2: It leans on the wall, or its bridge is down
    s2 --> s3: Those on the wall have pushed it over; It is lost, or the siege is over
    s0 --> s3: It is lost, or the siege is over
    s1 --> s3: It is lost, or the siege is over
    s3 --> s4: It is on the ground
    s4 --> s1: Somebody who means to go up it takes it
```

<!-- end -->

<!-- table stage-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| On its way | It is at its place before the wall | Goes up |
| Goes up | It leans on the wall, or its bridge is down | Stands |
| Stands | Those on the wall have pushed it over | Goes over |
| On its way | It is lost, or the siege is over | Goes over |
| Goes up | It is lost, or the siege is over | Goes over |
| Stands | It is lost, or the siege is over | Goes over |
| Goes over | It is on the ground | Lies on the ground |
| Lies on the ground | Somebody who means to go up it takes it | Goes up |

<!-- end -->

A tower is never pushed over and never taken up again.

## A horde

<!-- table mood-picture -->

```mermaid
stateDiagram-v2
    s0: Comes for the town
    s1: Goes home
    s2: Is after soldiers
    [*] --> s0
    s0 --> s1: They have what they came for; Two of three are down, or it took too long; The light comes; Nobody can get at those they were after; The town is under truce
    s2 --> s1: They have what they came for; Two of three are down, or it took too long; The light comes; Nobody can get at those they were after; The town is under truce
    s2 --> s0: It is under truce, and another town is not
```

<!-- end -->

<!-- table mood-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| Comes for the town | They have what they came for | Goes home |
| Comes for the town | Two of three are down, or it took too long | Goes home |
| Comes for the town | The light comes | Goes home |
| Comes for the town | Nobody can get at those they were after | Goes home |
| Comes for the town | The town is under truce | Goes home |
| Is after soldiers | They have what they came for | Goes home |
| Is after soldiers | Two of three are down, or it took too long | Goes home |
| Is after soldiers | The light comes | Goes home |
| Is after soldiers | Nobody can get at those they were after | Goes home |
| Is after soldiers | The town is under truce | Goes home |
| Is after soldiers | It is under truce, and another town is not | Comes for the town |

<!-- end -->

What it goes for on its way is told in raiders.md. Those who go home do not turn round again, and who is met in its lair fights to the last.

## A beast of a herd

<!-- table urge-picture -->

```mermaid
stateDiagram-v2
    s0: Grazes
    s1: Looks up
    s2: Walks
    s3: Runs
    [*] --> s0
    s0 --> s1: It has grazed a while
    s1 --> s0: It has looked about
    s0 --> s2: It has strayed from the herd, or feels like it
    s1 --> s2: It has strayed from the herd, or feels like it
    s2 --> s0: It is there, or does not come on
    s3 --> s2: Nobody is near for 2.5 s
    s0 --> s3: Somebody comes too near
    s1 --> s3: Somebody comes too near
    s2 --> s3: Somebody comes too near
```

<!-- end -->

<!-- table urge-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| Grazes | It has grazed a while | Looks up |
| Looks up | It has looked about | Grazes |
| Grazes | It has strayed from the herd, or feels like it | Walks |
| Looks up | It has strayed from the herd, or feels like it | Walks |
| Walks | It is there, or does not come on | Grazes |
| Runs | Nobody is near for 2.5 s | Walks |
| Grazes | Somebody comes too near | Runs |
| Looks up | Somebody comes too near | Runs |
| Walks | Somebody comes too near | Runs |

<!-- end -->

## The people of a town

They are no machine: what they are at follows from how the world stands just now, and the first line that is so counts.

<!-- table day -->

| What is so | They |
|---|---|
| A horde is among the houses, and there is room for one more against it | Take up arms |
| Somebody who came for the town is within 7 tiles of them or their way, and no wall is between | Run into the hall or a tower, or crouch |
| They belong to a gang | Go to their work and back |
| By day, with nothing to do and no seat: every third | Go about the town |
| There is a seat for them by the fire | Sit by the fire |
| Nothing of that | Stand by the fire |

<!-- end -->

## The body of a fighter

What blows do to him, whatever he has a mind to. Nothing goes by this table: it is read off what the blows have done (`show/war/bodies.blood`), and a fighter who comes to something by no line of it is a fault that the studio shows. The dead never stand again: when somebody falls, the files of his company strike off just him (`Files.strike`).

<!-- table body-picture -->

```mermaid
stateDiagram-v2
    s0: Stands
    s1: Reels
    s2: Thrown down
    s3: Held by ice
    s4: Dies on his feet
    s5: Falls
    s6: Gets up
    s7: Lies dead
    s8: Bones
    s9: Gone
    [*] --> s0
    s0 --> s1: A blow gets through
    s0 --> s2: A blow or a burst throws him
    s0 --> s3: Ice breaks out under him
    s0 --> s4: The last blow, and he has a moment more
    s0 --> s5: The last blow
    s1 --> s2: A blow or a burst throws him
    s1 --> s3: Ice breaks out under him
    s1 --> s0: He has his feet again
    s1 --> s4: The last blow, and he has a moment more
    s1 --> s5: The last blow
    s2 --> s6: He has come to rest
    s2 --> s5: The last blow
    s6 --> s1: A blow gets through
    s6 --> s2: A blow or a burst throws him
    s6 --> s3: Ice breaks out under him
    s6 --> s0: He is up
    s6 --> s4: The last blow, and he has a moment more
    s6 --> s5: The last blow
    s3 --> s0: The ice lets go
    s3 --> s5: The last blow
    s2 --> s7: The last blow, where he lies
    s4 --> s5: Nothing holds him up
    s5 --> s7: He has come to rest
    s7 --> s8: Long after
    s8 --> s9: The wind has them
```

<!-- end -->

<!-- table body-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| Stands | A blow gets through | Reels |
| Stands | A blow or a burst throws him | Thrown down |
| Stands | Ice breaks out under him | Held by ice |
| Stands | The last blow, and he has a moment more | Dies on his feet |
| Stands | The last blow | Falls |
| Reels | A blow or a burst throws him | Thrown down |
| Reels | Ice breaks out under him | Held by ice |
| Reels | He has his feet again | Stands |
| Reels | The last blow, and he has a moment more | Dies on his feet |
| Reels | The last blow | Falls |
| Thrown down | He has come to rest | Gets up |
| Thrown down | The last blow | Falls |
| Gets up | A blow gets through | Reels |
| Gets up | A blow or a burst throws him | Thrown down |
| Gets up | Ice breaks out under him | Held by ice |
| Gets up | He is up | Stands |
| Gets up | The last blow, and he has a moment more | Dies on his feet |
| Gets up | The last blow | Falls |
| Held by ice | The ice lets go | Stands |
| Held by ice | The last blow | Falls |
| Thrown down | The last blow, where he lies | Lies dead |
| Dies on his feet | Nothing holds him up | Falls |
| Falls | He has come to rest | Lies dead |
| Lies dead | Long after | Bones |
| Bones | The wind has them | Gone |

<!-- end -->
