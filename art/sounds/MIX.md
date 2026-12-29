# What is heard over what

What the player does and what goes on near them is to be heard, not loud. From loud to quiet: warnings, the player's own
acts, what happens near the middle of the picture, the place, and music at least 6 LU under the acts and the work.

## What others do

Ideas only. *Read* means the page itself; *excerpt* means only what a search showed of it, as the page would not open.

- **Silence is part of the music.** Age of Empires IV has long quiet stretches while one explores, and lets the music of a
  battle fade as one scrolls away from it ([Audiokinetic](https://blog.audiokinetic.com/en/the-music-of-age-of-empires-iv/),
  excerpt).
- **The height of the eye is a mixer.** Civilization VII thins its sound to the core as one zooms out, and small movements
  go first ([A Sound Effect](https://www.asoundeffect.com/civilization-vii-game-audio/), read). Crusader Kings lets the land
  come alive as one zooms in, out of one bed and not hundreds of sources
  ([diary 54](https://forum.paradoxplaza.com/forum/threads/1465030/), excerpt). Anno 1800 built a new system for zooming and
  for jumping about the map, but does not say how ([podcast](https://www.asoundeffect.com/anno-1800-game-audio/), read).
- **Few of many.** Civilization VII ranks what sounds by its distance and limits how many of a kind there are (read).
  Diablo IV gives each sound a weight and limits them too
  ([Blizzard](https://news.blizzard.com/en-us/article/23731236/diablo-iv-quarterly-updateoctober-2021), read).
- **An act is answered at once.** In Diablo IV a sound confirms that a button was taken. In Civilization VII most acts of the
  player press the noise of battle down for a moment, that noise sinks by 10 dB in 24 seconds, and choosing somebody was
  made shorter and snappier (all read).

Nothing on the mix was found for Manor Lords, Stronghold or They Are Billions, and nowhere a number for music against
noises: the 6 LU are our own.

## What we made of it

| | Where |
|---|---|
| Two at work are heard in Calm, nearest the middle first, each blow as it is seen; nothing of it from far off | `app/sound/work.blood` |
| Of a place close by one thing at a time: the saw, the millstone, the market, a felled tree, pigs in the sty and talk by the fire; each piggery and each fire at most once in 15 to 30 seconds | `app/sound/about.blood` |
| Zoomed out to the whole land nothing of the work or of the place is heard; only warnings, the player's acts, a fight and music remain | `work_heard` in `app/sound/work.blood` |
| Acts are short and dry, and no limit holds them back | `app/sound/acts.blood` |
| Music when the day turns, in the hall, before a foe, at an end; else silence with the place in it | `app/sound/music.blood` |
| Music gives way to a fight and to those at work | `App.music_beside` in `app/sound/noises.blood` |
| How much of all of it: Calm, Normal, Full, and the music by itself | `app/sound/much.blood` |

Thirty seconds each, in Calm with music at normal, in LUFS of the time each kind is heard. The loudest moment is in brackets.

| | Whole | Warnings | Own acts | Near work or fight | Place | Music |
|---|---|---|---|---|---|---|
| Town, building and sending | -31 (-23) | | -27 (-24) | -34 (-30) | -39 | -46 |
| Fight | -31 (-23) | -29 (-24) | | -34 (-28) | -36 | -42 |
| Siege | -31 (-24) | | | -33 (-25) | -36 | -41 |
