# Hallways, doors and test pools: design

For [requirements.md](requirements.md).

## Where it lives

- `Workspace.ArenaHallways` in the Float place, east of `Workspace.Arena`. Nothing that was there before is moved, resized or
  retagged.
- Its pads are tagged `BuildArea`, like the first arena's. Only those of the arena in [`Config.Arena`](#which-arena-is-played) are handed out.
- **It stands 16 studs higher than the first arena**, so the pools fit on top of the baseplate and nothing has to be dug.

## Arena

Offsets are from the middle of the arena, at **(548, 16, 18)** in the world. Heights are from its floor, so add 16 for
world Y. East is +X, and "wall" means its middle line. Rooms keep their size,
40 x 40 inside, so the build camera has as much space as now.

Two long hallways run north to south, and a short one joins them in the middle, like an H. Every room has its door on
one of the long ones. **There is no gap around the outside:** the rooms back straight onto the basin's walls. The first version
had one, and it felt like another hallway, with no doors, that people got lost in (2026-12-31).

| | Along X | Along Z |
| --- | --- | --- |
| Pads | -82, -22, 22, 82 | -74, -30, 30, 74 |
| Room walls, 4 thick | -60, -44, 0, 44, 60 | -52, -8, 8, 52 |
| Long hallways, 12 wide | -58 to -46, and 46 to 58 | the whole length, -94 to 94 |
| Short hallway, 12 wide | -46 to 46 | -6 to 6 |
| Inside of the basin | -102 to 102 | -94 to 94 |

- **Solid blocks**, as high as the room walls, fill the space beyond the short hallway: X 62 to 102 on both sides, Z -10 to 10. They
  take the place of the walls there, so there are no dead ends to walk into. The wall at X 0 stops at the short hallway.
- **`WaterVolume`** is 208 x 28 x 188 at (548, 30, 18) in the world, on the 4-stud grid. On X it reaches 2 studs into the basin's walls.
  That is a little less water than in the first arena.
- **Finding your way:** each door has its room's color, and so does a patch of hallway floor in front of it, which runs on
  through the doorway. Signs cover the top half of the door. From the short hallway, doors can only be seen from its last few studs, and
  only names of about 10 characters can be read from there: 20 characters have to fit in 8 studs, so they are small.
- **The basin's walls reach down to the baseplate**, so the pools underneath don't show from outside.
- **No lobby of its own** for now, and no spawn.
- **Doorways** are 8 wide and 10 high, in the middle of the wall between a room and its hallway: at X -60 and 60 for the
  outer rooms, -44 and 44 for the inner ones. The wall goes on above them, so its top stays level at 12.
- **No roof** on the hallways, or balls and swimmers would get stuck under it.
- **Walls high enough to hide rafts aren't needed**, as `RaftPrivacy` hides them.

A door is one anchored part that fills the doorway, 3 thick in a 4 thick wall so that it shows as a door, tagged `RoomDoor`, with an ObjectValue called `Area` that points
to its `BuildArea`, and a SurfaceGui on the hallway side for the name and state. Opening it only changes how it looks
and whether it blocks, so nothing in the arena moves.

### Pools

Every room has a pool under its floor that is always full, so no water has to be drawn when a test starts.

| Thing | Value |
| --- | --- |
| Pool | 32 x 32 inside, centered on the pad. That leaves 4 studs of floor on each side to stand on |
| Bottom | Y -12 |
| Water | terrain, Y -12 to -1. 44 wide on X and 40 on Z, on the 4-stud grid: the extra 6 and 4 studs on each side are inside the pool's walls, and at the edge of the arena 2 studs into the basin's walls. It was 36 x 32, but terrain water slopes down where it ends, which showed as a gap along the edges |
| Cover | the `BuildArea` pad, and a `Lid` for the floor around it, as wide as the pool. The lid is one part that runs on under the pad, as the room floors do in the first arena |

- **The surface is 2 studs below the top of the pad**, so waves in a covered pool don't reach a raft standing on it.
- `Basin.Floor` and the room floors need holes where the pools are. `Workspace.Baseplate` stays whole.
  The basin floor is 25 blocks that reach down to the baseplate, so they are also the walls of the pools.
- A pool is a model tagged `RoomPool`, with an ObjectValue called `Area` that points to its `BuildArea`, and its `Lid`.
- **Opening it moves nothing.** The pad and the lid stop colliding and turn invisible, like the doors do. The server
  does this for everyone, as any machine nearby may be simulating the raft.
- `Flood` only writes water from Y 0 up, so filling and draining the arena leaves the pools alone.

`Workspace.TestPool` is something else: the older pool the example rafts float in.

## Signs

