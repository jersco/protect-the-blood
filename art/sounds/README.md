# The noise of the world

Blades, arrows, sorcery, walls and what lies under a place by day and by night. All of it is made with Sinew, our own
physical sound models; nothing is a recording. This folder brings it into the game.

    node art/sounds/sounds.mjs PACK [NAME …]

`PACK` is the folder with Sinew's `manifest.json` and its sounds. Needs node and ffmpeg; all of it takes some seconds.

- `list.txt` says what each noise is made of, how many variations are taken, how long, how loud and how large it may be.
  Of several names the first that the pack has is taken: softer sounds are asked for before they are there.
- The files go into `assets/sounds`, mono AAC: cut to the moment they are heard, and all as loud as each other but for
  what the list adds.
- `app/sound/noises.gen.blood` is written with them: how many there are and how long. What the pack does not have yet is
  left out with a line, and the game is quiet there. Run it again when the pack has grown.
- With names after the folder only those are made anew.

## Without a gap

AAC puts silence before and after a sound, and a browser's loop is not exact either, so nothing is played with
`loops`. Each piece of something that goes on fades in and out (2 seconds for a bed, 0.4 for hooves and wheels), and the
game begins the next over the end of the last. Two pieces of noise that cross like that are together as loud as one, and
a tick that comes a tenth of a second late is not heard.
