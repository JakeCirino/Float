# Harpoon gun

A weapon that sticks in another player's raft and yanks it toward the shooter.
Status: in the game since 2026-12-28, and playtested alone. What is left to check is in
[Not tested yet](#not-tested-yet). The model is in [gun-models](../gun-models/design.md).

Decided on 2026-12-28:

- **The pull drags the whole raft** by the part the harpoon is in. It does no damage, and the part
  stays on.
- **Press to shoot, press again to pull.** The line stays on by itself in between.

## Rules

1. It is bought, sold, carried and lost like any gun: $200, one of each, one round.
2. The first shot sends the harpoon out on a 90 stud line. It sticks in the first part of someone
   else's raft that it hits. Anything else, the shooter's own raft included, and it comes back.
3. The next shot pulls for 1 second, toward where the shooter is at that moment. Then the next
   harpoon is loaded, which takes 2.4 seconds. There are 10 in all.
4. The pull has the same force on every raft that weighs 100 or more, so lighter ones come further. Below
   that, `limit` weakens it to match the weight, so they are pulled like a raft of 100 and not flung. As it
   pulls at the spot that was hit, a raft hit off center also turns.
5. The harpoon comes loose after 8 seconds without a pull, if the part is destroyed, if the raft gets
   more than 15% past the line's length, or if the shooter puts the gun away or dies.
6. A pull ends early 6 studs from the shooter, so it doesn't drag a raft past them.
7. Every pull of another player's raft pays $18 at once, whatever the raft weighs and however far it comes, as with the
   [ball launchers](../ball-launchers/requirements.md#earning). Sticking pays nothing, and neither do
   pieces that broke off. There is no limit: all 10 come to $180, less than the gun costs. The simulator has it
   earn back 45% of its price in a round.
8. While it is stuck, the ammo count says "Shoot again to pull", and the touch button "Pull".

## How it works

- **The server decides everything.** `Harpoons.luau` moves each flying harpoon along its path every frame
  and checks what it hits. Clients only ask to shoot and to pull.
- **The pull is a `LineForce`** from an attachment on the part to one on the terrain. The engine applies it
  on whichever machine simulates the raft. Tied to the shooter instead, the engine would treat the two as one
  mechanism.
- **The raft slides more easily** for 2 seconds after a pull starts, and `Shoves.luau` pays
  for it, both as after a ball's hit.
- **`GunState.luau`** has `out` while the harpoon is away, which holds up the reload until `pull` or
  `recover`.
- **`HarpoonController.luau`** draws harpoons and lines on every machine, from `HarpoonMoved`: `Shot`, `Stuck`,
  `Pulled` and `Gone`. The shooter's own leaves at once, without waiting for the server.
- **In the place:** `ReplicatedStorage.GunEffects.Harpoon` is what flies, and `HarpoonLine` is the line.
- **Clips:** Fire 0.35, Pull 1, Reload 2.4 and Equip 0.7. In Reload the hand puts the harpoon in the
  muzzle and winds it in with the crank. The game hides `Harpoon` and `Line` while they aren't there.

## What was measured

One pull each in the test pool on 2026-12-28: one player, no added lag, `pull = 8000`, `pullSeconds = 1`.

| Raft, weight | Distance | Moved | Top speed | Most it leaned |
| --- | ---: | ---: | ---: | ---: |
| Last Resort, 31 | 39 | 28.9 | 33 | 6° |
| Up the Creek, 68 | 34 | 13.6 | 17 | 13° |
| Spa Day, 118 | 47 | 13.3 | 13 | 8° |
| Couch Surfer, 127 | 58 | 11.5 | 11 | 6° |
| Dumpster Fire, 168 | 55 | 10.5 | 9 | 4° |
| Cargo Cult, 427 | 73 | 5.4 | 5 | 6° |
| Dock Fortress, 450 | 81 | 5.8 | 5 | 6° |

Studs and studs per second. None of them rose by more than 0.5 studs, and nearly all of the movement was
toward the shooter. At 7000 for 0.6 seconds, Dumpster Fire only moved 6.3.

That was before `limit`, which was added the same day because light rafts were thrown around too much. One
pull each, without it and with `limit = 80`:

| Raft, weight | Distance | Moved | Top speed | Most it leaned |
| --- | ---: | ---: | ---: | ---: |
| Spring Break, 24 | 66 | 37.7 → 14.4 | 46 → 13 | 8° → 5° |
| Last Resort, 31 | 39 | 26.2 → 12.8 | 28 → 12 | 161° → 13° |
| Old Salt, 46 | 63 | 21.0 → 12.7 | 21 → 13 | 110° → 111° |
| Bathroom Break, 66 | 22 | 8.1 → 9.3 | 21 → 15 | 9° → 8° |
| Up the Creek, 68 | 34 | 13.0 → 13.0 | 17 → 15 | 9° → 13° |

Spa Day, Couch Surfer and Dumpster Fire are over 100, so it doesn't change them. Old Salt floats on two round
buoys, and rolls over either way.

## Not tested yet

- A real second player: pulling a raft that another machine simulates, with someone standing on it, and how
  other players see the harpoon and the line
- Touch and gamepad. It uses the guns' own controls
- How it sounds in play. Its sounds are new: see [custom-sounds](../custom-sounds/tasks.md)
- The clips outside Studio. They are **not published yet**, so in the live game the gun doesn't move, though
  it works. There are four: `HarpoonGun_Fire`, `_Pull`, `_Reload` and `_Equip`

## To decide

- **Standing on someone else's raft** and pulling it along from there works, as nothing pulls back
  on the shooter.