- **On the doors:** the owner's name and "Locked" or "Open", or "Empty". On an open door the sign shrinks to a strip along the top 2
  studs, or it would hang in the way of people walking through and looking in.
- **At the ends of the short hallway:** a sign on the wall that faces it, at X -58 and 58, about 11 wide and 7 high. Two columns with an
  arrow each, and four rows in a column, nearest room first. A row has the room's color, the owner's name and whether the door is open.

  | Sign | Left | Right |
  | --- | --- | --- |
  | West | 9, 10, 13, 14 | 5, 6, 1, 2 |
  | East | 7, 8, 3, 4 | 11, 12, 15, 16 |

  Each is a part tagged `RoomSign`. Its rows have an ObjectValue called `Area`, so code needs no room numbers. A row is the parent of an `Area`.

## Which arena is played

`Config.Arena` is the name of a folder in Workspace: `"ArenaHallways"`, or `"Arena"` for the first one.

`src/shared/Arena.luau` (new) is the only thing that reads it:

- `Arena.get()`: the folder.
- `Arena.getAreas()`: the pads tagged `BuildArea` inside it, sorted by name.
- `Arena.findFor(area, tag)`: the tagged thing, such as a `RoomDoor` or `RoomPool`, whose `Area` is this pad. Nil if the arena has none.
- `Arena.isInRoom(center, door, point)`: whether a point is in a room: on the pad's side of the door, and with nothing of the arena between it and the
  middle of the pad. The server uses it to put visitors out, and clients to show the marker.

`Flood`, `WaveMotion`, `BuildCamera` and `RaftBuilder` use it instead of `workspace.Arena` and every tagged pad.

On a player's machine the folder is always there, but the parts in it stream. So `getAreas` and `findFor` can come up empty there, and
have to be asked again later instead of keeping what they returned.

## State

On the raft's model, set by the server. It goes away with the raft, so nothing leaks into the next round.

| Attribute | Meaning |
| --- | --- |
| `Building` | The owner is in the editor. True at the start |
| `Testing` | The raft is in the pool. Never set together with `Building`. Nil if the room has no pool, which hides the Test button |
| `Ready` | The owner needs no more time. Cleared by `Building` and `Testing` |
| `DoorOpen` | Everyone may see the raft. Nil if the room has no door, which hides the Door button |
| `Finished` | The raft is welded and let go for the flood. Now only set when the phase ends |

On each door, also set by the server: `OwnerId` (nil if the room is empty) and `Open`. Only `RoomDoors` sets `DoorOpen` and `Open`, always
together. The raft needs its own because the place streams, and a player's machine may have the raft but not the door.

Remotes, all from client to server with one boolean: `SetBuilding`, `SetTesting`, `SetReady` and `SetDoorOpen`. `SetBuilding` replaces
`FinishRaft`. The server ignores them unless it is the build phase, the player has a raft, the argument is a boolean, and the
last one of the same kind was at least `ToggleInterval` ago. `RaftBuilder.onToggle` checks all of that for every one of them. Buttons show the attributes, not what was pressed, so an ignored request can't leave them wrong.

## Server

- **`Characters` (new):** `getLivingHumanoid` and `standAt`, moved out of `Rounds`, as three modules need them now. If a player is sent somewhere else while
  `standAt` waits for their new character, only the last place counts. Otherwise someone who pressed Build just before the end would be taken off their raft.
- **`RaftBuilder`**
  - Placing, removing and buying need `Building`.
  - `setBuilding(true)` first stands the player at the corner of their pad, wherever they were. Even in their own room they could be
    standing where the next part goes.
  - `enterRoom()` is that move. `Rounds` also uses it for whoever respawns during the build phase, as Roblox puts them in the lobby.
  - `float()` welds the parts that touch and lets go. `restore()` undoes it: anchor every part, **then** remove those welds, **then** put each part at
    its `Offset` with no speed. With the welds still there, moving one part would move the rest. A part that fell out of the world is made again.
  - `finish()` is `float()` for good, and only runs when the phase ends. Until then parts stay anchored, or visitors could push a
    raft around.
  - Whoever leaves during the build phase now always gets their money back, as the raft is never finished before the end.
- **`Rounds`**
  - Starts everyone with `setBuilding(true)`, which puts them in their room too, and waits for their character if they have none.
  - The build phase ends at a time that can change. When every player with a room is `Ready`, it moves to
    `RoundRules.readyDeadline(endsAt, now)`: `AllReadySeconds` from now, or sooner if less was left. Once a round, and not undone.
  - At the end, for each player: `RaftTests.finish()`, then `finish()`, then onto the raft as now.
