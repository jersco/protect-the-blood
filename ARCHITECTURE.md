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
| `scene/` | the shaders of the game's own people and beasts | the rules |
| `app/` | what the player is at, and every screen | how a rule is decided |
| `line/` | web sockets and the files of a page on one port | this game |
| `host/` | many matches in one program, and what is written down | how a match is played |
| `bench/` | the game as its makers start it: steps told in words, trials, what it offers | how a studio looks; the game does not know it |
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
| `Go` | the eye sent somewhere | `App.goes`, `app/eye.blood` |
| `Set` | how the player wants the game | `App.sets`, `app/saved.blood` |
| `Noise` | time to play what was heard; nothing on the screen changes by it | `App.listens`, `app/sound/noises.blood` |
| `Friends` | playing with friends | `app/friends.blood` |
| `Games` | the realms of your own, and looking back at one | `app/games.blood`, `app/looking_back.blood` |

## What the app keeps

`App` (`app/app.blood`) has the `Play`, what is saved, the picture of the map, and what the player is at, in parts that
each belong to one file: `hand` (who is chosen), `builds` (what is being placed), `eye` (where one looks), `sheets`, `answers` (what shakes, flies up and flashes). Another
land lets go of a part by putting a new one in its place, so nothing can be forgotten. The card at the foot is one value,
`Card`; what is on the screen follows from it.

`s.world()` is the world and `s.town()` the player's town.

## A fight in sight

A company is in the field (`Group.afield`, `Horde.afield`) as soon as it has a foe it may fight, or what it was sent against, within twelve tiles where the player can see it. Only that company: a town's other companies come by the guard's own rules, one after another, on foot, from where they are, and a storm no longer pulls in all who stand within the wall. While a company or horde is `afield` the rules do not walk it, open a battle with it, hack, shoot or rally for it, and the guard leaves it alone. A fight nobody sees still goes on in rounds (`rules/army/fights.blood`); when a fight in sight goes out of sight it is given back to the rounds with who is left.

A fight in sight is one simulation from the first arrow to the last man, entered long before contact and left long after. The soldiers decide every blow man by man (`show/war/`), and the rules keep the book: no numbers are rolled, a blow is `Unit.blow` from `rules/army/blows.blood`, and the same numbers reckon a fight nobody sees.

1. A company is told to the field by `Field.told(side, company, Bidding, Stance)` (`show/war/company.blood`): where to hold, go, fight, storm or raze, and how far it lets itself be drawn (`Stand`, `Guard`, `Chase`).
2. `App.field_gang` runs four times a second, not every frame. It sends the orders that bring a company in, hands the field the men of any company it has not got from where each is drawn with his facing, stops and hides their map walks, tells every company afield what it is at, and asks `Field.news()` for an `Afield`: who has fallen and by whom, where each company and horde stands, blows on walls and buildings, and whether a company is still engaged.
3. The news comes into the world as the order `Order.Field(Afield)` (`rules/army/afield.blood`), so a realm told again hears the same. The fallen leave their companies and hordes as they do in rounds: soldiers lost, blood for the fountain, heroes falling, experience, reports, the feud, plunder, mood and the `Slew`/`Stood` news. Blows go through `batter_wall` and `batter`, leaving gaps and plunder. `engaged: false` gives the company back, to go on with its goal or home to its post; when the last foe is gone one report of the whole fight is written as `finish` writes one.
4. The handover is seamless: the map's walk stops while the field has the man and is begun anew from where the field leaves him, with his pace, facing and pose, so nobody jumps and nobody flickers. A company leaves the field only after five seconds with no foe within twelve tiles. Starting or ending a fight draws nothing anew.
5. The field's clock stops when the player pauses, and faster play runs it in more steps of the same length, never longer ones. Players' orders for a company afield go to `Field.told` at once and to the rules as its goal; the computer's lords and hordes have their goals told as `Bidding`s too.

| In `show/war/` | What it does |
|---|---|
| `company`, `drill`, `formation` | a company's anchor, line and places; `Bidding`, `Stance`, `Drill` |
| `field`, `minds`, `blows`, `news` | who is in it; lines and whom each goes for; fixed blows and falls; the news told back |
| `horde`, `mob` | what comes by night, and the townsfolk who meet it |
| `missiles`, `fire`, `casting` | arrows, bolts and stones that fly and strike; thrown fire, sorcery; what a spell does waits as a `Doom` for its time |
| `deaths`, `gore` | last moments, lying there, bones, dust; blood, limbs, sparks and splinters (`osmosis.Litter`) |
| `gauges` | what is left of each, over their head; of houses and walls `app/army/gauges.blood` says it |
| `parapet`, `climb`, `siege` | those up on a wall; each one's way up, along it and down; ladders, ram and tower, told from the gate |
| `wrecks`, `breach` | houses and walls that break (`life.Answer.Breaks`): two states of damage, stones and dust at every hit; what falls is let go of as its own blocks, course by course from its top, and lies there (`osmosis.World`) |
| `heard` | what of all this makes a noise, and where; `app/sound/noises.blood` plays the nearest and weightiest of it |

