# Float

A Roblox survival game. Each player spawns in their own room, buys parts and
builds a raft before the room floods. Once it floods, the last player alive
wins. Players can also buy weapons to sink each other's rafts.

## Game rules

A round has two phases:

1. **Build** (20 seconds): up to 16 players are in separate rooms. They spend money on raft parts and
   weapons, and assemble a raft before the water arrives. Building is private: nobody can see
   anyone else's raft until the flood.
2. **Flood**: players start on top of their raft, in first person. The water rises over the walls of
   the rooms, so all the rafts float out onto the same water. Players have to stay
   alive while attacking everyone else's rafts. Last one alive wins, or the round
   ends when time runs out.

Before each round, players wait in the lobby. Players who die go back there.
Being in the water slowly drains health, and health never comes back during a round.

Three things should stay true as features are added:

- **The raft is the player's lifeline.** Damage to a raft should matter: losing
  parts makes it float worse, and losing enough of them sinks it.
- **Weapons only affect rafts.** Shots and balls pass through players and never cost them
  health. Guns only damage raft parts, and never push or move them. Ball launchers only push
  rafts, and never damage them. The harpoon gun only pulls rafts toward the shooter, and never
  damages them.
  Players can carry as many guns as they can pay for, but only one of each.
- **Money is a trade-off.** Spending on weapons means spending less on the raft.
  Neither should be the right answer every time.

Players earn money by surviving, winning, damaging rafts and shoving or pulling rafts, and keep it
between rounds.
There is never a limit on how much they can earn. Pay is balanced by its amounts: balls and harpoons pay
a flat amount each, and all of a weapon's ammo pays less than it costs, so friends can't farm it.
There is a limit on how much they can spend in one round. Guns are bought in the build
panel, last one round, and can be sold back for full price until building ends.

Rafts are built **freeform**: parts go at any position and angle, against whatever
the player points at, with no grid. Parts can't overlap. A raft has a maximum size
and part count (`Build` in `Config.luau`). When building ends, parts that touch
are welded together, and any that don't come loose.

### Not decided yet

Ask before building something that depends on one of these. Once one is
decided, move it into the rules above.

- Whether running out of time is the final answer to a stalemate, and the length of
  the flood (60 seconds for now)
- What to sell for Robux

## Code layout

Rojo syncs `src/` into Studio (see `default.project.json`):

| Folder | In game | Holds |
| --- | --- | --- |
| `src/server` | `ServerScriptService.Server` | Rounds, money, purchases, raft state, damage |
| `src/client` | `StarterPlayerScripts.Client` | Input, UI, camera, build preview, effects |
| `src/character` | `StarterCharacterScripts` | Scripts copied into every character |
| `src/shared` | `ReplicatedStorage.Shared` | Config, types, and rules both sides need |

- Raft part meshes are in `ReplicatedStorage.PropMeshes` in the place, not in `src/`.
  Every part in `Config.luau` needs one.
- The first person arms are copied from the player's character by `CharacterArms.luau`, onto
  block arms that only say where they go. For empty hands those are `ReplicatedStorage.Viewmodel`
  in the place. Its `Eye` part is where the camera goes, looking along -Z.
- Each gun in `Config.luau` has two models in the place: a rig in `ReplicatedStorage.GunRigs`,
  with the gun, both arms and its `Clips`, for first person, and a Tool in
  `ReplicatedStorage.Guns`, for everyone else. Don't edit them by hand:
  `assets/guns/animations` makes both (`install`), from the rigs in
  `Workspace.PropShowcase.GunRigs`, the clips in `ServerStorage.RBX_ANIMSAVES`, and
  `GunLook.luau` for sounds and flashes.
- `GunState.luau` counts ammo and times reloads. The server and the player's machine both run
  it, so change it there and never in only one of them.
- Ball launchers are guns with a `ball` in `Config.luau`. `Balls.luau` launches the balls
  and `Shoves.luau` pays for them, once for each ball however often it bounces. Balls are plain physics parts: don't steer them, cancel their
  gravity or show stand-ins. Their looks are in `ReplicatedStorage.BallMeshes`, and don't
  affect physics.
- The harpoon gun is a gun with a `harpoon` in `Config.luau`: the first shot sticks, the next one pulls.
  `Harpoons.luau` decides both, and `HarpoonController.luau` draws them. See `.kiro/specs/harpoon-gun`.
- Tracers, impacts, casings and the empty click are in `ReplicatedStorage.GunEffects`. Check
  that toolbox assets load before using them: many are private to whoever uploaded them.
- Money coming in during the flood is shown by `MoneyEffects.luau` (the number, bills and sounds,
  from `ReplicatedStorage.MoneyEffects`) and `MoneyGui.luau` (the counter, `StarterGui.MoneyGui`).
  To show a new kind of pay, give `Wallet.earn` a reason and a position.
- Player data is kept in a ProfileStore profile, in the data store `Players`, or `PlayersStudio` in
  Studio. Only `Wallet.luau` touches it. See `.kiro/specs/saving-and-receipts`.
- `Purchases.luau` handles receipts for things bought with Robux. Add what is for sale to `Products` in
  `Config.luau`.
- `vendor/` is third-party code, copied in unchanged. Don't edit it.
- `Workspace.PropShowcase` displays every uploaded model.
- The arena is `Workspace.Arena` in the place. It is only an example: there will be many, of different shapes
  and sizes. Code must work in any of them, so never move or resize an arena's parts during the game, and don't
  put a map's measurements or part names in code. All an arena needs is:
  - a part tagged `BuildArea` for each player, as wide as `MaxRaftSize`, with a few studs of floor around it
  - `WaterVolume`, the space that floods (keep it on the 4-stud terrain grid)
  - walls between the build areas that are low enough for rafts to float over once it is full
