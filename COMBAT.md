# How fighting works, and how it should

Stronghold is the measure: companies you can read at a glance, walls that matter, raiders who come with a plan, a town that
reacts. This file says what is so now, what it should be, what is to be done (numbered, each with a trial that proves it),
and how the trials are run. **The rules as they are, with every number, stand in [spec/](spec/README.md)**; what is done here
moves there. Words are those of [GLOSSARY.md](GLOSSARY.md).

## 1. What stays fixed

1. **Nothing is rolled.** The same act does the same harm. A stronger blow (a feat) is earned by what was done.
2. **Nobody is told how a fight will go.** No odds, no forecast, anywhere a player can see.
3. **No seam.** Nobody jumps, waits or changes shape because a fight begins or ends.
4. **An order beats everything a soldier would do by himself**, and is obeyed within a tenth of a second.
5. **Never idle without a reason that can be seen**: a file waiting its turn, a post held, a bow being drawn.
6. **Cause before effect.** The arrow lands, then the man falls; the wall cracks, then it comes down.
7. **It runs at 60 pictures a second** with 300 in the fight.

## 2. How it is built

| | Now | Should be |
|---|---|---|
| Who decides | In sight: the field, man by man. Out of sight: rounds of 60 world seconds with the same blow numbers | the same |
| Step of the field | follows the picture, never longer than 34 ms, so a slow phone plays a slightly different fight | **fixed 30 steps a second**; pictures in between are blended |
| Kept | one saved world; every order and the field's news (4 a second) are orders, so a realm can be told again | the same |
| Drawing | reads the field, decides nothing | the same |

No database. The world has to live in a browser and on a phone, and a fight lives in memory anyway. What a database would
give (saves between, telling a fight again from its orders) the saved world and its orders already do.

## 3. Blows and arrows

**Harm** = blow of the kind (already by what the other wears) × feat (the largest one counts) × height for shots, in whole numbers.

| Shot at | Cloth | Leather | Metal | Engine |
|---|---|---|---|---|
| arrow | 75 | 60 | 40 | 6 |
| bolt | 300 | 240 | 160 | 24 |

- From below, 2.5 m or more, a shot does 30 of 100. From above it reaches a third farther, and a head shot counts double.
- Feats: behind ×2, charge ×2.5, a set point against a horse ×2, out of hiding ×2, head ×2, every fifth blow in a row ×2.
- Life in tenths: archer 300, spearman 400, rider 660, pikeman 620, swordsman 940, knight 1600, ram 4200.
- Swords and spears do little to stone; rams do thirty times a spearman's work.

**An arrow is a thing that flies.** It is aimed where its man will be if he goes on as he goes. It misses because he turned,
because a merlon or a shield was there, or because somebody else was. So no random scatter: a miss can be seen and learnt from.
A bow waits while a friend stands in its line. Volleys ripple down the file by each man's own fixed delay, never all at once.

## 4. A blow, step by step

1. **Comes up** to weapon's reach along his own file, turning as he goes.
2. **Squares up**: stops, faces his man. Nobody shoves him off his spot.
3. **Swings**: raises, strikes, recovers. The harm falls in the moment the weapon arrives, with sound, blood or sparks, a
   short hold, and the one struck gives a step. Nobody is tinted white.
4. **Next**: his man falls, he steps into the gap or takes the nearest within a step and a half.

One man has one man; a second joins where nobody else is free; at most three at one on foot, eight at a troll. The rest of the file
stands ready behind and steps up when the man before him falls. In a gap one tile wide two fight and the others wait in file.

## 5. Going

- **Whoever is told a place** goes by the easiest way (tiles, 8 directions), corners rounded, in ranks: points in front, swords,
  bows, riders at the ends, engines last. The company keeps to its slowest.
- **Raiders and those who flee** should share one map of ways for each town, worked out once and again only when a wall, a gate or
  a house changes. Whoever stands anywhere reads the next step off it. A new breach then turns everybody at once.

| Ground | Pace |
|---|---|
| level, street | 100 |
| through woods | on foot 75, riders 50 |
| fresh rubble of a wall | **65** (now 100) |
| steps of a wall | 50 |
| fleeing | 125, townsfolk run |
| pressed in a gap | what the file before allows, no shoving |

