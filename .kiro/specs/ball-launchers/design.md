# Ball launchers design

How [requirements.md](requirements.md) is built.

## A ball's life

Decided on 2026-12-26: balls are plain Roblox physics parts. Nothing steers them or cancels gravity. An earlier version did all three, and showed a stand-in ball. It was erratic.

1. The player's machine sends `Shoot`, as for guns. `GunState` counts ammo and reloads.
2. The server checks it as it checks a bullet, then makes the ball in front of the shooter's eye.
   If something is in the way there, the ball starts just short of it.
3. It gets its velocity, and the shooter's machine is made its owner. Both happen once, at launch, and the
   engine does the rest.
4. On `Touched`, the server marks the raft as shoved, and pays if the ball hasn't yet. Each ball
   counts once per raft, and not after 0.5 seconds below 15 studs per second.
5. It is removed after `Seconds`, when there are more than `Max`, or when the round ends.

**The drag drops on the raft's machine at once.** Otherwise a raft loses most of a shove before word from the
server gets there. So `BallController` sets `ShovedUntil` on its own copy when it sees the hit, and the
server sets it for everyone.

**They fly in an arc.** At 100 to 120 studs per second under full gravity, they reach 51 to 73 studs. Jake
found 200 to 220 far too fast.

## What was measured

In the test pool on 2026-12-26, one player, no added lag, with lighter dodgeballs at 220 studs per second. Two shots at each raft, with the
speed each gave it:

| Raft, distance | Simulated by | Default | Shooter set as owner once, at launch |
| --- | --- | ---: | ---: |
| Bathroom Break, 25 to 33 | Player | 6.4, 8.6 | 12.1, 12.6 |
| Dumpster Fire, 63 to 68 | Player | 2.5, 2.2 | 4.1, 4.0 |
| Moving Day, 83 to 85 | Player | 2.0, 0.4 | 0.3, 0.4 |

This is why the shooter is made the owner:

- **By default balls stutter.** The engine moves each one between the server and the player's machine. It
  hangs for 0.07 to 0.19 seconds a shot, then jumps. Two earlier shots at Bathroom Break hardly moved it.
- **With the shooter as owner they fly smoothly**, and pushed the two nearer rafts about 1.5 to 2 times as fast.
- **Moving Day hardly moved** in most shots either way, though the balls touched it. The cause isn't known.

### What a magazine pays

In the test pool on 2026-12-28: one player, 25 studs away, on 36 magazines aimed at the middle of the raft. The
average of the magazines, when shoves paid $0.04 × weight × studs. They don't anymore, but the simulator's
`ShovePower` is still fitted to this. Some of the balls missed.

| Raft, weight | Magazines of each | Beach Ball | Dodgeball | Bowling Ball |
| --- | ---: | ---: | ---: | ---: |
| Spa Day, 118 | 2 | $35 | $23 | $42 |
| Dumpster Fire, 168 | 3 | $29 | $36 | $36 |
| Out of Office, 218 | 2 | $37 | $17 | $50 |
| Main Stage, 298 | 2 | $47 | $33 | $60 |
| Cargo Cult, 427 | 2 | $53 | $47 | $93 |
| Dock Fortress, 450 | 1 | $50 | $60 | $80 |

Rafts moved 3 to 10 studs a magazine. That is about a quarter of what the push of a clean hit and `ShovedDrag`
come to on paper.

## Paying for shoves

`Balls.luau` calls `Shoves.pay` when a ball touches a raft, until it has paid once. The amount is the launcher's
`pay` in `Config.luau`, through `Wallet.earn`.

- **A ball touches rafts many times.** In Studio on 2026-12-28, 17 balls that hit made 81 collisions, and 6 of them
  hit two rafts or more. They paid 17 times. `Ball.paid` is what holds that.
- **The server sees the ball late.** When it hears of a hit, its own copy of the ball was up to 25 studs
  short of the raft, without added lag. The check allows 0.5 seconds of flight for that. It was 12 studs, and
  many real hits neither paid nor made the raft slide.
- Only the heaviest assembly of a raft counts, so loose pieces don't pay.

## Changes

