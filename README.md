# Protect the Blood

A strategy game for a few friends on one living map. Everybody has a king. Gather, build a castle, raise an army, or
send an assassin by night. The last king alive wins.

From above it is a land with towns, woods, mountains and lakes. From near by you are your king or your assassin, on the
open land and inside every house, and you fight whoever is there yourself.

It is made in the open, in [Blood](https://blood-lang.org), with [Vein](https://github.com/jersco/vein).

## Play and change it

It needs Vein 0.5.13, which is on its way: with an older release it does not build yet.

```sh
curl -fsSL https://github.com/jersco/vein/releases/latest/download/install.sh | sh
git clone https://github.com/jersco/protect-the-blood && cd protect-the-blood
vein dev web        # runs it in the browser, and changes it as you save
vein check          # finds mistakes
vein test rules     # the rules
vein test           # the game, used the way a person does
vein build web      # makes the web app to give to people
```

## Where things are

- `rules/`: the game itself, with no screen, clock or network
- `*.blood` beside this file: the app that shows it and is played with
- `scene/`: how the land, the light and the people are drawn, with the shaders
- `art/`: what makes every picture and every model. All of it is our own
- `measure/`: plays thousands of games between computer neighbours, to see whether they are fair
- `workshop/`: a studio beside the running game, for its light, its shaders and its land: `notes/workshop.md`
- `notes/`: how each part works; `PLAN.md`, `KING.md` and `COURT.md` say what it is to become

MIT licence. The typefaces have their own, in `assets/licenses`.
