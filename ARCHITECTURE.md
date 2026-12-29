# How the game is put together

One world, one set of rules, and one way to play it, whether you are alone or with friends.

```
                 app/      screens, fingers, sound          host/     who is there, SQLite, the clock of many matches
                  │   │                                      │    │
          show/ ──┘   └───────────┐              ┌───────────┘    └── line/   web sockets and files
   a world as pictures            ▼              ▼
          │                      room/   one match: seats, clock, orders, the words of the wire
          │                        │
          ├── scene/  shaders      ▼
          └───────────────────► rules/   the world, and what may be done to it
```

Every box is a package with its own `package.blood`. It can use only what it names there, so an arrow in the other
direction does not compile. `rules` names nothing: no screen, no clock, no file, no network, no chance of its own.

| Package | What it owns | What it never knows |
|---|---|---|
| `rules/` | the world, its orders, its events, how the computer's kings think | who is asking, what time it is on the wall, what anything looks like |
| `room/` | one match: who sits where, how fast time goes, which orders count | sockets, disks, screens |
| `show/` | a world and an hour as things to draw: ground, houses, people, fights | buttons, sound, the player's finger |
| `scene/` | the shaders of the game's own people, beasts and heroes | the rules |
| `app/` | what the player is at, and every screen | how a rule is decided |
| `line/` | web sockets and the files of a page on one port | this game |
| `host/` | many matches in one program, and what is written down | how a match is played |
| `trials/`, `raiding/` | worlds that play themselves, to see how rules turn out | screens |

