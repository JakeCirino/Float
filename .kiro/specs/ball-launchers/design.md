# Ball launchers design

How to build [requirements.md](requirements.md).

## What was measured

In a Studio playtest on 2026-12-26, with plain test balls and copies of the Moving Day raft
(weight 218) in open water. Balls flew level until they hit. They had the masses and speeds in the
stats table, but the beach ball was 4 studs wide and the dodgeball 1.6, which at that mass would sink. Nothing from it was kept.

**Who simulates the ball decides whether it pushes.** During a round, each raft is usually
simulated by a nearby player's machine, most often its owner's. Speed the raft gained:

| Raft on | Ball on | Beach Ball | Dodgeball | Bowling Ball |
| --- | --- | ---: | ---: | ---: |
| Server | Server | 2.0 | 4.0 | 11.4 |
| Player's machine | Server | 0.0 | 0.1 | 0.6 |
| Player's machine | Same machine, from 0.1 s after launch | 1.3 | 2.5 | 11.2 |
| Player's machine | Same machine, from 0.2 s after launch | 1.1 | 2.2 | 4.6 |

- So a ball has to be handed to the machine that simulates its target before it lands.
- Rows 2 to 4 are one shot each, seen from the server on a raft rocking in the waves, so they are rough.
- Handing over in the same frame as the launch didn't work: those balls never hit.

**Water drag eats the shove.** Studs moved in 6 seconds, from 4 seconds of shooting, with the
server simulating. Beach balls hit less than half the time, the others always:

| `DriftDrag` | Beach Ball (11 shots) | Dodgeball (8) | Bowling Ball (3) |
| --- | ---: | ---: | ---: |
| 5, as now | 2.8 | 3.9 | 1.7 |
| 0.3 | 5.4 | 10.3 | 8.6 |

The engine's own water drag is on top of that, so lowering ours further gains little.

## A ball's life

1. The player's machine sends `Shoot`, as for guns. `GunState` counts ammo and reloads.
2. The server checks it as it checks a bullet, then makes the ball in front of the shooter's eye.
   If something is in the way there, the ball starts just short of it.
3. It gets one impulse: speed × mass. A `VectorForce` carries most of its weight, or Roblox's strong
   gravity would drop a 90-speed ball 44 studs over 60. It turns off at the first hit.
4. After 0.1 seconds, the server works out which raft the ball will reach first and gives the ball
   that raft's network owner. It checks again every 0.1 seconds until the ball hits, as a raft's
   owner can change.
5. On `Touched`, the server marks the raft as shoved and starts measuring how far it goes.
6. Afterwards the ball stays with that raft's machine, so its weight on deck counts.

**Close shots are the open problem.** In 0.1 seconds a ball goes 9 to 14 studs, so point-blank
shots land before the handover. Solve this first. To try, in order: launch the ball already owned
by the target's machine and have that machine apply the impulse, or send that machine the push for
those shots only.

## Paying for shoves

The server keeps one open shove for each raft: who did it, where the raft's center of mass was, and when
it ends. That is `ShovedSeconds` after the last hit, or sooner if the round ends.

- A hit by the same player moves the end back. A hit by someone else pays out and starts a new shove.
- Paying out is the flat distance moved × `Money.PerStud`, through `Wallet.earn`, less whatever is over
  `Money.MaxShovePay` for that player this round.
- **Losing a part** moves the center of mass without moving the raft. So when a part of a shoved raft is
  destroyed, the shove pays out from just before and starts again from the new center.
- Only the heaviest assembly of a raft counts, so loose pieces don't pay.
- The distance and limit rules go in `MoneyRules.luau`, so Lune can test them.

## Changes

