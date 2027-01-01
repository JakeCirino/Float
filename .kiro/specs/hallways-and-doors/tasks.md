# Hallways, doors and test pools: tasks

For [design.md](design.md). Record what each one made under it.

- [x] 1. Build `Workspace.ArenaHallways` in Float, next to `Arena`: walls, floors, pads, basin, barriers and `WaterVolume`
  - 232 parts, 412 descendants: `Basin` (4 walls, 25 `Floor` blocks), `RoomWalls` (36 `Wall`, 16 `Lintel`, 2 `Block`; long walls
    instead of posts), `Rooms`, `Barriers` (4), `WaterVolume`. Built on 2026-12-31. **Float has to be saved by hand.**
  - `Rooms.Room01` to `Room16`, numbered as in the first arena, each with `BuildArea01` to `16` (not tagged `BuildArea`), `Floor`
    (a folder with 4 strips), `Door`, `DoorPatch` and `Pool`
  - Pads at X 466, 526, 570, 630 and Z -56, -12, 48, 92, tops at Y 17. Long hallways are X 490-502 and 594-606, Z -76 to 112. The short one is
    X 502-594, Z 12-24. Their floor is at Y 16.4
- [x] 2. Cut the doorways and add 16 doors with signs. Check that each `Area` points to its own room
  - `RoomXX.Door`: 3 x 10 x 8, at X 488, 504, 592 and 608, tagged `RoomDoor`, with `Area`, in the color of the room's floor
  - The sign is `Door.Sign.Panel` (SurfaceGui, Frame), with the TextLabels `Owner` ("Room 1") and `State` ("Locked"). Its `Face` is the
    hallway side. A SurfaceGui still shows when its part is invisible, so the sign stays up on an open door unless it is turned off (checked).
    `Owner` scales to fit 20 characters. Keep `PixelsPerStud` at 40: scaled text stops at 100 pixels, so more makes short names smaller
- [x] 3. Add 16 pools with lids and terrain water. Check one pool with an example raft before making the rest
  - `RoomXX.Pool`: a Model tagged `RoomPool`, with `Area`, `Bottom` (top at Y 4) and `Lid` (one part, 32 x 0.4 x 32). Surface at Y 15
  - To open one: `CanCollide` off and `Transparency` 1 on `Lid` and the pad, and also hide the pad's `Grid` texture (0.6 when shown)
  - Tested with copies of Dock Fortress, Cargo Cult, Main Stage, Spring Break and Up the Creek: all float freely with waves, drift
    about 1 stud at most, and touch nothing. Again in the second layout with Cargo Cult (Room06) and Dock Fortress (Room16)
- [x] 3b. Second layout, after the first review: no gap around the outside, a short hallway in the middle, colored doors
  - Built on 2026-12-31, and the outputs above are for this layout. The old pool water is gone. **Float has to be saved by hand.**
  - From every door, all the others can be reached through the hallways alone, and there is no floor to stand on behind the rooms

The layout still has to be reviewed. That is part of task 7, as nobody can walk around in it before then.

Rules for the rest:

- **Do the place before the code that needs it.** Rojo syncs `src/` into Float at once, and a script that waits for a missing button
  stops there.
- **After each task, a whole round still has to work**: build, flood, back to the lobby. Use the short times from `CLAUDE.md`, and put them back.
- Float is saved by hand. Say so whenever the place has changed.
- Publish the place and the code together, or not at all.

## Walking and doors

