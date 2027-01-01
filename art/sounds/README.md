# The noise of the world

Blades, arrows, sorcery, walls and what lies under a place by day and by night are made with Sinew, our own physical
sound models. What hands and tools do, a hammer, a pick, a building that is set down, is made here, in `bodies/`, with
the struck bodies of [bloodshot](https://github.com/anomalyco/bloodshot). The small sounds of life — pigs, talk by the
fire, a soldier's grunt, marching feet, gear, a tree coming down, the saw, the sickle and the millstone — are made from
recordings of the Red Library (USC Cinema, archive.org), all **CC0 1.0** (public domain). Nothing else is a recording.
This folder brings all of it into the game.

    blood run --release realm.art.main -- sounds PACK[,PACK…] [NAME …]

`PACK` is a folder with a `manifest.json` and its sounds: Sinew's, that of `bodies/`, and the sounds of life. The
manifest names each sound and its files, as `{"sounds":[{"name":"pig","files":["pig-1.wav",…]},…]}`. Where two packs have
the same name the last pack given wins; give the sounds of life last. Needs node and ffmpeg; all of it takes some seconds.

- `list.txt` says what each noise is made of, how many variations are taken, how long, how loud and how large it may be.
  Of several names the first that the pack has is taken: softer sounds are asked for before they are there.
- The files go into `assets/sounds`, mono AAC: cut to the moment they are heard, and all as loud as each other but for
  what the list adds. The sounds of life are already cut, faded and levelled by their maker, in the order they are to
  keep; only one common gain (`KEEP` in `sounds.blood`) is added to them.
- `app/sound/noises.gen.blood` is written with them: how many there are and how long. What the pack does not have yet is
  left out with a line, and the game is quiet there. Run it again when the pack has grown.
- With names after the folder only those are made anew.

## Sounds of life

Small, soft, dry, mono cuts of the Red Library (USC Cinema, archive.org), **CC0 1.0**, so free to use. All the
recordings used, and what each became:

- [R01-70, Adult pigs grunting](https://archive.org/download/Red_Library_Animals_Farm/R01-70-Adult%20Pigs%20Grunting.flac)
  and [R24-07, Pigs with cart at trough](https://archive.org/download/Red_Library_Animals_Farm/R24-07-Pigs%20with%20Cart%20at%20Trough.flac): `pig`
- [R07-28, Two to four men talking close up](https://archive.org/download/Red_Library_Crowds_Men/R07-28-Two%20to%20Four%20Men%20Talking%20Close%20Up.flac)
  and [R08-58, Men talking quietly](https://archive.org/download/Red_Library_Crowds_Men/R08-58-Men%20Talking%20Quietly.flac): `talk`
- [R19-16, Male grunts](https://archive.org/download/Red_Library_Voices_Men_2/R19-16-Male%20Grunts.flac): `grunt`
- [R27-43, Metal gear rattles on army](https://archive.org/download/Red_Library_Foley_Props_5/R27-43-Metal%20Gear%20Rattles%20on%20Army.flac)
  and [R12-62, Bridle and leather foley](https://archive.org/download/Red_Library_Foley_Props_1/R12-62-Bridle%20and%20Leather%20Foley.flac): `gear`
- [R16-16, Small platoon marching](https://archive.org/download/Red_Library_Footsteps_4/R16-16-Small%20Platoon%20Marching.flac): `march`
- [R22-44, Tree falls and hits ground](https://archive.org/download/Red_Library_Nature_Rain/R22-44-Tree%20Falls%20and%20Hits%20Ground.flac)
  and [R27-16, Wood splinters and creaks](https://archive.org/download/Red_Library_Creaks/R27-16-Wood%20Splinters%20and%20Creaks.flac): `tree`
- [R18-40, Scrape or sweep wood surface](https://archive.org/download/Red_Library_Foley_Props_2/R18-40-Scrape%20or%20Sweep%20Wood%20Surface.flac): `saw`, and of each of its five strokes alone `rasp`, for whoever is seen to saw
- [R26-28, Sword whooshes](https://archive.org/download/Red_Library_Weapons_Swords/R26-28-Sword%20Whooshes.flac)
  and [R18-06, Straw or brush rattles and crackles](https://archive.org/download/Red_Library_Foley_Props_2/R18-06-Straw%20or%20Brush%20Rattles%20and%20Crackles.flac): `sickle`
- [R10-52, Large object dragged on ground](https://archive.org/download/Red_Library_Foley_Props_1/R10-52-Large%20Object%20Dragged%20on%20Ground.flac): `millstone`

`march` is one loop of eight real steps, one each 0.6 s, exactly 4.8 s long: the game begins it again at its end
(`Bed.March` in `app/sound/noises.blood`). `tree` comes down in two parts: a creak, then its impact 0.95 s after it
begins; the game starts it that much before the tree on the screen reaches the ground (`acts.blood`). `saw` and
`millstone` have their pauses in them; `millstone` fades in and out by itself, so when it goes on two overlap by 0.6 s
(`about.blood`). `pig`, `talk` and `grunt` are voices of the place and of choosing a company.

## Hands and tools

`bodies/` is a program for the Blood that bloodshot brings with it. Put it into a workspace beside bloodshot's `pkg/audio`:

    Workspace { toolchain: "0.0.23", members: ["pkg/audio", "pkg/audio/sfx", "src"] }

with `bodies/` as `src` and its two files named `.blood` instead of `.film` (or this game would take them for its own), then `blood build src -o bodies` and `./bodies PACK`, which writes a WAV for each variation.

## Without a gap

AAC puts silence before and after a sound, and a browser's loop is not exact either, so nothing is played with
`loops`. Each piece of something that goes on fades in and out (2 seconds for a bed, 0.4 for hooves and wheels), and the
game begins the next over the end of the last. Two pieces of noise that cross like that are together as loud as one, and
a tick that comes a tenth of a second late is not heard. The march is the exception: it is cut to loop at its own length
with a silence between its last step and its first, so it has no fade and begins again at exactly 4.8 s.