- **`RoomDoors` (new)**
  - Gives a room its owner when the round starts, and empties it when the raft is destroyed. That covers leaving, and clean up between rounds.
  - Sets the text on the door and on the row of each `RoomSign`.
  - Puts visitors out when a door locks or its owner leaves, or they would be shut in: onto the hallway floor in front of the door. A visitor is anyone but the
    owner who is in the room (`Arena.isInRoom`) or in the doorway. Going by the nearest pad instead would count people in the short hallway, and in the lobby.
  - Checks again half a second later, as the server is a little behind on where players are, and someone may have been running in.
- **`RaftTests` (new)**
  - Start: needs a part and a pool. `float()`, open the pool, and stand the player on the raft with `findDeck()`.
  - Stop: `restore()`, close the pool, and move everyone who is over it or in it to the nearest floor beside it, 2 studs past the edge of the `Lid`. Then
    `setBuilding(true)`, except at the end of the phase.
  - Also stops when the player dies. If the raft is destroyed, it only closes the pool and moves people out of it.
  - Checks again half a second later for anyone under the floor, as `RoomDoors` does.
  - Don't pin the raft to the server while it floats: `WaveMotion` explains why.

## Client

- **`OwnRaft` (new):** the player's own raft, and a call whenever it or its attributes change. The other modules follow it instead of each looking for the raft.
- **`BuildController`:** starts and stops the editor when `Building` changes, not when the raft appears.
- **`RoomDoors` (new):** sets `CanCollide` and transparency of each door on this machine. Characters are moved by
  their own player's machine, so this is what decides who gets through:

  | Door | Owner, walking | Owner, in the editor | Everyone else |
  | --- | --- | --- | --- |
  | Locked | passes | blocks | blocks |
  | Open | passes | blocks | passes |

  - It blocks in the editor because `BuildCamera` looks for things that collide, and would leave through the doorway.
  - Every door is shut outside the build phase.
  - A door only looks open when it is open, not when only its owner can pass.
  - Doors can stream in at any time, so follow the tag instead of looking once.
  - It has to start before `BuildController`, or the camera looks for walls before the door has shut.
  - Shows the marker over the player's own door while they are out of their room: `RoomGui.DoorMarker`, a Frame moved to the door's place on
    the screen every frame, as `MoneyGui` does with money. Not a BillboardGui, so that it can stay at the edge of the screen when the door is out of view. Keep it
    below the buttons and the line of text, and above the thumbstick and jump button.
- **`RaftPrivacy`:** a raft is also visible when `DoorOpen` is set, and updates when that changes.
- **`RoomController` and `RoomInput` (new):** the buttons, and their actions in an InputContext of their own, as in `BuildInput`. The actions only have keys. The
  buttons use `Activated`, so that a gamepad can also select them, while its D-pad does nothing else then. Hiding a gui doesn't
  deselect what is in it, so `BuildGui.deselectIn` does that when the editor closes or the row goes away.
- **`WaveMotion` should need no changes** for the pools. While the arena is dry it looks for terrain water under each raft, and so finds
  the pool.

### Buttons

`StarterGui.RoomGui` in the place: a row at the top, under the countdown, where neither the build panel nor the thumbstick and jump button
are. Shown in the build phase to players who have a raft.

On touch screens `BuildGui.fitScreen` puts the editor's message in the same place, at Y 4. It has to go below the row, to Y 46, which just fits
between the row and the panel on the smallest phone (705 x 338).

| Button | Shown | Keyboard | Gamepad |
| --- | --- | --- | --- |
| Build, or "Back to building" in a test | while walking or testing | B | D-pad up |
| Done | in the editor: `Finish` in the build panel, renamed | B | D-pad up |
| Test | while walking or in the editor, if the arena has pools. Gray until there is a part | G | D-pad down |
| Door: Locked / Open | always, if the arena has doors | F | L2 |
| Ready | while walking. Gray until there is a part | R | X |

The editor already uses R and X, so Ready is only active outside it. Nothing else there clashes.

**Cheating:** an altered client can walk through a locked door or show a hidden raft. It can already do the second
today, as rafts are only hidden on each machine. Neither lets it change anything, so the server doesn't check.

## Numbers

| In `Config` | Value |
| --- | --- |
| `Arena` | `"ArenaHallways"` |
| `Round.BuildSeconds` | 120, was 20 |
| `Round.AllReadySeconds` | 10 |
| `Build.ToggleInterval` | 0.25: least seconds between presses of a button that the server accepts |

**The balance simulator reads `BuildSeconds`.** Its bots only build what they have time for, so at 20 seconds rich ones can't spend
everything, and at 120 they can. Rafts get bigger and carry more guns, which can change which guns and parts are worth their price.
