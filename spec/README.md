# The rules and their numbers

Every number the game is played by, on eleven pages. The words are written by hand; **the tables are written by the game's own code**, so they cannot say something else than what happens.

| Page | What is on it |
|---|---|
| [soldiers.md](soldiers.md) | Every soldier: price, life, armour, weapon, reach, speed; which weapon bites which armour; how many blows fell whom; the forge |
| [minds.md](minds.md) | The machines: what each fighter, each wall, each gate does when something happens to it |
| [fighting.md](fighting.md) | How a fight goes: when companies go in, break, stand and go on; arrows and shields; the distances |
| [targets.md](targets.md) | Who goes for whom by themselves: attacked at a building, through a breach, in the open; whom a man picks |
| [flags.md](flags.md) | Flags to rally at, to patrol between and to go to one after another; the three stances; what a company is at |
| [raiders.md](raiders.md) | Who comes at night, how many, what they go for, when they give up |
| [walls.md](walls.md) | Walls, gates and towers: what they withstand, who fits on them, how far one shoots; how a storm goes |
| [town.md](town.md) | Buildings, the hall's levels, gathering, arms, food and people |
| [economy.md](economy.md) | What a town lives on: what work, food, gold and soldiers are worth, what grows back, how the computer keeps house |
| [people.md](people.md) | How those who are no soldiers go about, and what they do when raiders come |
| [duel.md](duel.md) | The fight by hand of king and assassin: each fighter, the heavy blows and their answers, skills, wrath and focus |

[COMBAT.md](../COMBAT.md) says what is still to be made better in the fighting.

## A new kind of fighter, or another temper

Nobody's behaviour is written out for him alone. It is put together from the same parts, and each part is a table:

| What | The table | The generic part under it |
|---|---|---|
| What he is at, and what makes him change it | `minds_table` in `show/war/mind.blood` | `life.Shift` |
| Whom he goes for | `taste_of` in `show/war/choosing.blood` | `life.Taste` |
| How a wall, a gate or a house answers a weapon | `answers_table` and `stands_table` in `show/war/things.blood` | `life.Shift` |
| How he gets there | nothing: everybody goes the same way about it | `life.Ways`, `life.arrives`, `life.goes_past` |

What could be of use to another game goes into Life or Osmosis; what is ours, names and numbers, stays here.

## Changing a number

1. Change it in the code. The page says in which file.
2. `blood run --release realm.spec.main` writes the tables anew.
3. Commit both. `blood run --release realm.spec.main -- --check` fails when a table is out of date; it runs before every push.

Times are as they are played at the usual speed: a minute is an hour in the realm. Life and blows are in the same points.
