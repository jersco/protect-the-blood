# Playing with friends

Up to ten friends share a realm. Each opens one link, says a name and has a town; the computer leads the towns nobody
has taken. The last king alive wins. It works; it runs on one computer of ours and is not on the open internet yet.

## How it works

```
app (iPhone, web)                         server
  app/         the screen                   host/    who is there, matches awake, SQLite
  room/        Play and Guest: one side     room/    Room: one match, its seats and its clock
  rules/       the same rules               rules/   the same rules
        ───────────── one web socket (line/) ─────────────
```

All of it is Blood, the server too: one program of 7 MB. `line/` is the port (files and web sockets) and knows
nothing of this game. A realm of your own is the same `Room` on your own device ([ARCHITECTURE.md](ARCHITECTURE.md)).

- **The server decides.** The app carries out an order at once so that nothing waits, sends it along, and takes the
  server's word when it comes. A match played over again from its orders is the same match, to the last figure.
- **Each player is sent only what they may know**: their own town whole, of others what can be seen from outside.
- **What is written down:** `realms.db` has the players, the matches with the moment each wants to be looked at, and who
  won. Each match has a file of its own, `match_01.db` and so on: the land, the world as it began and as it was last,
  every order, and what happened. The orders of all matches go into one journal
  every second, the worlds into their files every half minute. A thread of its own does it, so nobody who plays waits for
  a disk; after a fall of the server at most the last second is lost.
- **Pace.** In a fight the server looks ten times a second, otherwise when something is due. A match nobody is in is
  written down, let go of, and looked in on every hour.
- **Two tempos.** *For an evening*: a world day in 24 minutes while somebody plays, and the pace of life while nobody
  does. *For weeks*: a world day in six hours, always.
- **No accounts.** The server hands the app a secret key the first time and keeps only its hash. 
- **Several devices.** *Realm*, *Friends*, *Play on another device too* makes a link that works once, for ten minutes.
  Both play the same town at the same time; an order shows on the others about 20 thousandths of a second later.
- **While you are away** a steward defends the town but attacks nobody, part of each store is safe from plunder, and
  after heavy losses nobody may attack for six hours of the world.

Measured on a rented server with eight cores, everybody giving an order every two seconds: 1000 players in 100
realms use 58 % of one core and 300 MB, and an order is answered in 21 ms; with 2000 one core is full. Each player costs
6 KB a second.

## Trying it

```sh
vein build web
blood build --release realm.host.main -o realm-host
./realm-host --port 8500 --data realms --root build/web/realm
```

Then open `http://localhost:8500`, *Realm*, *Friends*. The server listens to this machine alone unless `--everywhere` is
said, and speaks no encryption: put something in front that does (Caddy, or Tailscale among your own devices). A backup
is a copy of the folder `realms`.

## What a cheat could do

The player's machine is theirs: assume they can send anything and read everything they are sent.

| They try | What stops it |
|---|---|
| Order what they cannot pay for, or in a place they may not | the server runs the same refusals the app shows |
| Give orders for another's town | the town is the seat's, whatever the message says |
| Send one order twice, or an old one late | each has a number, and none counts that is not higher than the last |
| Read the whole map and every army | they are not sent it |
| Foretell the dice | the server's dice have a seed that never leaves it |
| Change their clock | only the server's counts |
| Flood it | thirty orders a second, 64 KB a message |
| Say they won a fight they played by hand | not taken: with friends the king and the assassin go where they are sent |

## Still to come

Push messages when an army comes, walking the king or the assassin by hand in a shared realm.

## To decide

1. **Where does it run?** A small rented server costs about $5 a month and is enough for far more than a hundred players.
2. **How do friends get in?** The web link works on every phone. The iPhone app needs TestFlight.
