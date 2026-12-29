# Protect the Blood

The words of the game and its code, each for one thing.

## The world

**World**: everything that is so in one realm at one second.
_Avoid_: state, game state

**Realm**: what players call a world and the season played in it.
_Avoid_: server, map

**Land**: the ground a world stands on, made from its seed and never changed; what has changed since is in the world's patches.
_Avoid_: map, terrain

**Tile**: one square of the land.
_Avoid_: cell

**Town**: a king's houses, people, stores and wall. Every town has a king.
_Avoid_: base, city, player

**Hall**: the first building of a town, where its king lives at the start.

**Lot**: the tiles a building stands on.
_Avoid_: footprint

**Shrine**: a place on the land that gives something to whoever holds it.

## People

**Villager**: somebody who gathers or builds, or waits at the fire for work.
_Avoid_: worker, citizen, peon

**Crew**: the villagers at work on one site.

**Company**: soldiers who stand and go together. In the code a `Group`.
_Avoid_: squad, unit

**Heroes**: a town's king and its assassin.

**Assassin**: the one who is sent by night. Never "blade" where a player can read it.

**Double**: somebody who looks like the king and dies in his place.

**Neighbour**: a town led by the computer.
_Avoid_: bot, AI, enemy (where a player can read it)

**Steward**: the computer in the town of a player who is away. A steward defends and never attacks.

**Caller**: somebody who comes to the gate and waits for an answer: a trader, a herald, a monk.
_Avoid_: event, visitor (in rules)

## Danger

**Lair**: where beasts or outlaws live, out on the land. Seen from near by it is a **den**.

**Horde**: those who come out of a lair on one night.

**Omen**: word in the afternoon of who will come at dusk.

**Battle**: a fight nobody sees, worked out in rounds by the rules from the same fixed blow numbers as a fight in sight.
_Avoid_: fight (for that)

**Afield**: a company or horde that is in the field, where its soldiers decide the fight man by man; while it is afield the rules do not walk it, fight with it, hack, shoot or rally for it, and the guard leaves it alone.
_Avoid_: active, in combat

**Duel**: a fight between single fighters, beat by beat, that can be played by hand.

**Truce**: hours in which nobody may attack a town that lost much while its ruler was away.

## A fight in sight

**Field**: all that is seen of the fights now going on, and of what they break.

**Bidding**: what a company is told to do in the field: hold, go, fight, storm or raze.
**Stance**: how far a company afield lets itself be drawn by a foe it was not sent against: stand, guard or chase.
**Feat**: a stronger blow earned by the act itself, never by luck: behind, charge, braced, ambush, head, fifth.
**Siege**: a wall that is stormed, as it is seen.
_Avoid_: assault (where a player can read it)

**Engine**: a ladder, a ram or a tower that is brought against a wall. It fights nobody.

**Parapet**: the walk on top of a wall, where soldiers can stand.

**Stair**: a flight of steps behind a wall. It, a gate or a watchtower is needed to get up on the parapet.

**Climb**: the way of a company up on a wall, along it or down again.

**Throe**: the last thing somebody does on their own feet who does not drop at once.

**Doom**: what a spell is about to do there, waiting for its time.

**Gauge**: the bar over a fighter, a house, a wall or a company that shows how much is left.
_Avoid_: health bar, HP (where a player can read it)

**Wreck**: a house or a section of wall that is broken or has fallen in.

**Heap**: what lies where a wreck fell.

**Practice ground**: the arena: small fights run without the game about them, to see how people move.

**News of the field**: what the field tells the rules in `Afield`: who fell and who felled them, where each company and horde stands, what walls and buildings took, and whether a company is still engaged. It is brought in as an order.
_Avoid_: report (that is the account of a fight kept for the player)

**Handover**: the moment a man passes between his map walk and the field. One owner of his place at a time; he goes over from exactly where he is drawn, with his pace, facing and pose, and every hand-over is seamless.
_Avoid_: switch, spawn, despawn

## Time and playing

**Order**: anything a town can be told to do. It is refused for a reason or carried out. The news of the field is one too (`Order.Field`), so a realm told again comes out the same.
_Avoid_: command, action

**Wall clock**: the time where the player is; the world has seconds of its own.

**Tempo**: how fast a world's seconds go by.

**Beat**: a twentieth of a second of a duel.

**Room**: one match with its seats and its clock, on the server or on one's own device.
_Avoid_: lobby, session

**Seat**: the place of one player in a room.

**Guest**: a player's side of the talk with a server.
_Avoid_: client

**Play**: a realm as a player has it before them, whoever keeps it.

## On the screen

**Card**: what lies at the foot of the screen, about one thing. There is one at a time.

**Sheet**: a page that lies over the land: Build, People, Realm, King, Rivals.
_Avoid_: modal

**Game menu**: the sheet that holds the game itself and not the realm: go on, settings, how to play, your games, back to the
start menu. The realm stands still while it is open. No other sheet is called a menu.

**Rivals**: the sheet about the other towns. A town in it that the computer leads is a neighbour.

**Look**: the shape a building was given out of the several there are for its kind.