- **Stuck** (wants to go on, does not for 1 s): takes the next file over. For 3 s: looks for a new way, or a raider for a new target.
- Straying from a place in the ranks is allowed only for one's own foe: 1.5 tiles.

## 6. Stances

| | Drawn from | Goes at most | For |
|---|---|---|---|
| **Stand** | nothing, shoots what comes in reach | 0 | walls, posts, gates |
| **Guard** (as given) | a foe within 7 tiles, **or whoever shoots at them** | 11, then back | everybody else |
| **Chase** | any foe seen | until it is over | the player's choice |

The player should be able to choose; today the game chooses, and nobody ever chases.

## 7. On the wall

- Each has his own place behind a merlon: steps out to shoot, back to draw. Those with bows spread over the pieces from which they
  reach the foe and **keep that place** until the foe is out of reach.
- Up only by steps, a gate or a tower; one after another. Engines never.
- A piece that falls takes whoever is on it down with it.
- Attackers under a wall: ladders in as many places as there are ladders, half a dozen men behind each, not all at the gate;
  bows in one line at their own reach, shooting at whoever is on the piece being climbed.

## 8. A town that reacts

How near a raider is, in tiles by the way he would have to go, says what townsfolk do. It is looked at twice a second.

| Nearest raider | Outside the wall | Inside a closed wall |
|---|---|---|
| over 14 | work | work |
| 14 to 8 | finish the load if it is on the way home; else go home | work |
| under 8 | drop it, run home by the safest way; what was dropped lies there to be fetched | work |
| no way home | to the nearest tower or the wall's foot, and crouch | |
| inside with them | | to the nearest door; near the fire they may stand together with axes |

- **Gates** shut when a raider is within 10 tiles and nobody of ours is in the gateway, open 5 s after none is within 15.
  They wait up to 4 s for townsfolk who are nearly there. The player can hold a gate open or shut.
- **A work place** with a raider within 6 tiles gets nobody sent to it until he is gone.
- **Whoever dies** costs the town mood (2 each, as now). Mood changes when a company breaks, never how hard it strikes.
- **The guard**: bows up where they reach, foot behind the struck place, sallies only against engines, burners and few. As now.

## 9. Raiders

**A raid in five parts**

1. **Foretold** in the afternoon: who, how many, from where. A mark on the map's edge and a horn at dusk.
2. **Comes** by the way it likes: who knows fear keeps off towers.
3. **Gathers** out of reach of the towers (their reach + 3 tiles) until nine of ten are there, at most 20 s. Drums. This is
   when a player sees what is coming.
4. **Falls to**: each part to its own task, below.
5. **Breaks or is done**: what flees runs home by the way it came, with what it carries.

| Part | Who | Goes for | How |
|---|---|---|---|
| Van | outlaws with axes, the dead | the weakest piece on the easiest way | three to six at a piece; turns to a breach at once |
| Bows | a third of the outlaws | whoever is up on the wall, then those in the open | one line at their reach; back when somebody comes |
| Breakers | trolls; outlaws with a ram from the 6th night | gate, tower | the van keeps close behind |
| Burners | two to four outlaws | farms, camps, stores outside | torches; off as soon as it burns |
| Wolves | wolves | whoever is alone | round the flank, spring and back; never at a line's points |
| Knife | one, from the 8th night | the king | waits until the wall is open |

**They break**: wolves and outlaws at a third left, the dead and trolls never. Those who run are not cut down
unless the player says so. Neighbours' armies follow the same five parts and break by company at a third. The player's own
soldiers fall back, form up and go in again; only the player calls them home.

## 10. What is seen and heard

