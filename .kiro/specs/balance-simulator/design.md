# Balance simulator

Plays the game with bots, without Roblox, to see what its numbers do: what a round pays, what each
weapon earns, what parts and armor are worth, and whether spending on the raft or on weapons wins.
Status: built on 2026-12-28, in `balance/`.

## Using it

```sh
lune run balance                                  # every report, about 20 seconds
lune run balance guns                             # one: income guns parts armor rounds economy
lune run balance guns --set Money.PerHealth=0.1   # before → after, without changing Config
lune run tests/balance                            # after changing the simulator
```

- `--set` takes any number in `Config.luau`, such as `Guns.AK47.price`, `RaftParts.DockFloat.health`
  or `Round.FloodSeconds`, and any in `Assumptions.luau`, as `Assume.Skills.Low.aim`. Repeat it for more.
- `--rounds` (300), `--players` (12) and `--money` (800) change what is played.
- Before and after play the same random rounds, so most of the difference is the change. Differences of
  a few points in who survives are still luck.
- Lines that start with `LOOK` are what stands out from the rest. They aren't errors.

| Report | Answers |
| --- | --- |
| `income` | What playing, surviving and winning pay, and how much of all income that is |
| `guns` | What each weapon earns in a round, and how much of its price that is |
| `parts` | What each part costs for its lift and health, with the floats that heavy ones need |
| `armor` | How many seconds a wall of each part keeps a raft up under fire, per $100 |
| `rounds` | Who survives and who earns, by how they split their money |
| `economy` | How much money players have after 15 rounds |

## What is real and what isn't

| | From |
| --- | --- |
| Prices, health, pay, ammo, reloads, spread, build rules | The game's own `src/shared`, so it is always current |
| How the server applies them | Copied by hand into `Match.luau`. Change it along with `Guns`, `Shoves`, `RaftDamage` or `Rounds` |
| Rooms, walls and rafts | Copied from the place into `Place.luau` |
| How rafts float, lean and capsize | Worked out in `Raft.luau`, and checked in Studio |
| How far shoves go | One number, `ShovePower`, fitted to the magazines measured for the [ball launchers](../ball-launchers/design.md#what-a-magazine-pays) |
| **How people play** | **Guesses**, all in `Assumptions.luau`: aim, how much they shoot, how fast they build |

Checked in Studio on 2026-12-28:

- **Floating:** all 15 example rafts, with nobody on them, rest within 0.1 studs of where the simulator
  puts them, and lean within about 3 degrees.
- **Losing parts:** 73 more states, taking floats away one at a time. It gets the capsizing right, such as
  Game Night turning over after losing one Dock Float: 2.24 studs under, against 2.32 measured. Two were off:
  Last Resort after its first loss, by 0.3 studs, and what is left of Cargo Cult without its container, by 0.8.
- **Launchers:** a magazine makes $42, $41 and $52, against $40, $34 and $56 measured, for the Beach Ball,
  Dodgeball and Bowling Ball.

Left out: rafts bumping into each other, balls resting on decks, waves, and players who walk around, block
shots or work together. Bots choose from 13 rafts, so they never build something cleverer.

**To make it better,** measure real players in a playtest: the share of shots that hit, and how many parts
they place in 20 seconds. Then set `Skills` to match.

## First results

On 2026-12-28, with 12 players and $800 each. "Holds" is whether it is still so when everyone aims twice as
badly and shoots less.

| Result | Holds |
| --- | --- |
| About 90% of income is passive: $634 of $695 a round | Yes |
| The M1911 and Glock earn back about their whole price ($64 of $60, $65 of $75). The middle weapon earns back 54% | Yes, 89% and 75% against 45% |
| The Bowling Ball Launcher (24%) and Minigun (31%) earn back the least | Yes |
| Someone who buys no weapons ends a round $52 up. Everyone else ends it $56 to $73 down | Yes |
| No way to split the money runs away with it. Mostly raft survives the most (30%), mostly weapons the least (17%) | Yes, but all survive more |
| Only 23% of rounds with 12 players have a last one alive. A flood of 90 seconds makes it about 60% | No: 5% to 34%, by how people play |
| The Toilet is the cheapest health in the shop, at 6 a dollar. The middle for armor is 5 | From the config |
| The Pool Float costs half of what the price formula says: $12, not $27 | From the config |
| Sandbags and Steel I-Beams hardly help as walls. They are low, and weigh the raft down | Not tried |
