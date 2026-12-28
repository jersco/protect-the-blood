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

- `rules/`: the game itself, with no screen, clock or network
- `*.blood` beside this file: the app that shows it and is played with
- `scene/`: what the game adds to Life's land: its people, beasts, heroes and houses, with their shaders
- `art/`: what makes every picture and every model. All of it is our own
- `measure/`: plays thousands of games between computer neighbours, to see whether they are fair
- `growing/` and `raiding/`: how towns fare over the days, and what comes for one night after night, told in words
- `workshop/`: a studio beside the running game, for its light, its shaders and its land: `notes/workshop.md`
- `notes/`: how each part works; `PLAN.md`, `KING.md` and `COURT.md` say what it is to become

## Music

| Mood | Track | Author | Licence | Page |
|---|---|---|---|---|
| Day | Angevin | Kevin MacLeod | CC-BY 4.0 | https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1200110 |
| Day | Medieval: The Bard's Tale | RandomMind | CC0 1.0 | https://opengameart.org/content/medieval-the-bards-tale |
| Night | Ossuary 6 - Air | Kevin MacLeod | CC-BY 4.0 | https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1500048 |
| Night | Ancient caverns | congusbongus | CC0 1.0 | https://opengameart.org/content/ancient-caverns-horror-ambient-loop |
| Night | Cathedral in the forest | congusbongus | CC0 1.0 | https://opengameart.org/content/cathedral-in-the-forest-ambient-loop |
| Battle | Epic March Loop | Eldritch Grim | CC0 1.0 | https://opengameart.org/content/epic-march-loop |
| Battle | Medieval: Battle | RandomMind | CC0 1.0 | https://opengameart.org/content/medieval-battle |
| Battle | Five Armies | Kevin MacLeod | CC-BY 4.0 | https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1100875 |

The tracks are AAC conversions of the originals, in `assets/music`. The licence texts and credits are in
`assets/licenses/music.txt`.

MIT licence. The typefaces have their own, in `assets/licenses`.