- [x] 4. Place: two `RoomSign`s, `StarterGui.RoomGui` with its buttons and the door marker, and `Finish` in `BuildGui` renamed to say Done
  - Done when: they show in the Edit view, fit a phone screen, and every sign row points to the right pad
  - Made on 2026-12-31. **Float has to be saved by hand.**
  - `ArenaHallways.Signs.West` and `East`: parts tagged `RoomSign`, 0.4 x 7 x 11, at X 490.2 and 605.8, Y 22.5, Z 18
  - In each, `Sign` (SurfaceGui) has `Left` and `Right`, with `Arrow` and a frame for each row, named `Room09` and so on. A row has `Area`, `Owner` ("Room 9") and
    `State` ("Locked"), and is in the color of the door. All 16 checked by script: pad, text, color, side, and nearest first
  - `PixelsPerStud` is 80 here, unlike on the doors: the rows are too low to reach the 100 pixel limit. Names of 20 characters fit, but are small
  - `RoomGui` (`DisplayOrder` 1, `DeviceSafeInsets`) has `Top`, with `Buttons` (`Build`, `Test`, `Door`, `Ready`) and `Hint`, and `DoorMarker` (`Label`, `Arrow`). **Left with
    `Enabled` off**, and `DoorMarker` with `Visible` off, until the code of task 6 turns them on
  - Buttons are made like those in `BuildGui`: `Label` for the text and `Key` for the key hint, so `followDevice` works on them. `Build.Outline` is the
    yellow edge that makes it stand out. Hidden buttons leave no gap, and the row wraps if it is too long
  - `BuildGui.Panel.Tools.Finish` keeps its name and says Done. No code sets its text. It has a hidden `Key` ("B") for its hint
  - `DoorMarker` is a Frame whose bottom middle is the point it marks. BillboardGuis with `AlwaysOnTop` never showed in screenshots, so one couldn't be checked
  - Without key hints, all four buttons fit side by side on a phone, 705 x 338 and 359 x 718. The editor's message is in their way on touch: see "Buttons" in the design
- [x] 5. `Config.Arena` and `Arena.luau`, used by `Flood`, `WaveMotion`, `BuildCamera` and `RaftBuilder`. Then tag the 16 new pads
  - Done when: a round plays from start to end in `ArenaHallways`, and again in `Arena` after changing only `Config.Arena`. In the new arena the water rises
    without missing patches, and rafts float over the walls
  - Done on 2026-12-31, with `Config.Arena` left at `"ArenaHallways"`. All 32 pads are tagged. **Float has to be saved by hand.**
  - `src/shared/Arena.luau`: `get(): Instance`, `getAreas(): { BasePart }`, `findFor(area, tag): Instance?`. Requiring it waits for the folder, so `get()` never waits and
    `WaveMotion` can call it every frame. It uses Roblox's API, so Lune can't load it: keep it out of the rules that tests use
  - `ArenaHallways`: a whole round with a raft of 12 crates and the player on it, back to the lobby, no errors. On the player's machine the water was level to within 0.3 studs while it rose, and on the server
    every cell full at the end. The pools keep their water. Copies of 6 example rafts, pushed sideways while it rose, all crossed the walls
  - `Arena`: the same round after changing only `Config.Arena`. `ArenaHallways` stayed dry
  - `findFor` isn't used yet. Run in the Edit view, it found the right door and pool for all 16 pads, and nil for a pad of the first arena
- [x] 5b. Run `lune run balance` with `--set Round.BuildSeconds=120`, and note what changes against 20. Don't change prices yet
  - Run on 2026-12-31, against the code as it was before task 5. No prices were changed
  - Pay for a round stays the same ($703 to $706 with 16 players), so pay per minute halves, from $471 to $224
  - With $800 little changes. With $2000 the time goes into bigger rafts. Alive at the end: only raft 30% to 47%, mostly raft 27% to 52%, half and
    half 25% to 36%, mostly weapons 14% to 17%. So more time favors rafts over weapons for rich players: look at this again in task 13
  - What each gun and part is worth doesn't depend on the build time in the simulator, so those tables didn't change