- `BuildCamera.luau` looks for walls around the build area and keeps the camera inside them.
  `RaftPrivacy.luau` hides everyone else's raft until the flood, whatever the walls are like.
- Files in `src/` are the source of truth for code. Never put scripts in
  `float.rbxl`: it is a binary, so they can't be diffed or reviewed.
- `Main.server.luau` and `Main.client.luau` are entry points. Keep them small and
  put each system in its own ModuleScript.
- Tunable numbers (prices, part health, buoyancy, weapon damage, phase lengths)
  go in `src/shared/Config.luau`, not inline in game logic.

- `balance/` is a simulator for tuning the numbers, and isn't part of the game. `Match.luau` there
  repeats what `Guns`, `Harpoons`, `Shoves`, `RaftDamage` and `Rounds` do on the server, and `Place.luau` holds a copy of
  the arena and example rafts, so keep both in step. See `.kiro/specs/balance-simulator`.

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

## Uploading models to Roblox

Upload `.glb` files from `assets/` with the Studio MCP tool `open_cloud_invoke`.

- **Use the Windows path.** Studio runs in Wine (Vinegar), and only accepts the path as
  its settings list it: `C:\users\<user>\Home\roblox\float\assets\guns\AK47_Body.glb`.
  `Home` there is a link to the Linux home folder. The same file as `/home/...` or
  `Z:\home\...` fails with "not a file or inside a directory shared with the Assistant",
  even when the folder is approved.
- **Don't trust `upload_directories` in `get_permissions`.** It can be empty while uploads
  work. Try one file with the path above first. Only if that fails, ask the user to check
  that `assets` is under **Local file access** in the MCP permissions, and how it's written.
- **Get approval first.** Every upload is permanent on the owner's account.
- **Upload:** `POST /assets/v1/assets`, with `assetType` `Model`, the owner's `userId` as the
  creator, and the file as `fileContent`. Then `GET /assets/v1/operations/<id>` until it is
  done, for the model ID.
- **Get the mesh:** `AssetService:LoadAssetAsync(<model ID>)` in `execute_luau` returns a
  model with one MeshPart, which has the mesh ID. Set its `TextureID` to the palette image
  and its color to white. 1 Blender unit is 1 stud.
- **Check one model before uploading the rest**, for size, facing and color. If the
  viewport doesn't draw, compare the mesh with the `.glb` through `EditableMesh`: it
  should be turned exactly half way round.
- **Record the IDs** in the "Uploaded assets" table of the model's spec.

## Testing rounds quickly

A normal round takes about 90 seconds. Don't sit through it: before a playtest, change the
game loop in `src/shared/Config.luau` to get to what you're testing, then put it back.

| To test | Change |
| --- | --- |
| The whole loop, clean up, results | `Round`: `LobbySeconds = 1`, `BuildSeconds = 3`, `FloodSeconds = 12`, `RiseSeconds = 4` |
| Building or the shop | `LobbySeconds = 1`, `BuildSeconds = 600` |
| Rafts afloat, shooting, damage | `LobbySeconds = 1`, `FloodSeconds = 600`, `WaterDamage = 0`, and enough `BuildSeconds` to build |
| Guns or the first person view alone | `Round.Enabled = false`: no rounds, and every gun in the lobby. In Studio, the example rafts and surviving pay as in the flood |
| Expensive parts and guns | `Money.PerRound = 1700`, which lets a new player spend the whole `MaxSpend` |
| Winning, or anything between players | `MinPlayers = 2`, and a Studio test server with 2 players. Nobody wins alone |

- **Change the file, then start the playtest.** `rojo serve` has to be running and connected.
  A running playtest keeps its old values, and setting them on `Config` with `execute_luau`
  does nothing, because it gets its own copy of the module.
- **Keep `RiseSeconds` at its normal value when testing how rafts float.** Faster water throws
  them around in ways players never see.
- **Check progress from the server** with the attributes on `ReplicatedStorage.Shared.RoundState`
  (`Phase`, `EndsAt`, `Result`) and on each player (`InRound`, `Money`, `Earned`).
- **Put every value back when done**, and check with `git diff src/shared/Config.luau`. Undo only
  the test values, as the file may have other changes in it. Never commit them.
- **Don't add test switches** to the game code for this. If `Config` can't get you there, move
  the number that's in the way into it.
- Some test values fail the tests in `tests/`, such as `WaterDamage = 0`. Run those after
  putting the values back.

## Commands

```sh
rokit install                                      # install the pinned tools
rojo serve                                         # live sync to the Studio plugin
mkdir -p build && rojo build -o build/float.rbxl   # check the project tree builds
lune run balance                                   # play rounds with bots: income, guns, parts, armor
```

- **Before changing prices, health, damage or pay**, try it with `lune run balance <report> --set
  <path>=<value>`, which shows before and after without changing `Config.luau`. How people aim and build
  in it is guessed, so trust a comparison more than an exact amount.
- `rojo build` does not check Luau syntax, so a passing build says nothing about
  whether the scripts work.
- Keep rules in `src/shared` free of Roblox APIs where practical, so Lune can
  test them outside Studio. Put those tests in `tests/` and run them with
  `lune run tests/<name>`.
- Physics, UI and networking can only be tested in Studio. Say what you couldn't
  test, and give the steps to check it.
- Don't write to `float.rbxl` while `float.rbxl.lock` exists: Studio has it open.
