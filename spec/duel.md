# The fight by hand

King and assassin, played by hand in a house or on the open land. In the code: `rules/duel/fighters.blood` (`prowess`), `rules/duel/heavy.blood` (heavy blows), `rules/duel/skills.blood` and `rules/duel/spirit.blood` (skills and what they cost). A second has twenty beats. Nothing is rolled, and the player is never told how a fight will go.

## Who fights

Outlaws, werewolves, the dead and trolls are only met on the open land, by a hero who is played. There a fight lasts: a king who only stands and strikes falls to three outlaws after 18 to 28 seconds, and one who leaps out of their heavy blows beats them in 20 to 32 (`rules/duel/heavy_tests.blood`).

<!-- table duel-fighters -->

| Who | Life | One blow | It lands after, s | From one to the next, s | Reach in a house, m | on the land, m | Pace in a house, m a second | on the land |
|---|---|---|---|---|---|---|---|---|
| King | 180 | 26 | 0.35 | 0.90 | 0.81 | 1.14 | 1.84 | 2.58 |
| Assassin | 100 | 20 | 0.20 | 0.55 | 0.70 | 0.99 | 2.38 | 3.34 |
| The king's double | 60 | 10 | 0.40 | 1.10 | 0.81 | 1.14 | 1.84 | 2.58 |
| Guard, a spearman or pikeman | 80 | 17 | 0.45 | 1.25 | 1.03 | 1.44 | 1.73 | 2.43 |
| Guard, a swordsman | 130 | 21 | 0.40 | 1.10 | 0.81 | 1.14 | 1.62 | 2.28 |
| Guard, a knight | 160 | 25 | 0.45 | 1.20 | 0.86 | 1.22 | 1.62 | 2.28 |
| Guard, a rider | 100 | 19 | 0.40 | 1.10 | 0.76 | 1.06 | 1.94 | 2.74 |
| Guard, an archer | 50 | 13 | 0.70 | 2.00 | 4.86 | 6.84 | 1.73 | 2.43 |
| Guard, a crossbowman | 56 | 21 | 0.90 | 2.90 | 4.86 | 6.84 | 1.62 | 2.28 |
| Outlaw | 230 | 12 | 0.45 | 2.40 | - | 1.14 | - | 2.43 |
| Werewolf | 160 | 8 | 0.40 | 1.70 | - | 1.06 | - | 3.04 |
| The dead | 280 | 12 | 0.55 | 2.80 | - | 1.22 | - | 1.52 |
| Troll | 900 | 14 | 0.75 | 2.40 | - | 1.82 | - | 1.82 |

<!-- end -->

- On the land everybody reaches 23 centimetres farther than told here.
- The third blow of a chain of three, for those who are played, takes half as much again and throws back whoever it hits.
- On the land a king's sword also hits the others before him, half as hard as the one it was meant for.

## Heavy blows

Every so often whoever fights hand to hand winds up a heavy blow, only against a hero who is played, and only one of them at a time. A ring on the ground fills until it comes down. It comes down where the hero stood when it began.

<!-- table duel-heavy -->

| Who | Every so many blows | Wound up for, s | Takes | Against a plain blow | Felt so far round in a house, m | on the land, m |
|---|---|---|---|---|---|---|
| Guard, a spearman or pikeman | 3 | 1.20 | 34 | x2 | 1.03 | 1.44 |
| Guard, a swordsman | 3 | 1.20 | 42 | x2 | 0.81 | 1.14 |
| Guard, a knight | 3 | 1.20 | 50 | x2 | 0.86 | 1.22 |
| Guard, a rider | 3 | 1.20 | 38 | x2 | 0.76 | 1.06 |
| Outlaw | 3 | 1.20 | 60 | x5 | - | 1.14 |
| Werewolf | 3 | 0.80 | 40 | x5 | - | 1.06 |
| The dead | 2 | 1.60 | 48 | x4 | - | 1.29 |
| Troll | 3 | 1.30 | 56 | x4 | - | 1.98 |

<!-- end -->

What one does about it:

| Answer | What comes of it |
|---|---|
| Walk out of the ring | It hits nothing |
| Leap, once it is being wound up | It does not hit, and the next blow within 1.6 s finds an opening: twice as hard |
| Hold the shield towards them | It is stopped, and they are off their feet for 0.8 s, a troll too |
| Break it: a great blow, the third of a chain, a thrown knife, or the king's cry on the land | It never comes down, its ring goes, and a king gets wrath for it. Only the cry throws a troll out of his |
| A plain blow | It hurts them, and they go on winding up |

## Skills

<!-- table duel-skills -->

| Skill | Rests, s | Costs the king, wrath | Costs the assassin, focus |
|---|---|---|---|
| Heavy blow | 5.00 | 30 | 40 |
| Shield | 8.00 | free | - |
| Call; on the land the cry | 40.00 | 20 | - |
| Knife | 4.00 | - | 25 |
| Vanish | 25.00 | - | 35 |
| Stone | 9.00 | - | 15 |
| Bar the door | 16.00 | free | free |
| Draught | 5.00 | free | free |

<!-- end -->

## Wrath and focus

A king begins with no wrath, an assassin with full focus.

<!-- table duel-spirit -->

| What | Number | In the code |
|---|---|---|
| The most anybody has | 100 | `SPIRIT` |
| Wrath for a blow of the king's that takes life | +6 | `DEALT` |
| Wrath for a blow that takes life from him | +4 | `TAKEN` |
| Wrath for throwing somebody out of a heavy blow, besides | +10 | `BROKEN_INTO` |
| Wrath that fades on the land where nothing threatens | one every 0.20 s | `FADE_BEATS` |
| Focus that comes back by itself | one every 0.10 s | `FOCUS_BEATS` |
| Between the beginnings of two heavy blows against one hero | at least 3.00 s | `HEAVY_GAP` |

<!-- end -->
