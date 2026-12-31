# How a fight goes

Kept simple on purpose. Every soldier follows the same few rules, and nothing is rolled.

## What a company does

| When | It does |
|---|---|
| It is told to attack | It goes there, forms its line on the way and goes in |
| It is told to stand somewhere | It stands there and goes for a foe only when he comes near |
| It wins and another foe is near whom it can beat | It goes on to him |
| It wins and nobody is near | It stands still |
| Two thirds of it are down and the fight is no longer fair | It falls back a few steps and forms up |
| The fight is fair again, because help came | It goes in again |
| It is not fair and the foe comes after it | It fights where it stands |
| You call it home | It goes home, at once |

**Your soldiers never walk home by themselves.** A computer king calls his beaten men home.

*Fair* means: the life left on its side is more than 70 % of the foe's, counting those near by.

## Man against man

1. A man goes to a foe before him, two ranks deep, three from seventeen men on.
2. Both stop at the reach of their weapon and strike in their own time: see *between blows* in [soldiers.md](soldiers.md#on-the-field).
3. A blow does what weapon and armour say. The wound is seen where it struck.
4. A heavy blow can throw a man; he gets up again.
5. Behind the line men wait for a place, or go round the end of the foe's line.

## Bows

- Bow companies stand off and shoot; they do not walk in.
- An arrow is a real thing that flies. It hits whoever is in its way, or the ground.
- A shield catches an arrow and is open for a moment after it. Bolts go through shields.
- An archer who is caught hand to hand has a knife, and gives ground.

## Riders

They gather speed, strike as they arrive and ride on through those who only shoot, then wheel and come again. A set spear or pike stops them.

## The distances

`show/war/drill.blood`, `show/war/missiles.blood`, `show/war/blows.blood`, `rules/army/onward.blood`, `rules/army/harm.blood`.

<!-- table field -->

| Rule | Number | In the code |
|---|---|---|
| A company takes notice of a foe | 12.0 tiles | `FOE_NEAR` |
| A company on guard goes to meet a foe, from its post | 6.0 tiles | `GUARDS` |
| First ranks stand this far apart when they meet | 0.78 tiles | `CONTACT` |
| Nobody draws a bow nearer than | 0.9 tiles | `POINT_BLANK` |
| Those who ran have got away at | 5.5 tiles | `AWAY` |
| A shield that caught an arrow is open for | 1.6 s | `CAUGHT` |
| Blows on the field against what the rules reckon | x2.0 | `HARDER` |
| Soldiers whose fight is over look for the next foe | 12 tiles | `ONWARD` |
| Soldiers who stand about go for a foe by themselves | 7 tiles | `WATCHFUL` |
| and follow it from their post for | 12 tiles | `FOLLOWS` |

<!-- end -->

## Ground, pushes and horses

In the code: `show/war/field.blood`, `show/war/minds.blood`, and `Body.stops` in Life.

| What happens | What it does |
|---|---|
| Struck by an ordinary blow | Gives about a hand's breadth, then stands |
| Struck by a horse at the gallop | Driven back a step; some go down |
| Pushed while striking or taking a blow | Three times as hard to move: the feet are set |
| In reach, waiting for the next blow | Stands on his feet, no creeping in and out |
| Ranks behind | Stand; go after their place only when it is a third of a tile off |

A rider charges once, then stays and strikes from the saddle for 9 to 15 seconds before he rides out to charge again. Among those who only shoot he rides on through.

## The flag

There is none in a fight, and nobody carries one on the way there: see [flags.md](flags.md#the-banner-of-a-company).

## Round what stands in the way

In the code: `life.Blocks.toward` (A*), asked by `Field.turn_for`, the one place for it.

| What | What each man does |
|---|---|
| He can go straight | He does |
| A house, wall, cart, tree, post, ram or catapult is between | He takes the shortest way round it, each thing as thick as it is, over places half a tile apart |
| He comes to a turn of that way | He looks again at once where it goes on |
| Where he is bound for lies in something | He goes to the nearest open place beside it and stays |
| He is on his way home after the fight | The same |
| Where he is bound for lies behind him | He turns first and then runs. Backwards he only steps, at 0.55 tiles a second at most, with his face to the foe (`CAREFUL`) |
| His company's banner goes round a house | It takes the same way round as a man would, and its ranks follow |
| His place in the ranks lies in or behind a wall | His place is on this side of it, as near as is open |

A company that storms goes for the piece of wall it was sent to while that stands. When it is down, it goes up to the keep and
batters it down.
