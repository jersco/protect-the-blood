# The desk, by words

The desk is the studio without a window: it judges trials, measures models and throws, and lends the window its numbers.
One table of words drives the command line, its help and the MCP server, so a word is the same by every door.

## The words

    blood run --release realm.studio.desk.main -- help                 every word, and what it takes
    blood run --release realm.studio.desk.main -- help judge           one word
    blood run --release realm.studio.desk.main -- judge                all trials, on several threads
    blood run --release realm.studio.desk.main -- judge field         one trial
    blood run --release realm.studio.desk.main -- judge field faults  each fault by itself
    blood run --release realm.studio.desk.main -- judge keep before.txt
    blood run --release realm.studio.desk.main -- judge since before.txt
    blood run --release realm.studio.desk.main -- path field 3 1.2 1.9
    blood run --release realm.studio.desk.main -- at field 12.5
    blood run --release realm.studio.desk.main -- states
    blood run --release realm.studio.desk.main -- pairs knight
    blood run --release realm.studio.desk.main -- moves knight
    blood run --release realm.studio.desk.main -- facts hall
    blood run --release realm.studio.desk.main -- flights arrow

`help` alone lists them all; a word that is not there says so and lists them.

`judge ... keep FILE` plays the trials and keeps the judgement in FILE: per trial and kind of fault, how often and for how
long. `judge ... since FILE` plays them again and prints only what is worse or better, as `field, stands in another: 3 -> 5`.
That is how a change to fighting is checked: keep before, change, since after.

Each run uses at most `BLOOD_THREADS` threads (4 while working here). `BLOOD` says where Blood is where it is not on the PATH.

## The window: sheet and look

Only one window exists, so `sheet` and `look` hold it one at a time, by `build/studio/window.lock` (the holder's pid and the
time). A lock of one who is dead, or a minute old, is taken over; waiting thirty seconds brings word of who has it.

    blood run --release realm.studio.desk.main -- sheet FILE.png hour:dawn "hour:night;turn:90"
    blood run --release realm.studio.desk.main -- look --do practice:field:swordsman:10:pikeman:10 > FILE.png
    blood run --release realm.studio.desk.main -- look --model Swordsman:cut:90:400:3:2 --out FILE.png

`look --do` takes steps as `/?do=STEPS`, `look --model` a model as `/?model=NAME:ACT:SIDE:MS:WHICH:LIGHT`. Without `--out` the
picture comes back as the answer's image (over MCP) or on standard output (on the command line). With no window open, `look`
says so and how to open one: `vein dev realm.studio mac`.

## Opening it, and looking at all of it

    ../vein/vein desktop                                               the eye beside the game; then "Blood Studio" in the pane's title

It needs no window of its own: Vein Desktop shows it on its stage, beside other copies of the game. The desk starts with it
(`"helper"` in `studio/app.json`), is started again if it ends, and says what it has to say in `.vein/helper/realm.studio.log`.
`vein dev realm.studio mac` still opens a window of its own, for the same studio.

A seat of `vein do --seat NAME` that was sent to a model or to steps sees only what is in the middle, for pictures of the scene.
`/?room=game`, `models`, `map` or `projects` gives it the whole studio with its docks, as it has before it is sent anywhere; steps
may follow, as `/?room=map;hour:dusk`.

## MCP

`.mcp.json` in the game's folder names the server, so any client started there has it:

    { "mcpServers": { "studio": { "command": "scripts/studio.sh", "args": [] } } }

`scripts/studio.sh` finds Blood through `BLOOD`, `../vein/.toolchain/*/blood` or the PATH, builds the desk once, and runs it
with `mcp`. Starting the desk with `mcp` does the same without the script.

The server speaks the Model Context Protocol on standard input and output, one JSON message a line, no port. For each call it
builds the newest source — `blood build realm.studio.desk.main -o build/studio/desk-<its pid> --release`, quick where nothing
changed — and runs that program with the word, so an agent never judges old code and many servers never write one file. A build
that fails is answered with the compiler's first errors. Each server removes its own built files when its line closes.

An example, by hand:

    $ build/studio/desk-mcp mcp
    {"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}
    {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-06-18",...}}
    {"jsonrpc":"2.0","id":2,"method":"tools/list"}
    {"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"judge",...},{"name":"facts",...},...]}}
    {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"judge","arguments":{"trials":["field"],"faults":true}}}
    {"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"field: 29 watched for 40.0 s, ..."}],...}}

`tools/call` takes each word's arguments by name, as `tools/list` tells them. A picture (`look`, without `out`) comes back as
image content. Several agents can run servers at once; the trials, facts and flights need no window and no lock.

## Maps

A map is a few lines of words: the number its land is made from, for how many kings, and what was drawn on it (`maps/*.land`). In the window, `Map` draws them: take a tool, pull it over the land, and the land is made again at once; `Save` writes the file and it is the map every new game for as many kings is played on: there is one for each number. The same by words:

    land maps/the-long-range.land --out range.png
    land maps/the-long-range.land --do "river 40 200 to 160 230 size 3; mountain 90 90 size 12 high 12; town 92 49 to 110 60" --keep

Both say what every king has within a walk of his hall, and what is unfair. `mountain`, `level`, `road`, `river`, `lake`, `land`, `forest` and `glade` shape the ground, `gold`, `stone` and `berries` put a heap there, `town` and `shrine` move the nearest one, and `undo` takes the last back. `rules/land/maps.gen.blood` is written from the files: change those. An open desk tells every window of a changed file at once, and writes the table when nobody has changed one for twenty seconds, for that is a new build.

### Single things

Trees, boulders, ruins and the like are set down one by one: for the eye alone, people walk past them, and no tree of the land's own
grows where one stands. In the window: take one at the left and click the land; click one that stands there to choose it, pull its
ring to move it, and set look, turn and size at the right. `[` and `]` turn it, Cmd D makes another, Delete takes it away, Cmd Z
takes the last step back. By words, and as the MCP tools `things` and `place`:

    things the-vale                                                    what there is to place, and what stands there, by number
    place the-vale --do "place boulder 44.1 46.6 look 3 turn 54 size 1.2; move 3 to 50 51; change 4 turn 90; remove 5"
    place the-vale --do "place pine 48 50" --see --near 200 --hour dusk --out pine.png
    place the-vale --see --at "44 47"                                  only looks

`place` writes the map's file, and every window that has that map open and unchanged shows it at once. Its picture comes from a seat
of its own. In a window or a seat, `/?room=map=the-vale` opens a map with the docks and `/?room=land=the-vale` without them.
The lines are kept in the map's file as they are written here. A new kind of thing is a name in `rules/land/placed.blood` and a
picture in `show/land/set_down.blood`.
