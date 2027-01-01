# Hallways, doors and test pools

Players can leave their room during the build phase, walk the hallways, and visit anyone whose door is
open. They can also try their raft in a pool under the floor of their room. How it works inside is in [design.md](design.md), and the steps are in [tasks.md](tasks.md).
Status: the arena, walking, doors and test pools work (2026-12-31). Touch and gamepad, and playing it with friends, are next. It is an experiment, in a second arena in the Float place, next
to the first one, which doesn't change.

Decided on 2026-12-31:

- **Hallways and doors, not a camera view** of other rooms.
- **The editor opens by itself** when the build phase starts. Players leave it with Done to walk around. (Changed after the first walk
  around: at first they had to press Build.)
- **Players can lock and unlock their own door**, and go out and back in as often as they like.
- **The build phase gets longer.** 20 seconds was only for testing.
- **Players can test their raft** in a small pool that takes the place of the floor in their room.

## Build phase

1. Everyone starts in their own room, with the editor open: the camera and panel there are now. The door is locked.
2. **Done** closes the editor, and the player can walk. **Build** opens it again. They can switch back and forth until time runs out.
3. If a player leaves the editor without having placed a part, the Build button stands out and a line of text says to press it.
4. Pressing Build anywhere takes the player back to their own room first. It is also the way home for anyone who is lost.
5. Nothing locks in the raft early. Parts and guns can be changed or sold until the phase ends.
6. The phase lasts 120 seconds. **Ready** says a player doesn't need more time. Once everyone is ready, the time left drops to
   10 seconds. Ready needs a raft with a part, and going back to building or testing takes it back.
7. When the phase ends, everyone is put on their own raft, wherever they are.

Done and Ready are separate on purpose. If Done counted as ready, the last player to leave the editor would start the countdown
for everyone who had just gone visiting.

## Doors

1. A **Door** button shows whether the door is locked or open, and switches it. It works in the editor too.
2. Open: anyone can walk in, and everyone can see the raft.
3. Locked: nobody else can walk in, and the raft is hidden from everyone else. The owner can still
   walk through their own door.
4. Locking the door puts visitors out in the hallway.
5. Each door has its room's color, and shows its owner's name and whether it is open, so players can tell where to go.
6. Visitors can only look. They can't move, change or damage a raft, even by standing on it, except during a test.
7. While a player is out of their room, a marker shows where their own door is.
8. Every door is locked again at the start of the next round.
9. Rooms nobody has say "Empty" and stay locked. If a player leaves the game, their door locks and visitors are put out.
10. At each end of the short hallway, a sign lists whose rooms are to the left and right, in their rooms' colors, and which are open.

## Testing the raft

1. **Test** works once the raft has a part, from the editor or while walking.
2. The floor under the raft gives way to water, the raft drops in and floats as it would in the flood, waves
   included. Parts that aren't attached drift off. The player stands on top, so their weight counts too.
3. **Back to building** ends the test, whenever the player likes. The floor returns, every part goes back exactly
   where it was built, and the editor opens.
4. A test costs nothing but time. Nothing is lost or damaged, and the water in the pool doesn't hurt.
5. They can test as often as they like. If time runs out during a test, the raft goes back to how it was built
   before the flood starts.
6. Visitors can watch from the edge, or get on, and then their weight counts as well. Nothing they do lasts, as
   the raft is put back afterwards.
7. Anyone in the pool when the floor returns is put beside it.

## Must stay true

- Works with mouse and keyboard, touch and gamepad.
- The first arena can still be played, by changing one setting.
- Arenas without doors or pools still work. Their rooms are just always private, or have no Test button.
- Rafts still float out over the walls without getting stuck on hallways or doors.

## Not decided yet

The plan uses the first choice in each. All are cheap to change after a playtest.

- **Who an open door lets in:** everyone, or friends only.
- **Build time:** 120 seconds is an estimate: about 60 for 10 parts at 4 to 6 seconds each, and the rest for
  weapons, a test and fixing what it shows. It was 90 before the test pool.
- **Pay per minute:** rounds take about twice as long, so players earn about half as much for each minute they play. Prices
  and pay stay as they are until the build time is settled.

Not included: a reveal of all the rafts before the flood, voting, and hallways in the lagoon map.
