# Ball launchers

Three weapons that shove other players' rafts with real, physical balls: a Beach Ball
Launcher, a Dodgeball Launcher and a Bowling Ball Launcher. How they work inside, and the
measurements behind the numbers, are in [design.md](design.md).
Status: the game code is built, but only playtested alone. The numbers are a starting point. What to
check is in [design.md](design.md#not-tested-yet).

Decided on 2026-12-26:

- **Balls do no damage**, to rafts or players. They only push.
- **Shoving pays**, by how far the raft moves.
- **Balls pass through players** and never knock them about.

Decided on 2026-12-28:

- **Shoving pays by weight as well as distance**, and about as much as damaging rafts does.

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

**$0.04 × the raft's weight × the studs it moved**, for other players' rafts. So moving a raft of 168 by 5
studs pays $34. Each launcher can earn up to **90% of its price** a round: $81, $153 and $270.

1. Distance is a straight line across the water, from where the raft was when the ball hit to where
   it is 2 seconds after the last hit. Bobbing, tipping and spinning on the spot pay nothing.
2. More hits by the same player within those 2 seconds count as one long shove. If someone else hits it,
   the first player is paid up to there, and the rest is the second player's. That includes the
   raft's owner, who gets nothing for it. Switching launchers also starts a new shove.
3. Shoves under 1 stud pay nothing, as rocking alone can move a raft that much.
4. The shooter's own raft pays nothing, and neither do pieces that have broken off a raft.
5. Each ball counts once per raft, and not once it has slowed down. Otherwise a ball rolling on a
   deck, or floating into a raft, would keep a shove going.
6. Pay shows up in what the player earned that round, like the rest.

Why these amounts:

- **It is worth about as much as shooting.** This is what one magazine pays, on average over six rafts
  of 118 to 450 ([measured](design.md#what-a-magazine-pays)), next to what guns of about that price make in
  the same time if every bullet hits:

  | Launcher | One magazine | Guns |
  | --- | ---: | ---: |
  | Beach Ball | $40 | $29 |
  | Dodgeball | $34 | $37 |
  | Bowling Ball | $56 | $67 |

- **It can't be farmed.** A launcher always earns less than it costs, so two friends pushing each
  other lose money on it. A test holds the limit to this.
- **Dearer launchers can earn more**, as with guns. One limit for all of them held the Bowling Ball Launcher
  to what the cheapest one can make.
- **Any raft is worth shoving.** Light rafts move further and heavy ones weigh more. Heavy ones still pay
  about twice as much, as the water slows them less.

## To decide

- **The amounts**, after a playtest.

## Done when

1. Each launcher pushes a raft with its owner standing on it, at 80% or more of the speeds above.
2. Four seconds of dodgeball hits move a 218-weight raft at least 8 studs.
3. Swimmers still can't shove a raft along: the reason for the water's drag.
4. 12 rafts and 40 balls hold 60 FPS on a PC, and stay playable on a phone.
5. No ball, or its effect on a raft, is left over in the next round.
6. A shove pays for the raft's weight and the distance it really moved, to within a stud, and never past the
   launcher's limit.
7. No raft part or player loses health to a ball.
