# Ball launchers

Three weapons that shove other players' rafts with real, physical balls: a Beach Ball
Launcher, a Dodgeball Launcher and a Bowling Ball Launcher. How they work inside, and the
measurements behind the numbers, are in [design.md](design.md).
Status: decided, not built. The numbers are a starting point.

Decided on 2026-12-26:

- **Balls do no damage**, to rafts or players. They only push.
- **Shoving pays**, by how far the raft moves.
- **Balls pass through players** and never knock them about.

## The rule this changes

Weapons never push rafts today. Proposed wording for `CLAUDE.md`, to change when this is built:

> **Weapons only affect rafts.** Shots and balls pass through players and never cost them
> health. Guns only damage raft parts, and never push or move them. Ball launchers only push
> rafts, and never damage them.

Its line on earning money also gets "shoving rafts".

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
| Ball mass | 3.4 | 4.3 | 29.3 |
| Speed, studs per second | 90 | 140 | 90 |
| Bounce | 0.9 | 0.8 | 0.05 |
| Cooldown, seconds | 0.35 | 0.5 | 1.5 |
| Mode | Auto | Semi | Semi |
| Loaded / spare | 8 / 24 | 6 / 18 | 3 / 9 |
| Drop at 60 studs | 2.2 | 1.8 | 6.5 |
| Drop at 100 studs | 6.1 | 5.0 | 18.2 |

Speed one clean hit gives a raft, in studs per second. The 218 column was measured, and the
others are scaled from it by weight. The 15 example rafts weigh 24 to 450, with a median of 168.

| Raft weight | Beach Ball | Dodgeball | Bowling Ball |
| ---: | ---: | ---: | ---: |
| 127 | 3.5 | 6.8 | 19.6 |
| 168 | 2.6 | 5.1 | 14.8 |
| 218 | 2.0 | 4.0 | 11.4 |
| 450 | 1.0 | 1.9 | 5.5 |

## Rules

1. Launchers are bought, sold, carried, reloaded and lost exactly like guns: Weapons tab, one of
   each, one round, full refund until building ends.
2. A ball is a real object. It arcs, bounces, floats or sinks, and pushes by hitting. Nothing
   scripts where it goes.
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

**$2 for each stud** another player's raft is moved, up to **$80 a round**.

1. Distance is a straight line across the water, from where the raft was when the ball hit to where
   it is 2 seconds after the last hit. Bobbing, tipping and spinning on the spot pay nothing.
2. More hits by the same player within those 2 seconds count as one long shove. If someone else hits it,
   the first player is paid up to there, and the rest is the second player's.
3. Shoves under 1 stud pay nothing, as rocking alone can move a raft that much.
4. The shooter's own raft pays nothing, and neither do pieces that have broken off a raft.
5. Pay shows up in what the player earned that round, like the rest.

Why these amounts:

- **It is worth about as much as shooting.** In the test, 8 dodgeballs moved a 218-weight raft 10
  studs, which is $20. All 24 would be about $60, the same as 400 damage with a gun.
- **It can't be farmed.** $80 is less than the cheapest launcher costs, so two friends pushing each
  other always lose money on it. A test should hold launcher prices to this.
- **Light rafts pay more**, since they move further. The limit keeps that in check.

## To decide

- **The amounts**, after a playtest.

## Done when

1. Each launcher pushes a raft with its owner standing on it, at 80% or more of the speeds above.
2. Four seconds of dodgeball hits move a 218-weight raft at least 8 studs.
3. Swimmers still can't shove a raft along: the reason for the water's drag.
4. 12 rafts and 40 balls hold 60 FPS on a PC, and stay playable on a phone.
5. No ball, or its effect on a raft, is left over in the next round.
6. A shove pays for the distance the raft really moved, to within a stud, and never past the limit.
7. No raft part or player loses health to a ball.