Kept: real bodies thrown by physics, blood that stays, arrows that stick for 45 s, walls that lose blocks and fall course by course,
gauges only for the hurt and chosen, dark ground with strong fire. Left out of the draft on purpose: white flashes, ribbons
behind arrows, a shaking screen at every blow (only the fall of a wall or a troll's great blow shakes it).

- **Sides**: ours in the town's colour, raiders in rust, soot and leather with torches. Readable at 20 points tall, by night too.
- **Harm to walls**: whole, chipped, broken open, down. Stones and dust at every hit.
- **Bows**: draw takes two thirds of the time between shots, then loose. Crossbows kneel to crank.
- **Loud first**: horn, gate, falling wall, fire; then ram, volley; then blades, only near the view.

## 11. What is to be done

Order is by how much it hurts to look at. **T** names the trial. Targets are for the trial's own scene.

| # | What is wrong | Should be | T | Now | Target |
|---|---|---|---|---|---|
| **C1** | Attackers' bows run circles before the wall | stand in one line in reach and shoot | storm | walk 80 % of the time | under 15 % |
| **C2** | A storm gets nowhere: nobody on the wall falls | two or three ladders at work, decided in 1 to 3 min | storm | 0 fell in 60 s | 3 or more |
| **C3** | Foot clump at the gate | a file at each ladder | storm | too near 23 % | under 8 % |
| **C4** | Defenders gather at one spot of the wall | keep their merlons | storm | | under 0.6 tiles off |
| **C5** | Guards let themselves be shot by bows 5 tiles off | go for them, or shields up and back | raid | 25 s | under 6 s |
| **C6** | Somebody is suddenly elsewhere (ladders) | no jump | storm | 6.0× pace | 1.6× |
| **C7** | Riders and swords press into backs | go round or wait | charge | 11.6 % | 4 % |
| **C8** | Second ranks and bows idle in big fights | wrap round the ends, shift, ready | big | 50 % | 35 % |
| **C9** | 300 men cost 2.2 ms a step | cheaper neighbours | big | 2.2 ms | 1 ms |
| **C10** | The fight depends on how fast the device draws | fixed step, blended | same | differs | same dead |
| **R1** | Raiders arrive as a string | gather, then all at once | night | none | 9 of 10 there |
| **R2** | Raiders are all alike | the parts of section 9 | night | 1 task | 3 or more |
| **R3** | A breach is found late | everybody turns at once | breach | | under 1 s |
| **R4** | Nobody burns outlying farms | burners with torches | night | | seen |
| **R5** | Those who flee vanish | run home, can be chased | rout | | seen |
| **T1** | Townsfolk run only within 7 tiles, and through walls' logic | the table in section 8 | flight | | none caught who had time |
| **T2** | Gates never shut for danger | shut, wait 4 s, open again | flight | | as section 8 |
| **T3** | People are sent out to work into a raid | work places closed | flight | | 0 sent |
| **T4** | Loads vanish when somebody flees | lie there, are fetched | flight | | nothing lost |
| **W1** | Rubble is as quick as a street | 65 | breach | 100 | 65 |
| **W2** | Two in one gap block each other | one file each way | gap | | none stuck over 3 s |
| **S1** | The player cannot choose a stance | three keys on the soldiers' card | | | there |
| **S2** | Nobody ever chases | Chase | rout | | there |
| **V1** | Raiders look like soldiers from afar | rust, soot, torches | look | | told apart at 20 points |
| **V2** | All bows of a company loose in one moment | ripple of 0 to 0.25 s | line | | seen |
| **V3** | Archers on a wall stand in the open while drawing | step back behind the merlon | storm | | seen |

## 12. Trials

The studio's desk plays a fight in the whole game without a screen, forty seconds in about two, and names what moved wrongly, who and when:

    blood run --release realm.studio.desk.main -- judge field ram

The trials stand in `app/bench/trials.blood`, what counts as wrong in `life.watch`. A change to how anybody fights is done when no trial is worse
and the one it was for is better. In the studio's window ([notes/studio.md](notes/studio.md)) the same is seen: a tap on a fault shows where that one went.

The practice ground of `arena/` runs the field alone, for what it costs:

| Scene | What it is |
|---|---|
| line, big | twenty and a hundred and fifty a side in the open |
| flank, charge, riders, set | two on one; horse at points, at backs, at a flank |
| storm | thirty with ladders at a stone wall held by fourteen |
| high, volley | bows up and down, at those who stand, walk and run |
| raid | outlaws and wolves in a street against a company |
| duel | one against one, ten times the same |

To come with the work they are for: `night` (a whole raid from its gathering), `breach`, `gap`, `flight` (townsfolk), `rout`, `same` (30, 60 and 120
pictures a second). `trials/` and `raiding/` play whole worlds, for the numbers of section 9.
