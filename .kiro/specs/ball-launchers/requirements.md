# Ball launchers

Three weapons that shove other players' rafts with real, physical balls: a Beach Ball
Launcher, a Dodgeball Launcher and a Bowling Ball Launcher. How they work inside, and the
measurements behind the numbers, are in [design.md](design.md).
Status: the game code is built, but only playtested alone. The numbers are a starting point. What to
check is in [design.md](design.md#not-tested-yet).

Decided on 2026-12-26:

- **Balls do no damage**, to rafts or players. They only push.
- **Shoving pays.** How was changed on 2026-12-28.
- **Balls pass through players** and never knock them about.

Decided on 2026-12-28:

- **Shoving pays a flat amount for each ball that hits**, with no limit on earning. This replaces pay by
  weight and distance.

## The rule this changed

Weapons never pushed rafts before this. The rule in `CLAUDE.md` is now:

> **Weapons only affect rafts.** Shots and balls pass through players and never cost them
> health. Guns only damage raft parts, and never push or move them. Ball launchers only push
> rafts, and never damage them.

Its line on earning money also has "shoving rafts".

## What each one is for

| Launcher | Point of it | Weakness |
| --- | --- | --- |
| Beach Ball | Cheap and fast. Rocks light rafts and spoils their aim | Barely moves a heavy raft |
| Dodgeball | The accurate one. Steady hits drive a raft where you want it | Each hit is modest |
| Bowling Ball | One hit throws a raft sideways. Balls that land on deck stay there and weigh it down | Slow, drops a lot, 12 balls in all |

Pushing matters because it tips players into the water, spoils their aim, and drives rafts into
each other. A gun is still the way to take a raft apart.

## Stats

| | Beach Ball | Dodgeball | Bowling Ball |
| --- | ---: | ---: | ---: |
| Price | $90 | $170 | $300 |
| Ball width, studs | 3 | 2.2 | 2 |
| Ball mass | 4.2 | 5.1 | 26.0 |
| Speed, studs per second | 110 | 120 | 100 |
| Bounce | 0.9 | 0.8 | 0.05 |
| Cooldown, seconds | 0.35 | 0.5 | 1.5 |
| Mode | Auto | Semi | Semi |
| Loaded / spare | 8 / 24 | 6 / 18 | 3 / 9 |
| Drop at 60 studs | 29 | 25 | 35 |
| Farthest level shot | 62 | 73 | 51 |

Speed one clean hit gives a raft, in studs per second. These are
calculated, not measured.

| Raft weight | Beach Ball | Dodgeball | Bowling Ball |
| ---: | ---: | ---: | ---: |
| 127 | 5.5 | 7.0 | 19.1 |
| 168 | 4.2 | 5.3 | 15.1 |
| 218 | 3.3 | 4.1 | 12.0 |
| 450 | 1.6 | 2.0 | 6.1 |

## Rules

1. Launchers are bought, sold, carried, reloaded and lost exactly like guns: Weapons tab, one of
   each, one round, full refund until building ends.
2. A ball is a real object. It arcs, bounces, floats or sinks, and pushes by hitting. Nothing
   scripts where it goes: it is a plain Roblox physics part that gets one push at launch.
3. Balls pass through players, but hit every raft, the room walls and each other. A ball also
   bounces off the shooter's own raft, so they have to shoot over their own walls.
4. Where a ball hits matters: high on a raft tips it, off center spins it.
5. A raft that was just hit slides more easily for 2 seconds. Without this the water stops even a
   bowling ball's shove within 2 studs.
6. Beach balls and dodgeballs float. Bowling balls sink, unless they land on a deck.
7. Balls vanish after 8 seconds, and all of them when the round ends. At most 40 exist at once,
   and the oldest goes first.
8. They work with mouse, gamepad and touch, on the guns' controls.

## Earning

**Each ball that hits another player's raft pays a flat amount**, at once:

| Launcher | A ball | Balls in a round | If every one hits | Price |
| --- | ---: | ---: | ---: | ---: |
| Beach Ball | $2 | 32 | $64 | $90 |
| Dodgeball | $6 | 24 | $144 | $170 |
| Bowling Ball | $24 | 12 | $288 | $300 |

1. **A ball pays once**, for the first raft it hits that pays. It can bounce, roll or hit other rafts as much as it
   likes after that.
2. The raft's weight and how far it moves don't matter.
3. The shooter's own raft pays nothing, and neither do pieces that have broken off a raft. A ball that
   hits one of those first can still pay for another raft.
4. A ball that has slowed down pays nothing, or one floating into a raft would.
5. Pay shows up in what the player earned that round, like the rest.

Why it works like this:

- **There is no limit on earning.** Until 2026-12-28 pay was by weight and distance, and it had to
  stop at 90% of the launcher's price. Players saw their pay stop for no reason.
- **Ammo keeps it from being farmed.** Even if every ball hits, a launcher pays less than it costs, so two friends
  pushing each other lose money on it. `tests/money.luau` holds every price, pay and ammo count to this.
- **It pays about as well as guns.** The [simulator](../balance-simulator/design.md) has the launchers earn back 43%, 51%
  and 43% of their price in a round, against 50% for the middle weapon.

## To decide

- **The amounts**, after a playtest.

## Done when

1. Each launcher pushes a raft with its owner standing on it, at 80% or more of the speeds above.
2. Four seconds of dodgeball hits move a 218-weight raft at least 8 studs.
3. Swimmers still can't shove a raft along: the reason for the water's drag.
4. 12 rafts and 40 balls hold 60 FPS on a PC, and stay playable on a phone.
5. No ball, or its effect on a raft, is left over in the next round.
6. Every ball that hits another player's raft pays once, however often it touches rafts.
7. No raft part or player loses health to a ball.