- [x] 6. `Characters`, `SetBuilding`, `SetReady`, `SetDoorOpen`, both `RoomDoors`, `RaftPrivacy`, `RoomController`, `RoomInput` and a build phase whose end can move, 120 seconds long. Add
      `readyDeadline` to `RoundRules`, with tests
  - Done when, alone: edit, leave, come back from a hallway, respawn while building, and run out of time in a hallway all work. The camera never leaves the
    room. Ready shortens the time once
  - Done when, on a test server with 2 players: a locked door blocks and hides the raft, an open one doesn't, locking puts the visitor out, so does the
    owner leaving, and doors are locked and named again next round
  - Done on 2026-12-31. The place didn't change for it
  - Server: `Characters` (`getLivingHumanoid`, `standAt`), `RoomDoors` (`setOwner(area, player)`, `start`), and in `RaftBuilder` `enterRoom`, `setBuilding`, `isReady` and
    `onToggle(remote, change)`, which does all the checks for a remote with one boolean. `isFinished` is gone. `FinishRaft` became `SetBuilding`, next to `SetReady` and `SetDoorOpen`
  - Shared: `RoundRules.readyDeadline`, `Arena.getWayOut` and `Arena.isInRoom`. Client: `OwnRaft` (`get`, `is`, `hasParts`, `watch`), `RoomInput`, `RoomController`, `RoomDoors`
  - `BuildGui.isOver` also covers the buttons of `RoomGui`, or a click on Door in the editor would place a part behind it
  - Don't use instances as weak keys to remember something about them: the entry can vanish while the instance is still there. An open door's sign keeps its shut size as attributes for that reason
  - **Test servers with 2 players work from here:** `StudioTestService:ExecuteMultiplayerTestAsync(2, "")` in `execute_luau` in Edit, in a `task.spawn`. After about a minute the server and
    each player show up in `list_roblox_studios` without a name, and `execute_luau` works in them. `AddPlayers`, `LeaveTest` and `EndTest` do the rest
  - Checked alone: everything above, dying in the editor, walking, and just before the end, both also over two whole rounds in a row, and a round in `Arena`. The camera kept 2.5 studs or more from the
    room's walls in every direction, with the door open and shut. Phones at 666 x 374 and 705 x 338. No errors
  - Checked with 2 players: everything above, someone in the doorway or running in while it locks, visitors can't push, place or remove parts, only both being Ready shortens the time, who leaves gets
    their money back, and someone waiting in the lobby isn't moved
  - Not checked: gamepad and tablets (task 11), a door that hasn't streamed in, more than 2 players, and a round at its real length: whole rounds were played with a flood of 14 seconds, and
    always ended by Ready instead of the full 120 seconds
  - For task 8: the Test button shows once the raft has a `Testing` attribute, so only set it, to false, if the room has a pool. `RoomController` still has to connect the button and `actions.test` to
    `SetTesting`. `setBuilding(true)` and `setReady` have to look at `Testing` too. `enterRoom` stands people on the `Lid`, 14 studs from the middle, so the pool has to be closed first
- [x] 7. `[review]` Walk around in it. Is the layout easy to find your way in? Should the editor open by itself?
  - Reviewed on 2026-12-31: the layout is easy to find your way in and stays as it is. The editor should open by itself
- [x] 7b. Open the editor by itself when the build phase starts
  - Done when: every player starts a round in the editor, in every round, also if they were dead or still loading when it began. Done, Build and Ready work as before
  - Done on 2026-12-31: `Rounds` calls `RaftBuilder.setBuilding(player, true)` instead of `enterRoom` at the start. The place didn't change for it
  - Checked alone: the editor opened at the start of every round played for 7b and 8, also right after dying in the lobby and without a character. Done, Build and Ready work, and the hint and
    the outline of Build only matter after leaving the editor without a part. With 2 players both start in the editor, in the next round too

## Test pool

- [x] 8. `RaftTests` and `SetTesting`, with `float()` and `restore()` in `RaftBuilder`
  - Done when: light, heavy, full-size and loose rafts float as they do in the flood, with the player's weight on them. After ten tests in a row every part is
    exactly at its `Offset`
  - Ending a test by running out of time, dying and leaving the game all leave the pool closed and nobody under the floor
  - With 2 players: a visitor on the raft or in the water ends up beside the pool
  - Done on 2026-12-31. Running it showed no bugs. The place didn't change for it
  - Server: `RaftTests` (`setOwner(area, player)`, `finish(player)`, `start`), and `float` and `restore` in `RaftBuilder`. Remote `SetTesting`. Client: the Test button, `actions.test` and
    "Back to building" in `RoomController`
  - Floating, as the average height of the raft's middle over the water, with the owner on board, in the pool and then in the flood with the normal `RiseSeconds`:

    | Raft | Pool | Flood |
    | --- | --- | --- |
    | Last Resort (light) | 0.53 | 0.63 |
    | Kitchen Nightmare (heavy) | 1.09 | 1.15 |
    | Ring of 12 Dock Floats, 24 x 24 (full-size) | 0.45 | 0.44 |
    | 4 loose parts | 0.37 | 0.41 |

    In the flood the owner of Last Resort had fallen off, so that one is without their weight.

  - Checked alone: after ten tests in a row every part exactly at its `Offset`, no welds left, and the pad, `Lid` and grid as they were. The same after a part was put in the hallway and another fell
    out of the world, which could still be sold. Money and part count stay the same. 12 seconds in the pool cost no health, and swimmers can climb out
  - Dying in a test ends in the editor with the pool closed. Test works from a hallway and takes Ready back, and does nothing without a part or while dead
  - The end of the phase: in a test, Test at 0.3 and 0.01 s before it (the last may have come too late to count), Back to building at 0.04 s, and both pressed every frame through it. Each time the pool was closed and the
    owner on their raft. A raft starts the flood exactly in place, with or without a test, and then settles onto the floor
  - Checked with 2 players: visitors on the pad when it opened, on the raft, and in 5 places in the water all end up beside the pool. Nobody is under the floor when time runs out or the owner
    leaves during a test. Locking the door during a test puts the visitor in the hallway. Two tests at once don't affect each other
  - A whole round in `Arena`: no Test or Door button, `SetTesting` does nothing, no errors. Phone at 666 x 374 looks right, in the editor and in a test
  - Not checked: gamepad and tablets (task 11), lag, more than 2 players, and the Dock Fortress, as my copy of it missed 4 parts
  - For task 12: a 7 studs high stack is too low to jump over the walls (12 high) from. By the numbers about 12 would do, which would let a player into a locked room. Rafts there stay
    hidden. That comes from walking on rafts in task 6, not from the pools
