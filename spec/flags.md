# Flags, stances and what a company is at

In the code: `rules/army/flags.blood` (stances, states, flags to walk by), `rules/army/guard.blood` (going for a foe and coming back), `rules/town/orders.blood` (flags of the barracks), `show/war/drill.blood` (the same in a fight one sees).

**The one idea:** where a company belongs, its *post*, is kept apart from whom it is after. A foe draws it out, its leash calls it back.

## Three stances

<!-- table stances -->

| Stance | Goes for a foe from | Follows it from its place for | What that is like |
|---|---|---|---|
| Hold | never | not a step | They stand where they are, and strike and shoot whoever comes within reach |
| Defend (everybody at first) | 7 tiles | 6 tiles | They meet whoever comes near, and go back to their place |
| Hunt | 15 tiles | 20 tiles | They go after everybody they see |

<!-- end -->

- A stance belongs to a company and stays with it until another is given: choose soldiers, *More*, then Hold, Defend or Hunt.
- Nobody goes by themselves for a foe they would lose to. That holds for Hunt too.
- Near the town the town's guard sends whoever is free, up to its own bounds ([fighting.md](fighting.md)). Companies told to hold are left out.

## What a company is at

One of these at a time (`CompanyState`):

| It is at | Begins when | Ends when | Then |
|---|---|---|---|
| Idle | It has come to its place | It is sent, given flags, or a foe comes near enough | March, Patrol or Combat |
| March | It is sent somewhere, or made with a flag set for its kind | It is there | Idle, or March to the next flag |
| Patrol | Two flags or more are set to walk between | Another order comes, or the last man falls | whatever the order says |
| Combat | A foe is within the stance's sight, or strikes them | The foe is dead or gone, or the leash is at its end | Return |
| Return | The fight is over | It is back at its place | Idle; with flags left it goes on to the next one instead |

Whoever is sent sets out from where he stands. He joins the column ahead of him, at a brisk or an easy step, and the ranks form on the way. Nobody goes back first, and a company that is turned round turns where it is. Engines alone keep to the road in single file, for they need room to turn.

In a fight that is seen, each company then goes through steps of its own: March, Ready, Advance, Melee, Reform, Withdraw, Broken ([fighting.md](fighting.md)).

## The banner of a company

In the code: `show/war/banners.blood`. A flag marks a place, never a man: soldiers are told by their coats, whoever is chosen by the ring and the bar.

| The company | Its banner |
|---|---|
| Stands at its post, on the ground or on a wall | Is planted beside it. A tap on it chooses the company |
| Is sent off, or a fight draws it in | Is taken down |
| Marches, fights, patrols | There is none |
| Has come to its place and stands there | Is driven into the ground there |
| Stands hidden in woods | Stands over the crowns, for its own king only |

## Three kinds of flag

| Flag | Whose | Set by | Goes when | After a fight on the way |
|---|---|---|---|---|
| Rally | A barracks, one for each kind of soldier | Choose the building, choose the kind, tap the ground | It is set anew, taken back, or can no longer be reached | The new soldiers go on to it |
| Patrol | A company | *Patrol*, then tap the places; the first one is where they stand | Another order comes, or nobody is left | They go on to the flag they were bound for |
| Stop | A company | Shift and click, or *More*, *Stops*, then tap the places | They have come to it | They go on to the next one |

- Flags are seen only while their owner is chosen.
- A plain order to go somewhere takes all patrol flags and stops away.

<!-- table flags -->

| Rule | Number | In the code |
|---|---|---|
| Flags one company keeps in mind | 8 | `MOST_MARKS` |
| A flag set where nobody can stand slips to the nearest free tile, at most | 3 tiles | `MARK_SLIPS` |
| A foe they had to let go of is let be for | 3.00 s | `LETS_BE` |

<!-- end -->

## Special cases

| What happens | What they do |
|---|---|
| The foe runs beyond the leash | They let go, turn back, and let this one foe be for a while. Another foe is taken up at once |
| The foe comes back while they return | He is let be until that time is over, unless he strikes them |
| They are drawn off a patrol | The leash is measured from where they left the line, not from the last flag |
| Several companies get one flag | They stand beside each other there, as in their lines |
| A flag is set on water, a wall or a house | It slips to the nearest free tile |
| They are sent somewhere by a plain order | They go there and are not drawn into fights by themselves on the way, so that one can also pull them out |

## Where this is not the draft, and why

| The draft | Here | Why |
|---|---|---|
| Every man has his own post and leash | The company has them, its men keep their places in it | Men do not trickle out of the line one by one |
| Places round a flag: 5 abreast, 1.2 apart | The company's own ranks and distances | Pikes, riders and engines need different room |
| Return to the point on the patrol line, then on | Straight on to the next flag | No steps back for nothing |
| A stop is reached within 1.5 tiles | On its tile | The company is counted by tile; its men spread around it |
