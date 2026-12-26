# Float

A Roblox survival game. Each player spawns in their own room, buys parts and
builds a raft before the room floods. Once it floods, the last player alive
wins. Players can also buy weapons to sink each other's rafts.

## Game rules

A round has two phases:

1. **Build**: players are in separate rooms. They spend money on raft parts and
   weapons, and assemble a raft before the water arrives.
2. **Flood**: the water rises and players have to stay alive on their rafts
   while attacking everyone else's. Last one alive wins.

Two things should stay true as features are added:

- **The raft is the player's lifeline.** Damage to a raft should matter: losing
  parts makes it float worse, and losing enough of them sinks it.
- **Money is a trade-off.** Spending on weapons means spending less on the raft.
  Neither should be the right answer every time.

Rafts are built **freeform**: parts go at any position and angle, against whatever
the player points at, with no grid. Parts can't overlap. A raft has a maximum size
and part count (`Build` in `Config.luau`). When building ends, parts that touch
are welded together, and any that don't come loose.

### Not decided yet

Ask before building something that depends on one of these. Once one is
decided, move it into the rules above.

- How players in separate rooms reach each other once the flood starts
- Where money comes from, and whether anything carries over between rounds
- What kills a player: touching water, drowning over time, weapons, or a mix
- What ends a stalemate when several rafts are stable
- Players per server, and the length of each phase

## Code layout

Rojo syncs `src/` into Studio (see `default.project.json`):

| Folder | In game | Holds |
| --- | --- | --- |
| `src/server` | `ServerScriptService.Server` | Rounds, money, purchases, raft state, damage |
| `src/client` | `StarterPlayerScripts.Client` | Input, UI, camera, build preview, effects |
| `src/shared` | `ReplicatedStorage.Shared` | Config, types, and rules both sides need |

- Raft part meshes are in `ReplicatedStorage.PropMeshes` in the place, not in `src/`.
  Every part in `Config.luau` needs one.
- Files in `src/` are the source of truth for code. Never put scripts in
  `float.rbxl`: it is a binary, so they can't be diffed or reviewed.
- `Main.server.luau` and `Main.client.luau` are entry points. Keep them small and
  put each system in its own ModuleScript.
- Tunable numbers (prices, part health, buoyancy, weapon damage, phase lengths)
  go in `src/shared/Config.luau`, not inline in game logic.

## Conventions

- **The server decides everything that matters.** Clients send requests such as
  "place this part here" or "fire in this direction". The server checks phase,
  money, ownership, range and cooldown before acting. Never trust a price,
  damage value or hit result from a client.
- **Clean up between rounds.** Rafts, projectiles, connections and per-player
  state must not leak into the next round. Handle players leaving mid-round.
- **Watch physics cost.** Many multi-part rafts will be floating at once. Prefer
  few, simple, welded assemblies, and test with several rafts, not one.
- **Make visible things exist in edit mode.** When asked to add parts, models,
  maps, lighting or UI, put real instances in the open place through Studio so
  they can be seen and edited without pressing Play. Don't have a script create
  them at runtime unless they only make sense during a round (a player's placed
  raft parts, projectiles, effects) or the user asks for that. Check the result
  in the Edit view, then remind the user to save the place.
- **Support touch and gamepad** as well as mouse and keyboard, especially for
  building.
- Start new modules with `--!strict`. Use `task.wait`/`task.spawn`/`task.delay`,
  not the deprecated globals.

## Commands

```sh
rokit install                                      # install the pinned tools
rojo serve                                         # live sync to the Studio plugin
mkdir -p build && rojo build -o build/float.rbxl   # check the project tree builds
```

- `rojo build` does not check Luau syntax, so a passing build says nothing about
  whether the scripts work.
- Keep rules in `src/shared` free of Roblox APIs where practical, so Lune can
  test them outside Studio. Put those tests in `tests/` and run them with
  `lune run tests/<name>`.
- Physics, UI and networking can only be tested in Studio. Say what you couldn't
  test, and give the steps to check it.
- Don't write to `float.rbxl` while `float.rbxl.lock` exists: Studio has it open.