| File | Change |
| --- | --- |
| `Config.luau` | Three entries in `Guns`, with an optional `ball`: `mesh`, `size`, `density`, `bounce`, `speed`. Plus `Balls`: `Seconds = 8`, `Max = 40`, `ShovedSeconds = 2`, `ShovedDrag = 0.3`. Also `pay` for each launcher |
| `Balls.luau` (new, server) | Makes, launches, limits and removes balls |
| `Shoves.luau` (new, server) | Lets rafts that were hit slide, and pays for it |
| `BallController.luau` (new, client) | Lowers the drag at once, and plays the thump |
| `Remotes.model.json` | `BallHit` to everyone for the thump |
| `MoneyRules.luau` | The most a launcher can earn, for the test |
| `GunRules.luau` | A ball's mass, and how hard it pushes a raft of some weight |
| `Main.server.luau` | Starts `Balls` |
| `Guns.luau` | `shoot` calls `Balls` when the gun has a `ball`, instead of casting rays |
| `WaveMotion.luau` | Uses `ShovedDrag` while the raft's `ShovedUntil` attribute is ahead of the server's time |
| `Rounds.luau` | Clears balls in `cleanUp` |
| `GunController.luau` | No casing for launchers. They get no tracer, as they send `ShotFired` without any hits. The thump is the `Impact` effect of bullets |
| `WeaponShop.luau` | Describes a launcher by its push instead of its damage |
| `tests/guns.luau` | The two price rules skip launchers, which aren't bought for damage. New checks for `ball` |
| `tests/money.luau` | Every launcher costs more than it can earn |
| `CLAUDE.md`, [weapon-shop](../weapon-shop/requirements.md) | The new rule, and the new way to earn |

- **Being in `Guns`** gives launchers the shop, hotbar, ammo and reloads for free.
- **Players:** a collision group `Balls` that doesn't collide with `Characters`, which every
  character's parts join when they load. `Balls.luau` registers both when the server starts.
- **Balls in the water** use engine buoyancy only. They have no `PartId`, so waves don't lift them.

## Cheating

- The server decides launch, ammo and pay, but a player's machine can simulate the ball. It takes a hit only if the ball
  is within 0.5 seconds of flight of the part, and pays once for each ball, so ammo limits what cheating can earn.
- A raft's machine could ignore pushes. It can already do that to waves and drag, since it simulates
  the raft. Server Authority would close this for the whole game, but is a project of its own.

## Models

Each launcher needs what a gun has: a rig, a Tool, and Fire, Reload and Equip clips, made the way
[gun-models](../gun-models/design.md) says.

**One model for all three**, `BallLauncher`, modeled on 2026-12-26 after a picture Jake picked: a
scrapyard cannon with a wide tiled barrel, a ribbed drum, twin gas canisters and a control box with
loose wires. Its sizes, pieces and notes are in gun-models.

- **Fire:** the plunger jumps forward, the barrel kicks back, and the whole launcher bucks after it. A puff of
  air, `ReplicatedStorage.GunEffects.Puff`, comes out with the ball.
- **Reload:** the pair of canisters lifts out of the top and a new pair goes in.
- **Balls:** the beach ball is the raft part's mesh. `Dodgeball` and
  `BowlingBall` are new, and were modeled and uploaded on 2026-12-26. Their IDs are in gun-models.
- **Balls are wider than the barrel**: 2 to 3 studs, and the bore is 0.9. They start in front of the eye at full size.

**Telling them apart:** each has a picture of its ball on the slanted back of the control box, which faces
the player. It is a thin part with a `Decal`, welded to `Body`, so all three share the same meshes.

- Images: `BeachBall`, `Dodgeball` and `BowlingBall` in `assets/guns/labels`. Edit the `.svg`, then
  `rsvg-convert -w 512 <name>.svg -o <name>.png`. Uploaded as images `113764033327369` (beach ball),
  `80426898298991` (dodgeball) and `132766133406233` (bowling ball).
- Where it goes: `label` in `BallLauncher.json`, relative to `Handle`. The part's Front face is at
  `CFrame.lookAt(position, position + normal, up)`, and `size` studs wide. `GunRig.luau`
  makes it.
- Other players can hardly see it. They can tell by the balls.

Uploads are permanent, so they need approval first.

## Order

1. **Pushing:** `Balls` and the drag. The code is written.
2. **Playtest with two players, and tune.** Not done.
3. **Clips and sounds**, then their uploads. The launcher and the two balls are modeled and uploaded.

## Not tested yet

`tests/guns.luau` and `tests/money.luau` check the stats and the pay rules. Still open, along with "Done when":

- Two real players: shoving a raft another machine simulates, and the lag between them
- That a shove pays what it should
- Balls going through players, and none left after a round or when players leave
- Whether a hit throws the player off the deck, and how much weight on deck a raft can take
- Many balls and rafts at once
