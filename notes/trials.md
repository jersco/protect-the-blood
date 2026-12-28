# Whole worlds played by themselves, and what they taught

`trials/` plays the game's one map from the first morning on, with a computer in every town and somebody in the player's
town who looks at it every so many minutes. It prints a table with a column for each day.

    blood run --release trials -- 8 14 20      # worlds, days, minutes between two looks of the player
    blood run --release trials -- 8 14 300     # a player who looks in every five hours
    blood run --release trials -- steps 14     # what one second of the game costs the machine

Eight worlds of fourteen days take three seconds. Change a rule, play, compare: one run says little about kings (few fall),
so use 24 worlds for them. `raiding/` tells one town's nights in words.

## What is kept an eye on
| | at first | now |
| --- | --- | --- |
| buildings of a neighbour, day 14 | 30, and none after day 3 | 50 |
| his gold, day 14 | up to 24,000, with no use for it | about 8,000 |
| battles between towns a day, from day 4 | none before day 7 | 8 to 16 |
| beasts that come in a night, day 8 | nothing that hurt | about 30 |
| the king of a player who looks in every 20 minutes, alive on day 14 | | in all worlds |
| the king of one who looks in every 5 hours, alive on day 14 | | in 6 of 10 |
| longest time without news | about a day | under 12 hours of the world, 12 minutes of play |

## How the neighbours think
- **Growing** (`rules/minds/bots.blood`): so many buildings of each kind for a town of that size (`quota`), and a store for the next one.
- **War** (`rules/minds/warlords.blood`): every town in reach is a prize with a worth (what is in it, how strong its lord is, whether
  the king is wounded) and a price (who would fall). `rules/minds/foresight.blood` plays the battle out before anybody sets out. The
  bold do not count who may come to help, the careful count a king in his rage. Nobody sends more than it takes. From
  the fifth day on up to three march together against whoever is strongest; weak players are robbed, and then left alone for a while.
- **Nights** (`rules/wilds/omens.blood`): in the afternoon it shows who comes at dusk, and from which den. Clear the den and nobody
  comes. The wilds grow bolder when a night cost a town nothing, and shyer when it bled.
- **Kings** (`rules/court/king.blood`): victors search the hall, then the houses a guard gives away, then the nearest, one for every
  two soldiers who are left. No dice. A king found for the first time is wounded and gets away, if he has another house;
  caught again before it heals, he dies.

## What came of it for the player
- **Visitors** (`rules/wilds/callers.blood`; `app/wilds/gate.blood`, `show/people/visitors.blood`): traders, swords for hire, people looking for a home, a
  hunter, a monk, a feast, and heralds who ask for tribute before their lord comes. They walk up to the gate and wait.
- **Dens** (`app/wilds/dens.blood`): each lair looks like who lives there, and a red ring is round those that come tonight.
- **Pay** (`rules/town/pay.blood`): the first twelve soldiers serve for nothing, four others cost two gold an hour, a swordsman
  counts twice and a knight three times. Without gold one of them goes home at every meal, and one more for each forty.