Below them are two libraries for any game or app: [Life](https://github.com/jersco/life) paints lands, crowds, shapes, light and weather,
and [Vein](https://github.com/jersco/vein) is the app framework. What the game needs and another game would need too goes there.

## Alone and with friends are the same thing

A match is a `Room`. The server runs many of them. A realm of your own is one too, with one seat, on your phone.

```
alone            app ── Play ── Room ── World                     the room is here
with friends     app ── Play ── Guest ~~ web socket ~~ Hall ── Room ── World     the room is there, and a copy of what you may know is here
```

The app holds a `Play` (`room/play.blood`) and need not ask which of the two it is:

- `play.room.world` is the world as this player may know it,
- `play.order(order)` gives an order, says at once if it is refused, and sends it along when there is a server,
- `play.run(wall, there)` moves it on to this moment.

So a new order, building or rule works in both on the day it is written. With friends the server decides: the app
carries an order out at once so that nothing waits, and takes the server's word when it comes. [FRIENDS.md](FRIENDS.md) has the rest.

## Every realm of your own can be told again

The rules come out the same whenever the same orders are given at the same seconds. So a realm is kept as its tale
(`room/tale.blood`): the whole world at the start of a day, and every order of that day with its second, day after day. That is a
`Chapter`, a few kilobytes. `Play.watches` runs one in a room of its own while yours waits, `Play.seeks` goes to any second of it,
and `Play.takes_over` goes on from there as a realm of its own. A new chapter begins each time the game is opened, so newer rules
never tell an old day wrong for long.

The realm on the screen is saved with the app. The others lie in `realms/ID/` with their chapters, written before anything is let
go of (`app/games.blood`).

## An order's way

1. A key says `Msg.Order(.Wall)`. There is one message for all orders; `Msg.Decide` closes the sheet as well.
2. `App.give` hands it to `Play.order`.
3. `World.order` asks `World.refusal`, pays the price and changes the world. The same `refusal` greys the key, checks on the
   server and holds back the computer's kings. A price stands in one place, `Order.price`.
4. `World.advance` moves time from one event to the next. There are no ticks: a world nobody looks at costs nothing, and it comes out the
   same whether it is run in one go or a second at a time.

## A tap's way

`App.update` (`app/app.blood`) only sends on. Each subject has its own message and answers it in its own file:

| Message | Says | Answered by |
|---|---|---|
| `Tapped` | a tap on the map; `App.at` finds once what lies under it (`Hit`) | `App.on_tap`, `app/hud/tapped.blood` |
| `Order`, `Decide` | an order as the rules know it | `App.give` |
| `Town` | who works where, what is trained | `App.on_town`, `app/town/hands.blood` |
| `Board`, `Masonry` | what is being placed, and walls | `app/build/` |
| `Troops` | those chosen on the map: soldiers, riders, scouts, carts | `app/army/orders.blood` |
| `Barter`, `Watch` | goods for goods, and a fight looked at | `app/army/warroom.blood` |
| `Roam`, `Fray`, `Inside` | a hero on the land, a fight in a house, looking into one | `app/wilds/`, `app/army/`, `app/house/` |
| `Go` | the eye sent somewhere | `App.goes`, `app/eye.blood` |
| `Set` | how the player wants the game | `App.sets`, `app/saved.blood` |
| `Noise` | time to play what was heard; nothing on the screen changes by it | `App.listens`, `app/sound/noises.blood` |
| `Friends` | playing with friends | `app/friends.blood` |
| `Games` | the realms of your own, and looking back at one | `app/games.blood`, `app/looking_back.blood` |

## What the app keeps

`App` (`app/app.blood`) has the `Play`, what is saved, the picture of the map, and what the player is at, in parts that
each belong to one file: `hand` (who is chosen), `builds` (what is being placed), `eye` (where one looks), `house` (inside
a building), `played` (a fight or a walk by hand), `sheets`, `answers` (what shakes, flies up and flashes). Another
land lets go of a part by putting a new one in its place, so nothing can be forgotten. The card at the foot is one value,
`Card`; what is on the screen follows from it.

`s.world()` is the world and `s.town()` the player's town.

What is played by hand is saved with the realm (`app/by_hand.blood`): a walk, a fight in a house and the house looked into, never
with friends. Opened again it waits for a tap like the realm itself (`app/coming.blood`), and no beat of it goes by while nobody is there.

## A fight in sight

The rules say who fights, how many are left and how long it lasts; they know no single soldier. All else is made for the eye
in one `show.Field`, and only has to come out the same: whoever the rules fell, falls by the next blow.

1. `App.to_the_field` (`app/army/field.blood`) tells it each second who is in a fight that is seen: soldiers, beasts and the
   townsfolk who stand up to them, and what nobody goes through there (`life.Blocks`).
2. `App.frame` moves it on (`Field.goes_on`) and draws it picture by picture (`life.frame_live`, `Field.put`), without
   drawing the map anew. `files_now` and `folk_now` tell the map where its people are by then.

| In `show/war/` | What it does |
|---|---|
| `field`, `minds`, `blows` | who is in it; the lines, whom each goes for and how; strikes, hits and falls |
| `horde`, `mob` | what comes by night, and the townsfolk who meet it |
| `missiles`, `fire`, `casting` | arrows, thrown fire, sorcery; what a spell does waits as a `Doom` for its time |
| `deaths`, `gore` | last moments, lying there, bones, dust; blood, limbs, sparks and splinters (`osmosis.Litter`) |
| `gauges` | what is left of each, over their head; of houses and walls `app/army/gauges.blood` says it |
| `parapet`, `climb`, `siege` | those up on a wall; each one's way up, along it and down; ladders, ram and tower, told from the gate |
| `wrecks`, `breach` | houses and walls that break (`life.Answer.Breaks`): two states of damage, stones and dust at every hit; what falls is let go of as its own blocks, course by course from its top, and lies there (`osmosis.World`) |
| `heard` | what of all this makes a noise, and where; `app/sound/noises.blood` plays the nearest and weightiest of it |

`app/army/wrecks.blood` says each second what stands and how much of it is gone (`Field.sees_built`), and fades what the map
has of it. Fire and spells are `life.Flare`s, which Life works out as bodies in the air.

How a body holds itself is worked out once for each person (`scene/pose.blood`): standing, walking and work in `doing`, blows
and falls from `art/moves` (`moves.gen.blood`), a horse and rider in `riding`. `footing` keeps feet where they were put,
`flow` carries one movement into the next, `dying` is the last thing done on one's feet, `limp` hands the limbs to physics
(`osmosis.Doll`) and back. `scene/folk.blood` puts them all into the draw, skeletons and the engines of a siege among them.

What a shader of the game's own is given is declared once, in `scene/records.blood` (a person, a cell of the small map), and
its WGSL (`scene/records.part.wgsl`) is made from that, as Life's numbers and records are: the bytes are filled by field name
(`life.Record.put`), so the shader and its records cannot come apart.

`arena/` is a practice ground without the game: a few on each side, with walls and trees, run as fast as it goes.
`workshop/arena.mjs` draws what it wrote and judges how they move: pressed, jerky, idle, too close.

## What is known of the land

`show.Fog` (`show/fog.blood`) keeps which tiles are known and which are watched now, and gives both to `life.Veil`, which lifts
the mist. What stands a few tiles beyond is drawn already, so the map is drawn anew only when somebody comes to the edge of that.
The rules keep the cells the people have trod (`Town.trod`).

## Where does it go?

| You want | Go to |
|---|---|
| another building, soldier or price | `rules/build/`, `rules/army/`, `rules/world/stakes.blood`; its name in `app/look/words.blood`; its look in `show/` and `art/` |
| another thing one can order | a variant of `Order` in `rules/town/orders.blood`, with its `refusal` |
| something that happens by itself | the subject's file in `rules/`, and its moment in `Soonest` (`rules/world/advance.blood`) |
| cleverer neighbours | `rules/minds/` |
| to change what stands on the map | `show/`, and `scene/` for its shader |
| another card or sheet | `app/`, in the folder of its subject |
| something the server should tell | `room/words.blood`, and raise `WORDS` |
| another kept field | the struct, with a default, so that worlds already begun go on |

## Kept to everywhere

- Rules use whole numbers and the world's own dice, so a phone and a server come to the same end.
- A saved world is carried on, never thrown away.
- What a player may not know is not sent to them (`World.seen_by`), and is a private field.
- Physics is for the eye; rules decide.
- A file holds one idea and says in its first line which. Tests lie beside what they test.
- Words mean one thing: [GLOSSARY.md](GLOSSARY.md).
