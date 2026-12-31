# Drained lagoon map: design

Concept, with a 3D view: <https://claude.ai/artifact/GbRJwsVqq37AvYDhQfffhn>

A tropical atoll. A cargo ship is wedged in the only gap in the reef, and the lagoon behind it has
dried out. Players build on the sea floor, then the sea pours back in past the ship.

This is a **prototype**: layout, scale, look and a playable round. Models that need Blender are simple
stand-ins for now, listed in [blender-meshes.md](blender-meshes.md) for a later pass.

## Where it lives

- `maps/drained-lagoon/DrainedLagoon.rbxl`: a separate local place, never published. It started as a copy
  of `float.rbxl`, so it has the whole game in it and rounds can be played.
- `maps/drained-lagoon/*.luau`: the scripts that make the terrain, so it can be made again in Float,
  as terrain can't be copied like parts can.
- **Don't change `src/`** for this. It syncs into the open Float place. For playtests, change `Config` in the
  prototype place only, and put it back.

It uses the same coordinates as the arena in Float, so moving it over needs no offsets.

## Fixed measurements

Offsets are from the middle of the lagoon, which is **(280, 0, 18)** in the world. East is +X.

| Thing | Value |
| --- | --- |
| `Arena.WaterVolume` | 200 x 28 x 204 at (280, 14, 18). Don't touch: it sits on the 4-stud grid |
| Sea level, inside when full and outside always | Y 28 |
| Build areas | 16, 24 x 24, tops at Y 1, at offsets -66, -22, 22, 66 on both axes. Don't touch |
| Ridges (`RoomWalls`) | 12 high, 4 thick, on lines at offsets -88, -44, 0, 44, 88. Don't touch |
| Ring of land | about Y 36 at its highest |
| Lobby deck | 48 x 64, top at Y 36, middle at (152, 34, 18). `SpawnLocation` stays where it is |

## Rules

1. **Collisions are plain boxes.** Keep the wall boxes, floors, barriers and deck, but invisible where
   something covers them. Everything decorative is anchored with `CanCollide`, `CanTouch` and `CanQuery`
   off. `BuildCamera` treats anything in `Arena` that collides as a wall.
2. **Nothing dry within reach.** The only land inside the invisible walls is the floor. The walls go up well
   past the ring, on all four sides.
3. **No straight edge of water.** Rock or the ship's hull has to hide the edge of `WaterVolume` at every
   height from 0 to 28, corners included.
4. **The rock stays behind the walls.** Terrain always collides and would snag rafts, so the invisible walls
   move in to offset 96 (X) and 98 (Z), with slanted ones across the corners, and the rock starts there.
5. **No solid terrain above Y 0 near the middle.** `WaveMotion` reads the water level in the column at the
   middle of the lagoon.
6. **Nothing in the arena moves during a round.** The ship giving way is only water, spray, sound and
   camera shake.
7. **Keep it cheap.** Aim for under 1,500 new parts. Reuse meshes, and turn off `CastShadow` on small things.

## Parts of the map

New things go in `Workspace.Arena.Scenery`, in one folder each: `Ridges`, `Coral`, `LagoonFloor`, `Ship`, `Wreckage`,
`Palms`, `BeachBar`, `Leaks`. Stand-ins for Blender models have the attribute `MeshNeeded`, set to their name in the
master list.

- **Water and light:** pale turquoise, much clearer than now, over white sand. Bright afternoon sun and
  light haze that hides the end of the ocean.
- **Ring:** terrain. From inside to outside: a steep reef wall at offset 96 to 100, up to Y 25 to 30, a top at
  about Y 36 some 20 to 40 studs wide with grass patches, then a beach down through sea level about 58 studs
  out, and sea floor to about Y -16. The radius and width wobble so it doesn't look like a box. The concept's
  code has the profile (`PR`), `rin`, `gap` and `spot`.
- **Ocean:** terrain water with its surface at Y 28, about 1,000 studs out from the ring, with a sea floor that
  gets darker with depth. A few islets far away.
- **Lagoon floor:** sand instead of colored concrete, with tide pools, pebbles and coral that don't stick
  up into the build areas or their 24 x 24 x 16 studs of building space.
- **Ridges:** rock and coral around each wall box, up to about 1.5 studs thicker on each side and 1 stud higher.
- **Ship:** east side, bow to stern along Z, about 26 x 32 x 110, listing slightly. In the concept it is 127 out,
  but there `WaterVolume` would end in front of it. Its hull has to be at offset 97 to 100 where it meets sea level,
  so its middle is about 113 out. A bank of sand and rock at its foot fills in below, and rock closes both ends.
- **Beach bar:** the lobby deck, with a thatched roof, a bar, stools, umbrellas and loungers. Keep the
  spawn and the view over the lagoon clear.
- **Wreckage:** containers and shop props (`ReplicatedStorage.PropMeshes`) scattered on the ring by the ship. They
  explain where the raft parts come from.
- **Leaks and flood:** thin leaks past the hull while building. When the flood starts they become
  waterfalls, and water bubbles up in every room. From 14 to 20 s the waterfalls die away. A small client
  script in the place does this, going by tags and `RoundState`, not by names or measurements.

## Moving it to Float later

- `Workspace.Rafts`, `TestPool`, `PropShowcase`, `BuildAreas` and `Baseplate` are where the ocean goes, and would be
  underwater. They have to move or go first.
- Water color, clearness and lighting are for the whole place, not one map. With several maps, something
  has to switch them.
- The flood effects script moves into `src/client`.
