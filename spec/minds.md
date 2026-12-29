# Who decides what: the machines

Everything in a fight is a small machine of its own: it is in one state, and only something that happens to it brings it into another. **Each fighter has one**, soldier, raider and beast alike; so has each wall, tower and house, and so have the doors of each gate. A company only hands out orders and places.

In the code: `show/war/mind.blood` (fighters), `show/war/things.blood` (what is built), `show/war/gates.blood` (doors). A machine is a table of three columns, `life.Shift`; to change what somebody does, change a line of it.

## A fighter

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

## What is built

<!-- table stands-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| Whole | 34 % of it gone | Scarred: blocks out of its face |
| Whole | 67 % of it gone | Cracked: its top bitten off |
| Scarred: blocks out of its face | 67 % of it gone | Cracked: its top bitten off |
| Cracked: its top bitten off | 34 % of it gone | Scarred: blocks out of its face |
| Whole | Nothing left | Falls |
| Scarred: blocks out of its face | Nothing left | Falls |
| Cracked: its top bitten off | Nothing left | Falls |
| Falls | All of it is down | Rubble |
| Rubble | 6 s later | Gone |
| Scarred: blocks out of its face | Mended | Whole |
| Cracked: its top bitten off | Mended | Whole |
| Falls | Mended | Whole |
| Rubble | Mended | Whole |
| Gone | Mended | Whole |

<!-- end -->

What a weapon does to wood and to stone is on [walls.md](walls.md#what-a-blow-does-to-it).

## The doors of a gate

<!-- table door-shifts -->

| It is | What happens | Then it is |
|---|---|---|
| Shut | A company of its own comes to go through | Opens |
| Opens | The leaves have swung | Open |
| Open | Nobody of its own is near, or a foe is | Shuts |
| Shuts | The leaves have swung | Shut |

<!-- end -->

From one swing to the next at least five seconds go by, so that no gate swings to and fro. With a foe near they open only for whoever of their own stands right before them. When the gate falls they fall with it.
