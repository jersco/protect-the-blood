# Protect the Blood

A strategy game in Blood, on Vein (screens), Life (the painter) and Osmosis (physics), each cloned beside this folder. **Goal:** see a change in the running game within seconds.

## Read first

- [ARCHITECTURE.md](ARCHITECTURE.md): the layers and which may know which. [GLOSSARY.md](GLOSSARY.md): the words; use them in names.
- [spec/](spec/README.md): the rules in short words and every number of the game in tables. **Change a rule or a number and its page in one commit**; `blood run --release realm.spec.main` writes the tables from the code.
- `notes/`: how one part works. Read the note of the part you change, and change it with the code.

## Work

One thing at a time: write it, `vein check`, one look at the running game, commit, push.

```sh
../vein/vein dev web                                   # the game in a browser, changed as you save
../vein/vein check realm                               # mistakes, in seconds
../vein/vein lint                                      # needless copies, unread names, dropped failures: none may be left
../vein/vein test app/tests --release -k "a pause"     # one test, by its words
blood test --release realm.show                        # the drawing's tests, in seconds
```

Run the tests that reach what you changed, once. The whole suite and the `_slow` tests are for a release.

## What must stay true

- **`rules/` has whole numbers only,** no clock, no screen, no chance that is not of the world's own seed: phone, web and server must come to the same world. `f32` is for `show/`.
- **A saved world is carried on, never thrown away.** A new saved field needs a default and `std.Json`; what changes shape goes through `app/saved.blood`.
- **The rules decide, the picture shows.** The app asks `rules` for a price, a health or a reason and does not work it out again.
- **Nothing is forecast.** The player is never told how a fight will go.
- **The world is solid.** No billboards, nothing solid drawn see-through.
- **The picture is kept in parts,** each under a stamp of what it is made from (`show/keeping.blood`). What a part newly depends on goes into its stamp.
- **60 pictures a second on a weak phone is the least.** Nothing in `draw` looks up a road or copies a list.
- Shaders are Blood (`scene/shader`, with `bgpu`); `vein shaders .` translates them. What one is given is declared once.

## Style

- `priv` for what one file uses, `pub` for what another package does. One name for one thing, in plain words.
- A doc comment says what a caller cannot see. A comment says why.
- Name the failures a `catch` expects, and say the cause of the rest.
- Every picture and sound is our own or free to use with its source named. Other games give ideas, never code or art.
- No Python. Tools are Blood, or Node in `art/`.
