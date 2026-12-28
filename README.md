# Protect the Blood

A strategy game for a few friends on one living map. Everybody has a king. Gather, build a castle, raise an army, or
send an assassin by night. The last king alive wins.

From above it is a land with towns, woods, mountains and lakes. From near by you are your king or your assassin, on the
open land and inside every house, and you fight whoever is there yourself.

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
../vein/vein build web      # makes the web app to give to people
```

## Where things are

[ARCHITECTURE.md](ARCHITECTURE.md) says how it hangs together, and [GLOSSARY.md](GLOSSARY.md) what its words mean.

- `rules/`: the game itself, with no screen, clock or network
- `room/`: one match, played alone on a phone or by friends on a server
- `show/`: a world as pictures: ground, houses, people, fights; `scene/` has their shaders
- `app/`: the screens and everything one can touch
- `host/`, `line/`: the server for friends: [FRIENDS.md](FRIENDS.md)
- `art/`: what makes every picture and every model. All of it is our own
- `trials/`: plays whole worlds by itself and tells day by day how they go: `notes/trials.md`; `raiding/` tells one town's nights in words
- `workshop/`: a studio beside the running game, for its light, its shaders and its land: `notes/workshop.md`
- `notes/`: how each part works; `PLAN.md`, `KING.md` and `COURT.md` say what it was planned as

## Music

All of it is our own: written as notes in `art/music/songs.mjs` (a piece for each thing the game is about) and
`art/music/cues.mjs` (the short calls), and played by the strings, choir, horns, drums, bells and lutes of
[bloodshot](https://github.com/anomalyco/bloodshot), which works every sound out and has no recordings. The one old tune in
it is the "Dies irae", from the 13th century. `sh art/music/score.sh WORK [NAME …]` plays it into `assets/music` and
`assets/calls`; `app/sound/music.blood` says when a piece is played, `calls.blood` beside it when a call is.

| Played | Pieces |
|---|---|
| When the game opens | `realm` |
| Over your town, by the hour and the season | `day-1` `day-2` `winter` `dusk` `night-1` `night-2` |
| By the place under the eye | `wild` `foreign` (another king's town) `hall` (inside a house) |
| When they are on their way to you | `threat` |
| In fights | `battle-1` `battle-2`, `siege` when your own town is stormed |
| Led by your own hand | `stalk`, `duel` when somebody goes for you |
| At the end of a king | `requiem` for yours, `crown` for the last alive |

## Sounds

Fights, sorcery, sieges and the places themselves are made with Sinew, our own physical sound models: no recordings.
`node art/sounds/sounds.mjs PACK` makes `assets/sounds` out of its pack ([how](art/sounds/README.md)).

The field says what makes a noise and where (`show/war/heard.blood`). `app/sound/noises.blood` plays the nearest and
weightiest of it, at most eight at once, louder the nearer the eye, and nothing from beyond what is seen; under it lie up
to three beds: wind, town, night, water, fire and the roar of a battle, which grows with those who fight. In a large one the
music gives way a little.

MIT licence. The typefaces have their own, in `assets/licenses`.