- [x] 9. Watch the cost with several rafts testing at once, against the same rafts in the flood
  - Measured on 2026-12-31 in a playtest: copies of the example rafts (151 parts in 16 rafts) in the 16 open pools, then in the flood at its highest. All were simulated by the server, which
    is the worst case, as players' machines normally take their own. `Stats.PhysicsStepTimeMs` and `HeartbeatTimeMs`, three times 10 seconds each after 12 seconds to settle

    | Rafts | Physics, pools | Physics, flood |
    | --- | --- | --- |
    | 0 | 0.2 ms | 0.2 ms |
    | 8 | 1.2 ms | 1.3 ms |
    | 16 | 1.7 to 1.9 ms | 1.9 ms |

  - Physics includes `WaveMotion`. Heartbeat stayed under 0.1 ms, and the server at 60 fps. So tests cost no more than the flood, and nothing was optimized
  - Not measured: players' machines, phones, a live server, and the moment when many pools open at once

## Finish

- [x] 10. All tests in `tests/`, and `rojo build`
  - Run on 2026-12-31 after task 9: all 9 files in `tests/` pass, `rojo build` and `lune run balance rounds` work, and `Config` has no test values in it
- [ ] 11. Touch and gamepad with the device simulator: every button, in the editor and out of it
  - Checked on 2026-12-31, except for pressing the buttons of a gamepad, so this stays open. **Float has to be saved by hand.**
  - Touch, with simulated touches from `UserInputService:CreateVirtualInput()` (`SendTouch`), at 666 x 374, 359 x 718 and 1179 x 819: all buttons in the editor, walking, in a test and in the hallway, with and
    without a part. All do what they say. Tapping Door with a part in hand, or one marked for removal, changes nothing on the raft. Also laid out at 374 x 666 and 819 x 1179
  - Keyboard: B, G, F and R (`SendKey`) in every state, R still only turns and X only removes in the editor, and none of them do anything while typing in the chat. Clicking Door with a part in hand places nothing
  - `Arena`: no Test, Door or marker, and G and F do nothing. Build, Done and Ready work with touch and keys. Three short rounds in `ArenaHallways` after the changes, no errors
  - Fixed in the place: Done in `BuildGui` is now made like the other buttons (`Label`, `Key`, a list layout), as its hint touched the word, and "DPadUp" covered it. `RoomGui.Top` is 8 pixels
    wider, as "Ready ✓" jumped to a second row on phones 359 wide
  - Fixed in code: the door marker could cover the thumbstick and jump button (`BuildGui.getControlsHeight`). Leaving the editor with Done selected left it selected while hidden, which
    would have kept the D-pad from working (`BuildGui.deselectIn`)
  - Gamepad: Studio's Controller Emulator connects one, but its window stays empty here and it sends nothing, and the other tools can't send gamepad buttons. Checked with it connected: the hints
    change to DPadUp, DPadDown, L2 and X and back, the right actions are on in the editor and while walking, and none share a button with `BuildInput`, the gun controls or the camera. Roblox's `CharacterContext`
    has unused ability actions on the same buttons, which don't block ours
  - Not checked: pressing any button on a gamepad, a real phone, and standing inside someone else's room
- [ ] 12. `[review]` Play it with friends. Settle what is under "Not decided yet", and whether hallways stay
- [ ] 13. If they stay: update `CLAUDE.md` (private building, the build time, what an arena needs, code layout, testing table), copy the new
      measurements to `balance/Place.luau`, look at pay again, decide what happens to the first arena, and plan the same for the lagoon map
