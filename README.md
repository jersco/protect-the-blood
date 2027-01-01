# Protect the Blood

A strategy game for a few friends on one living map. Everybody has a keep. Gather, build a castle, raise an army and
bring the others down. The last keep standing wins.

From above it is a land with towns, woods, mountains and lakes. From near by you see everybody at their work
and every soldier in a fight.

It is made in the open, in [Blood](https://blood-lang.org), with [Vein](https://github.com/jersco/vein), and its land, light and
crowds are painted by [Life](https://github.com/jersco/life).

## Play and change it

It stands on the newest [Vein](https://github.com/jersco/vein) and [Life](https://github.com/jersco/life), each cloned beside it:

```sh
git clone https://github.com/jersco/vein
git clone https://github.com/jersco/life
git clone https://github.com/jersco/protect-the-blood && cd protect-the-blood
../vein/vein dev web        # runs it in the browser, and changes it as you save, here and in life
../vein/vein check          # finds mistakes
../vein/vein test rules     # the rules
../vein/vein test           # the game, used the way a person does
../vein/vein test app/tests --release -k "a pause"   # one of its tests, in seconds
../vein/vein lint           # what works but could be better
../vein/vein build web      # makes the web app to give to people
```

## Where things are

[ARCHITECTURE.md](ARCHITECTURE.md) says how it hangs together, and [GLOSSARY.md](GLOSSARY.md) what its words mean. [spec/](spec/README.md) has the rules and every number in tables.

- `rules/`: the game itself, with no screen, clock or network
- `room/`: one match, played alone on a phone or by friends on a server
- `show/`: a world as pictures: ground, houses, people, fights; `scene/` has their shaders
- `app/`: the screens and everything one can touch
- `layers/`: a plugin that plays loops on one clock, for the music of a fight; iPhone and web
- `host/`, `line/`: the server for friends: [FRIENDS.md](FRIENDS.md)
- `art/`: what makes every picture and every model, our own; and the sounds, with their sources in `art/sounds/README.md`
- `bench/`: the game as its makers start it, which goes to any scene by words: `vein dev realm.bench mac`, `vein do offers`; `vein do open_address '/?do=show:barracks'` has that building whole before the eye
- `trials/`: plays whole worlds by itself and tells day by day how they go: `notes/trials.md`; `raiding/` tells one town's nights in words
- `studio/`: the game inside an app that names what moves wrongly in it, and has its numbers on sliders: `notes/studio.md`
- `notes/`: how each part works; `PLAN.md` says what it was planned as

## Music

It is our own. The pieces are written as notes in `art/music/songs.blood` (a piece for each thing the game is about) and
`art/music/cues.blood` (the short calls), and are played by the strings, choir, horns, drums, bells and lutes of
[bloodshot](https://github.com/anomalyco/bloodshot), which works every sound out and has no recordings. The one old tune in
it is the "Dies irae", from the 13th century. `blood run --release realm.art.main -- music WORK [NAME …]` plays it into `assets/music` and
`assets/calls`; `app/sound/music.blood` says when a piece is played, `calls.blood` beside it when a call is.

| Played | Pieces |
|---|---|
| When the game opens | `realm` |
| When the day turns, by the hour and the season | `day-1` `day-2` `winter` `dusk` `night-1` `night-2`, or in Calm `town-calm` `night-calm` `dusk` |
| When you enter a house | `hall` |
| When you lead somebody by your own hand | `wild` `stalk` |
| At the end of a king | `crown` for the last alive |

Each is heard once when that happens, and not again until it does; all else of the time the place itself is heard.

What is about a foe is Blood Vigil, made with Sinew like the sounds below: parts that go round together and are faded
in and out of each other (`app/sound/vigil.blood`, played by the plugin in `layers/`, brought in by
`blood run --release realm.art.main -- layers FOLDER CALM`). They are fetched when a foe is first seen.

| Played | Parts |
|---|---|
| When they are on their way to you | `threat-calm`, and as they come nearer `threat-low`, `threat-drums`, `threat-choir` |
| In fights | `battle-drums`, and as they grow `battle-strings`, `battle-brass`, `battle-choir`; the first three when a town is stormed |
| When somebody goes for whoever you lead | `battle-drums` `battle-strings` |
| At the end of your king | `threat-low` `threat-choir` |

## Sounds

Fights, sorcery, sieges and the beds of a place are made with Sinew, our own physical sound models, and what hands and
tools do with bloodshot (`art/sounds/bodies`): no recordings. The small sounds of life — pigs, talk by the fire, a
company's grunt, gear, marching feet, a tree coming down, the saw, the sickle and the millstone — are cut from the Red
Library (USC Cinema, archive.org), all **CC0 1.0**; every recording used and what it became is named in
[art/sounds/README.md](art/sounds/README.md). `blood run --release realm.art.main -- sounds PACK,PACK` makes `assets/sounds` out of the packs ([how](art/sounds/README.md)).

The field says what makes a noise and where (`show/war/heard.blood`). `app/sound/noises.blood` plays the nearest and
weightiest of it, louder the nearer the eye, and nothing from beyond what is seen. Small blows are heard one at a time and
only from close by; the roar of the fight stands for the rest. After something great, as a wall that falls, they hold back.
Under it lies one bed, of the place or of the battle, and beside it fire or water that is close. Zoomed out to the whole
land there is none of the work or of the place, only warnings, the player's acts, a fight and music.

What the player does is heard at once and never held back: a company that is chosen or sent, a building that is taken up,
turned and set down (`app/sound/acts.blood`). A company chosen shifts its gear and, by turns with gear alone, a grunt with
it, at most once in 2 seconds. From close by those at work in the middle
of the picture are heard, each blow as it is seen to fall (`app/sound/work.blood`). A piggery or a fire is heard again
only after 15 to 30 seconds, and a tree comes down with the tree on the screen. The order of loudness: warnings, the
player's own acts, what happens near the middle, the place, and music under all of it.

The settings ask how much sound is wanted: Calm, which is the default, Normal or Full. What each comes to, in noises at
once, in seconds between them and in loudness, stands in `app/sound/much.blood`.

MIT licence. The typefaces have their own, in `assets/licenses`.