| File | Change |
| --- | --- |
| `Config.luau` | Three entries in `Guns`, with an optional `ball`: `mesh`, `size`, `density`, `bounce`, `speed`, `lift` (share of its weight carried). Plus `Balls`: `Seconds = 8`, `Max = 40`, `ShovedSeconds = 2`, `ShovedDrag = 0.3`. In `Money`: `PerStud = 2`, `MaxShovePay = 80` |
| `Balls.luau` (new, server) | Launches, hands over, limits and removes balls |
| `Shoves.luau` (new, server) | Measures shoves and pays for them |
| `MoneyRules.luau` | What a shove pays |
| `RaftDamage.luau` | Tells `Shoves` before a part is destroyed |
| `Guns.luau` | `shoot` calls `Balls` when the gun has a `ball`, instead of casting rays |
| `WaveMotion.luau` | Uses `ShovedDrag` while the raft's `ShovedUntil` attribute is ahead of the server's time |
| `Rounds.luau` | Pays out open shoves when the flood ends, and clears balls in `cleanUp` |
| `GunController.luau`, `GunEffects.luau` | No tracer or casing for launchers. A thump where the ball hits |
| `WeaponShop.luau` | Describes a launcher by its push instead of its damage |
| `tests/guns.luau` | The two price rules skip launchers, which aren't bought for damage. New checks for `ball` |
| `tests/money.luau` | Every launcher costs more than `MaxShovePay` |
| `CLAUDE.md`, [weapon-shop](../weapon-shop/requirements.md) | The new rule, and the new way to earn |

- **Being in `Guns`** gives launchers the shop, hotbar, ammo and reloads for free.
- **Players:** a collision group `Balls` that doesn't collide with `Characters`, which every
  character's parts join when they load.
- **Balls in the water** use engine buoyancy only. They have no `PartId`, so waves don't lift them.

## Cheating

- The server decides launch, ammo and pay. It takes a hit only if the ball is near the raft.
- A raft's machine could move its own raft to earn a friend money. `MaxShovePay` limits that to $80,
  less than the launcher cost.
- A raft's machine could ignore pushes. It can already do that to waves and drag, since it simulates
  the raft. Server Authority would close this for the whole game, but is a project of its own.

## Models

Each launcher needs what a gun has: a rig, a Tool, and Fire, Reload and Equip clips, made the way
[gun-models](../gun-models/design.md) says.

**One model for all three**, `BallLauncher`, modeled on 2026-12-26 after a picture Jake picked: a
scrapyard cannon with a wide tiled barrel, a ribbed drum, twin gas canisters and a control box with
loose wires. Its sizes, pieces and notes are in gun-models.

- **Fire:** the plunger jumps forward and the barrel kicks back.
- **Reload:** the pair of canisters lifts out of the top and a new pair goes in.
- **Balls:** the beach ball is the raft part's mesh. Dodgeball and bowling ball are new, and not modeled yet.
- **Balls are wider than the barrel.** They are 2 to 3 studs and the bore is 0.9, so they have to appear
  at full size in front of the mouth.

**Telling them apart:** each has a picture of its ball on the slanted back of the control box, which faces
the player. It is a thin part with a `Decal`, welded to `Body`, so all three share the same meshes.

- Images: `BeachBall`, `Dodgeball` and `BowlingBall` in `assets/guns/labels`. Edit the `.svg`, then
  `rsvg-convert -w 512 <name>.svg -o <name>.png`. Uploaded as images `113764033327369` (beach ball),
  `80426898298991` (dodgeball) and `132766133406233` (bowling ball).
- Where it goes: `label` in `BallLauncher.json`, relative to `Handle`. The part's Front face is at
  `CFrame.lookAt(position, position + normal, up)`, and `size` studs wide. `GunRig.luau` and
  `Install.luau` don't make it yet.
- Other players can hardly see it. They can tell by the balls.

Uploads are permanent, so they need approval first.

## Order

1. **Pushing**, with stand-in launchers made of plain parts: `Balls`, the handover, close shots and
   the drag. Tested with two players.
2. **Playtest and tune.** If shoving isn't fun, only the launcher has been modeled.
3. **The two balls, clips and sounds**, then their uploads. The launcher is modeled and uploaded.

## Not tested yet

- Two real players, with the lag between them
- Whether a hit throws the player off the deck, and how much weight on deck a raft can take
- Many balls and rafts at once