`app/army/field.blood` hands men and hordes between the map and the field and carries the news to the rules as orders. `app/army/wrecks.blood` says each second what stands and how much of it is gone (`Field.sees_built`), and fades what the map has of it. Fire and spells are `life.Flare`s, which Life works out as bodies in the air.

How a body holds itself is worked out once for each person (`scene/pose.blood`): standing, walking and work in `doing`, blows and falls from `art/moves` (`moves.gen.blood`), a horse and rider in `riding`. `footing` keeps feet where they were put,
`flow` carries one movement into the next, `dying` is the last thing done on one's feet, `limp` hands the limbs to physics
(`osmosis.Doll`) and back. `scene/folk.blood` puts them all into the draw, skeletons and the engines of a siege among them.

The game's own shaders are Blood too, in `scene/shader`: `person`, `figure` and `beast` say how a body is bent, the files after
their draws how it looks, and the light, the lamps and the bones come from `life.shader`. What a person and a cell of the small
map is given as bytes is declared in `scene/records.blood` and filled by field name (`life.Record.put`); a test holds it beside
what the shader reads, so the two cannot come apart.

## The studio

`studio/` is an app of its own that holds the whole game (`View.scope`, `Cmds.hand`) and lays its tools over it. The game knows nothing of it.
The seams, each of which can be used without the others:

- `life.watch` (Life) looks at bodies picture after picture and names what an eye would call wrong: goes backwards, jumps, snaps round,
  stands in another, is stuck. It knows places and times, nothing of a game.
- `app/inside/inside.blood` is all an app needs that has the game inside; `App.watched` says who is where, and `App.lens` at which hour and
  time of year it is seen.
- `bench/` puts a way in by words around the game: `/?do=` with the steps of `bench/steps.blood`, `trials` for what is tried, and `offers` for
  what a studio lists. `vein dev realm.bench mac` opens it by itself, with a saved realm of its own; Vein Desktop shows it on its stage, several
  checkouts beside each other. What players get has none of it.
- `studio/` is the window: trials, faults with a plan of where that one went, numbers of the source on sliders, hours and seasons. It has no rights.
- `life.studio` (Life) is the model room, and `life.studio.desk` its other half with the machine: it reads and writes the numbers of the source for
  the window, and makes a model anew whenever its source changes. Neither knows this game; `studio/models.blood` says what there is, and `desk()`
  in `studio/desk/main.blood` what makes it.
- `studio/desk/` is that desk for this game; it also judges the trials without a screen and lays pictures side by side.

How to use it: [notes/studio.md](notes/studio.md). `arena/` is a practice ground without the game, for the field alone and for what it costs.

## What is known of the land

`show.Fog` (`show/fog.blood`) keeps which tiles are known and which are watched now, and gives both to `life.Veil`, which lifts
the mist. What stands a few tiles beyond is drawn already, so the map is drawn anew only when somebody comes to the edge of that.
The rules keep the cells the people have trod (`Town.trod`).

## Where does it go?

| You want | Go to |
|---|---|
| another soldier, or one that costs, strikes or moves differently | its page in `rules/army/roster.blood` (price, arms, life, harm) and `show/war/makes.blood` (size, pace, reach, blow); its name in `rules/world/names.blood` and picture in `app/look/pictures.blood`; its figure in `show/` and `art/` |
| another building, or one that costs or holds differently | its page in `rules/build/plans.blood`; its name in `rules/world/names.blood` and picture in `app/look/pictures.blood`; its look in `show/` and `art/` |
| another thing one can order | a variant of `Order` in `rules/town/orders.blood`, with its `refusal` |
| something that happens by itself | the subject's file in `rules/`, and its moment in `Soonest` (`rules/world/advance.blood`) |
| cleverer neighbours | `rules/minds/` |
| to change what stands on the map | `show/`, and `scene/` for its shader |
| another card or sheet | `app/`, in the folder of its subject |
| something the server should tell | `room/words.blood`, and raise `WORDS` |
| another kept field | the struct, with a default, so that worlds already begun go on |

## Kept to everywhere

- Rules use whole numbers and the world's own dice, so a phone and a server come to the same end.
- A saved world is carried on, never thrown away. `room/carried.blood` opens it, leaving out only what no version knows any more (`room/salvage.blood`), and `World.made_whole` ties up what is left loose. `saves/` holds a war as each version wrote it down, and every release opens them all.
- What a player may not know is not sent to them (`World.seen_by`), and is a private field.
- Physics is for the eye; rules decide.
- Nothing in a fight is rolled: the same blow numbers serve the field and the rounds nobody sees, and a feat (behind, charge, braced, ambush, head, fifth) is earned by what is done, never by luck. `chance` is where a thing is seen to look, never who falls.
- Nobody is told how a fight will go. A reckoning stays inside the rules for the computer's rulers and how many soldiers a tap sends, from kinds, numbers and walls only, never by playing the fight ahead.
- One owner of a man's place at a time: the map's walk stops while the field has him and begins anew from where the field leaves him; no step at a handover is longer than his pace.
- Starting or ending a fight, and every handover, draws nothing anew and does no work over all tiles or towns in a frame.
- A file holds one idea and says in its first line which. Tests lie beside what they test.
- Words mean one thing: [GLOSSARY.md](GLOSSARY.md).
