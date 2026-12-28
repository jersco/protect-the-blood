# The noise of the world

Blades, arrows, sorcery, walls and what lies under a place by day and by night are made with Sinew, our own physical
sound models. What hands and tools do, a hammer, a pick, gear and boots, a building that is set down, is made here, in
`bodies/`, with the struck bodies of [bloodshot](https://github.com/anomalyco/bloodshot). Nothing is a recording. This
folder brings it into the game.

    node art/sounds/sounds.mjs PACK[,PACK…] [NAME …]

`PACK` is a folder with a `manifest.json` and its sounds: Sinew's, and that of `bodies/`. Needs node and ffmpeg; all of it takes some seconds.

- `list.txt` says what each noise is made of, how many variations are taken, how long, how loud and how large it may be.
  Of several names the first that the pack has is taken: softer sounds are asked for before they are there.
- The files go into `assets/sounds`, mono AAC: cut to the moment they are heard, and all as loud as each other but for
  what the list adds.
- `app/sound/noises.gen.blood` is written with them: how many there are and how long. What the pack does not have yet is
  left out with a line, and the game is quiet there. Run it again when the pack has grown.
- With names after the folder only those are made anew.

## Hands and tools

`bodies/` is a program for the Blood that bloodshot brings with it. Put it into a workspace beside bloodshot's `pkg/audio`:

    Workspace { toolchain: "0.0.23", members: ["pkg/audio", "pkg/audio/sfx", "src"] }

with `bodies/` as `src` and its two files named `.blood` instead of `.film` (or this game would take them for its own), then `blood build src -o bodies` and `./bodies PACK`, which writes a WAV for each variation.

## Without a gap

AAC puts silence before and after a sound, and a browser's loop is not exact either, so nothing is played with
`loops`. Each piece of something that goes on fades in and out (2 seconds for a bed, 0.4 for hooves and wheels), and the
game begins the next over the end of the last. Two pieces of noise that cross like that are together as loud as one, and
a tick that comes a tenth of a second late is not heard.
