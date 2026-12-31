# Drained lagoon map: tasks

Builds [design.md](design.md). Each task lists what it made, for the next one.

## 1. Place, water and land

- [x] Open `maps/drained-lagoon/DrainedLagoon.rbxl` next to Float, not instead of it
- [x] Remove what the prototype doesn't need: `Baseplate`, `PropShowcase`, `TestPool`, `BuildAreas`, example rafts
  - `Workspace.Rafts` stays, empty, as the game waits for it. The empty `Workspace.RaftParts` is gone.
  - The only spawn that worked was `TestPool.TEMP_PoolSpawn`: `Arena.Lobby.SpawnLocation` was turned off, and still is in
    Float. It is on here, or players start at (0, 100, 0), in the ocean.
- [x] Water, sky and light
  - Terrain: `WaterColor` (40, 164, 166), `WaterTransparency` 1 (0.55 since part 3), `WaterReflectance` 0.3. Wave size and speed are untouched, as
    `Config` depends on them.
  - Lighting: `ClockTime` 14.5, `GeographicLatitude` 50, `Brightness` 3.2, `Ambient` (90, 92, 96), `OutdoorAmbient` (112, 116, 122),
    `ColorShift_Top` (255, 240, 210). Atmosphere: `Density` 0.32, `Offset` 0, `Haze` 1.4, `Glare` 0.2, `Color` (205, 236, 245),
    `Decay` (190, 225, 238). The sun comes from the west and south.
- [x] Ring, ocean and sea floor, from scripts saved in `maps/drained-lagoon/`
  - `maps/drained-lagoon/Terrain.luau`, about 8 s to run, settings at the top. It clears all terrain first. How to run it is
    in its first comment. It uses terrain material slots 30 to 41.
  - Terrain surfaces, water too, stand 2 studs outside the cells they fill. The script allows for that.
  - Ground height anywhere: raycast down from Y 200, including only `workspace.Terrain`, with `IgnoreWater = true`.
  - Inner rim Y 32 to 33, top 34 to 36 (38.1 at most, at offset (120, -100)), and level at 34 under the lobby deck and
    a few studs around it. The front edge of the deck, offset -104, is over ground at 33.
  - Gap in the east: ground at Y 2 to 4 between offsets Z -20 and 20, back to full height by about Z 35 to 40.
    Ocean water there starts at offset X 110, so the hull has to cover that.
- [x] Invisible walls moved in, slanted ones in the corners, sand floor
  - `Arena.Basin.Wall*`: 8 boxes, Y 0 to 36, inner faces at offset 96 (X), 98 (Z) and |x| + |z| = 186. `Arena.Barriers.Barrier*`:
    the same from Y 36 to 88, with `CanQuery` off, so shots and cameras ignore them.
  - `Arena.Barriers.LobbyBarrier`: 4 boxes around the deck, Y 40 to 70, above the `Rail` boxes. Rails and pillars are
    invisible now, so the bar can have a railing that is only for looks.
  - Floors are sand and the build areas planks. Their sizes, positions and tags are as they were.
- [x] Check: with the lagoon filled to 28, no straight water edge anywhere except the ship's gap
  - 201,600 rays from inside, Y 0.6 to 27.9. Outside the gap all meet rock, below Y 26.5 always inside `WaterVolume`. Above
    that, a few on each side meet it up to 1.7 studs past its edge, which the 2 studs above cover. No edge shows in
    screenshots at 6, 14, 22 and 28.
  - Open part of the gap, offsets in Z: -15 to 18 at Y 3, -23 to 24 at Y 10, -27 to 28 at Y 18, -29 to 32 at Y 26,
    and up to -46 to 38 at Y 27.5, where the rock is at most 1.5 studs short.
  - Filled to 28 and drained with the same writes as `Flood.luau`: no solid cell changed, and no water was left. The ocean
    and the full lagoon are both at Y 28.00.

## 2. Scenery

- [x] Ship in the gap, sealed at the ends and the foot
  - `Arena.Scenery.Ship`: 150 parts, 53 of them casting shadows. Models `Hull`, `Bridge`, `Funnel`, `Crane`, `Foremast`, 2 `Lifeboat`,
    `Container1` to `16` and `Boulder1` to `8` (rocks in the channel between the outer ridge and the bank).
  - It lists 4.5° toward the lagoon, bow (+Z) up 2°. Ship frame: `CFrame.new(389.5, 39, 18) * CFrame.Angles(math.rad(-2), 0, 0) *
    CFrame.Angles(0, 0, math.rad(4.5))`, with its middle at deck level.
  - The lagoon side of the hull is at offset X 97.2 to 97.6 at sea level and 98.5 at Y 14, where the bank takes over.
  - Leaks, on the cracks in the hull, all facing (-0.997, -0.078, 0.003):

    | Leak | World position | Offset Z | Width |
    | --- | --- | --- | --- |
    | 1 | (377.57, 23.72, -7.48) | -25.5 | 13 |
    | 2 | (377.56, 24.62, 12.50) | -5.5 | 8 |
    | 3 | (377.59, 25.09, 37.50) | 19.5 | 15 |

    The bent plates stick out up to about 1 stud, so start the water at offset X 96.5 or less.
  - `Terrain.luau`: the gap is wider (`GAP_LOW`, `GAP_END` = 0.28, 0.38), and has a bank about Y 10 to 16 high under the ship (`BANK_*`),
    from the invisible wall to about offset X 120. This replaces the gap numbers in part 1: it is now back to full height
    by about Z 39.
  - Check: 237,048 rays from 17 places, aimed at offsets Z -62 to 62, Y 0.5 to 28. None got through, and the furthest hit below sea level was
    offset X 100.1 (rock, Z -62). The edge of the water is at 102. No edge in screenshots at 6, 14, 22 and 28. Drained: 0 wet cells,
    ocean at 28.00.
  - The blue strip along the west ridge, seen from above, is only the shaded top of the gray wall. Coral will cover it.
- [x] Ridges and coral
  - `Arena.Scenery.Ridges`: 65 models of 1 part each, one over each box in `RoomWalls`: 13 `RidgeA`, 13 `RidgeB`, 14 `RidgeC`, 25 `RidgePost`. The
    parts are unions of plain blocks, made in Studio and saved in the place, so nothing is uploaded. The wall boxes are only invisible now.
  - `Arena.Scenery.Coral`: 200 models, 450 parts: 42 `CoralBranch`, 60 `CoralBrain`, 72 `CoralTable`, 26 `CoralTube`. 80 are on ridge tops, no higher than Y 14.3.
  - `Arena.Scenery.LagoonFloor`: 61 models, 137 parts: 8 `TidePool`, 16 `DampSand`, 14 `Pebbles`, 11 `Boulder`, 4 `Starfish`, 8 `Shell`. Pools are painted discs, not
    water, with tops at Y 0.55 to 0.64.
  - 652 parts for all of this, 802 with the ship.
  - Check: nothing in the build areas or the 16 studs above (nearest part 0.15 away), and nothing collides, touches or can be hit by rays. Taking each
    ridge piece away from its wall box leaves nothing, so no wall is uncovered. All 65 boxes are where they were, and 384 of 384 camera casts give the same distances.
  - Seen from pads, the build camera's angle, the lobby, above, and over the water at 14 and 28. Drained: 0 wet cells.
- [x] Lighting: shaded sand looked blue, like water
  - The cause was the blue sky's light (`EnvironmentDiffuseScale` 1) on pale sand. These replace the values in part 1:

    | | Before | After |
    | --- | --- | --- |
    | `EnvironmentDiffuseScale` | 1 | 0.25 |
    | `OutdoorAmbient` | (112, 116, 122) | (162, 148, 128) |
    | `Ambient` | (90, 92, 96) | (100, 94, 86) |
    | `Brightness` | 3.2 | 2.9 |
    | `Basin.Floor` color | (240, 224, 184) | (238, 208, 150) |
    | `Rooms.*.Floor` color | (247, 232, 196) | (248, 218, 162) |
    | `DampSand` color | (226, 206, 160) | (214, 178, 120) |
    | `TidePool.WetSand` color | (206, 180, 128) | (196, 160, 104) |

  - Terrain, atmosphere, sky and the game's own effects are untouched. Water at 28 is a little greener, and still turquoise.
- [x] Beach bar, palms, wreckage
  - `Arena.Scenery.BeachBar`: 207 parts, 23 casting shadows. The bar stands on its own floor west of the deck, X 114 to 128, behind the `Rail` and
    `LobbyBarrier` boxes, so players can't get to it. Its counter is right behind the rail, with 7 stools in front. The roof is over it and the
    west end of the spawn pad, underside at Y 46. Umbrellas, loungers, surfboards and light strings are along the north and south sides.
  - 10 invisible boxes there collide, the only ones in `Scenery`: 2 `PostCollider` and 8 `LoungerCollider`.
  - `SpawnLocation` is where it was and works, but is invisible. `BeachBar.Platform`, 10 boards, covers it. `Deck` is a darker brown.
  - `Arena.Scenery.Palms`: 62 `Palm` (4 parts each) and 44 `Bush` (1 part), 292 parts, 186 casting shadows. The leaves are unions made in Studio,
    saved in the place. None in the ship's gap, and none reach over the invisible walls.
  - `Arena.Scenery.Wreckage`: 8 containers of 3 parts and 54 props from `PropMeshes`, 78 parts, 8 casting shadows. No attributes or tags on the props.
  - 577 parts for these, 1,379 for all of `Scenery`.
- [x] Every stand-in is in `blender-meshes.md`, with its count and measured size
- [x] Check: no water edge at any height, nothing decorative collides, build areas are clear
  - Water edge: from the ray checks above. Terrain, ship and invisible walls haven't changed since, and nothing new is inside the lagoon.
  - All 1,379 parts are anchored, with touch and queries off, and only the 10 boxes above collide. No scripts, tags or `PartId`.
  - Nothing in any of the 16 build volumes. 384 camera casts give the same distances with and without the 10 boxes.
  - Every palm, bush and wreck has its base in the ground.
  - From 9 places on the spawn pad at Y 41, 144 of 162 lines to the ship are clear, and 376 of 450 to the lagoon. The rail blocks most of the rest.
    Lines to the lagoon floor near the deck are also hidden by the deck itself, as before.
  - Playtest: the player spawns on the deck facing the lagoon, walks around, and stops at all four sides. Jumping at the north, east and south sides,
    and from a lounger, doesn't get over. Jumping at the west side wasn't tested. Lagoon dry afterward, 0 wet cells.
  - In the first second after joining, the ring of land wasn't drawn yet, so palms and wreckage seemed to float. It was there a few seconds later.

## 3. Flood and playtest

- [x] Leaks, waterfalls and bubbles
  - `Arena.Scenery.Leaks`: 19 invisible parts, so `Scenery` is now 1,398 parts and the whole place 1,527. `Leak1` to `Leak3` hold 24 beams and
    19 emitters, `Springs01` to `Springs16` 8 emitters each, in the sand around the pads. `Leak2` also has the rush and the groan
    of the hull, from Roblox's sound library (9120550276 and 9116829665). They load and play, but nobody has listened to them yet.
  - `maps/drained-lagoon/LagoonFlood.client.luau` runs them, a copy of `StarterPlayerScripts.LagoonFlood` in the place. It goes by the tags
    `FloodLeak` and `FloodSpring`, `RoundState` and `Config`, and does nothing in an arena without them. Its settings are at the top.
  - `WaterTransparency` is 0.55, not 1 as in part 1. At 1 the full lagoon was brown, with no color of its own.
  - Measured in normal rounds: thin leaks 2.1 wide, 8.2 at 2.5 s, dying from 14 s, gone at 17 to 18 s. Springs stop by 7.5 s. The camera
    shakes 0.09 studs at most for 2.5 s, without turning. It is off with reduced motion, but that wasn't tried.
- [x] Play a round: build camera, privacy, rafts float over the ridges, nobody can reach land
  - One player, with other rafts made by script. Never with more real players, on a phone or with a gamepad.
  - Build: the camera stays in the room, and others' rafts stay hidden until the flood. Leaks show from pad 8 when looking low at the ship,
    but not from the steep camera building starts with, and probably not from rooms far from the ship.
  - Flood: 13 rafts all lifted at 1.3 to 3.4 s and drifted 3 studs at most. None caught on a ridge. Three with a bad shape tipped over.
    Pushed at the walls, corners and ship, all came back.
  - Swimming and jumping at 10 places, and from a floating container at 3, the player got no further than offset 95.9. The walls are at 96 and 98.
    Dodgeballs stay inside too. The bowling ball wasn't tried.
  - Two rounds of normal length: dry, no rafts left, effects back to thin, player on the deck, no errors in the console.
  - No straight edge in 5 player views at 28.
- [ ] Part count and frame rate, compared with Float
  - Not compared: no numbers for Float were found, and it wasn't opened. The rest is measured, on this computer only:

    | View | Draws | Triangles | Shadow draws | Frame |
    | --- | --- | --- | --- | --- |
    | Lobby, looking at the ship | 477 | 310,000 | 310 | 16.7 ms |
    | Pad, where building starts | 77 | 44,000 | 148 | not measured |
    | Pad, looking low across the lagoon | 432 | 323,000 | 377 | 16.7 ms |
    | Full flood, 13 rafts | 358 to 422 | 329,000 to 481,000 | 107 to 388 | 16.7 ms, 17.9 at most |

    16.7 ms is the 60 FPS limit. Drawing takes 2.5 to 4.6 ms of CPU and 0.6 to 1.6 ms of GPU. Memory is about 3.9 GB, but that includes Studio.
  - The largest cost is terrain, 300 to 464 draws at full flood. For shadows it is probably the palms, 186 of the parts that cast them.
  - Shadows are now off on the 16 room floors, 16 build areas, the basin floor and 11 small boulders. What that saves wasn't measured.
- [x] `Config` put back, place saved
  - `Config` and every other script match `src/`. The lagoon is dry, with 0 wet cells.

Known problems:

- **Water is drawn in patches while it rises.** Seen from above the deck, with the camera still: at a level of 9.5 some rooms on the south side still
  looked dry, and at 19 part of that side did. From high up at 15.4, the far half was dry. It is right once the lagoon is full.
  - Only the picture is wrong: `Level`, floating and the terrain on the server are right.
  - The cause looks like `STEP_SECONDS` in `src/server/Flood.luau`, 0.2 s. A copy of its writes was tried once at each speed, from high up: at 0.4 s
    one row of rooms was still missing, and at 0.6 s none. Removing all rock near the lagoon also cured it at 0.2 s, but
    removing only the rock below Y 0, or the land further out, did not.
  - Slower steps have to be checked with rafts, as the engine's own floating goes by the drawn water.
- In the first second after joining, the land may not be drawn yet. From 0.9 s on all of it had loaded, so streaming settings were left alone.

Suggestions:

- Fewer palms casting shadows, if phones are slow.
- A lower wall or a higher start for the build camera, if the leaks should be seen while building.

## 4. Look it over

- [x] `[review]` The prototype, and the mesh list before any Blender work
  - The user asked for all the meshes to be made on 2026-12-30.

## 5. Meshes in Blender

45 meshes for the 32 names in the list, as some are split or have several shapes. All come from scripts in `assets/lagoon/scripts/`, checked against the
[build list](blender-meshes.md#build-list). They run without a window, so several can be worked on at once.

- [x] Kit, palette and build list: `mapkit.py`, `build.sh`, `scene.py` (several meshes in one render), `assets/lagoon/palette.png`
- [x] Ship's hull: `ShipHullStern`, `ShipHullMiddle`, `ShipHullBow`
  - Rings of vertices at Z -14 and 30 are identical on both pieces. 11,935 rays from the lagoon side all hit the hull at X -14.3 to 0.
  - The deck is at Y 0, where the stand-in's was at 0.2: lower the containers on it by about 0.3. The leaning one at Z 12.4 reaches Z 19.9, past the coaming
    at 18.5, so check it.
- [x] On the ship: `ShipBridge`, `ShipFunnel`, `ShipCrane`, `ShipForemast`, `ShipLifeboat`, `Container`, `ContainerDented`
  - The containers are 7.2 x 6.6 x 15.1 with doors at +Z. The stand-in body is 7 x 6.4 x 15, so keep the mesh's own size.
  - `ContainerDented` is caved in on -X, so turn that side to the lagoon. Others can stand on it.
- [x] Rock: `RidgeA`, `RidgeB`, `RidgeC`, `RidgePost`, `BoulderA`, `BoulderB`, `BoulderC`, `Pebbles`
  - Every ridge and post covers its wall box. Tops are at Y 12.3 to 13.2 and sides 2.3 to 3.8 out, so coral has to be seated again with raycasts.
  - Posts can be turned any way, which hides that they are all the same. The ends of ridges are plain and only look right inside a post.
- [x] Coral and floor: `CoralTable`, `CoralBranch`, `CoralBrain`, `CoralTube`, `Starfish`, `Shell`
  - `CoralBranch` is a little darker than the others. The plain skirt of `CoralBrain`, below Y 0, has to be in the rock or sand.
- [x] Plants: `PalmA`, `PalmB`, `PalmC`, `Bush`
  - No leaf is further than 10.83 from the top of the trunk at scale 1, so 13.4 at 1.24: check large palms against the invisible walls.
- [x] Bar: `ThatchRoof`, `BarCounter`, `BarShelf`, `BarStoolLeg`, `BarStoolSeat`, `BarBottlesLow`, `BarBottlesMiddle`, `BarBottlesTop`, `CoconutDrink`, `BarSign`
  - Places, from (128, 36, 18): roof (0, 0, 0), counter (-1, 0, 0), shelf (-11.2, 0, 0), bottles (-11, 0, 0), sign (14.5, 12.6, 0), stools at X 1.35, coconuts at
    (-0.8, 3.8, -8, -0.5 and 7).
  - The sign stands on the thatch, in front of two short props that are part of the roof.
- [x] Deck: `UmbrellaPole`, `UmbrellaCanopy`, `LoungerFrame`, `LoungerBack`, `DeckRail`, `StringLights`, `Surfboard`
  - The second `StringLights`, at Z -12.6 in the world, is turned 50.46° about its pole. Both wires then end at the roof's front posts.
- [x] Check them together: hull joints, ridges against posts, bar and ship as a whole
  - All 45 pass a clean rebuild, and every `.glb` came out byte for byte the same.
  - 33,364 triangles in all meshes, about 267,000 with every copy placed. The most: palms 68,000, ridges and posts 64,000, corals 64,000.
    Almost all are over their target and under their max.
  - Seen together only in Blender then. For Studio's light, see the last task.
- [x] `[review]` The looks, before anything is uploaded, as uploads are permanent
  - The user asked for the upload on 2026-12-30.
- [x] Upload, and record the IDs in `blender-meshes.md`
  - Uploaded with Float open: the map's place isn't published, so it couldn't upload. The IDs load there.
  - `ServerStorage.LagoonMeshes` in the map's place has a template of each: textured, white, anchored, at its own size, with collision, touch and queries off.
    Shadows are on, so turn them off for what shouldn't cast them. Tinted ones need a `SurfaceAppearance`, see the last task.
  - To place one: clone it, then `PivotTo(origin)`, as its pivot is the mesh's origin. If scaled, set `Size` and then `CFrame = origin * CFrame.new(Center * scale)`.
    `Center` is an attribute, the middle of the mesh measured from its origin. The pivot doesn't follow `Size`, so set `PivotOffset = CFrame.new(-Center * scale)` too.
  - Checked against the `.glb` files: sizes, triangles, facing and texture coordinates match for all 45. The 7 ship pieces line up when given the same pivot.
- [x] Swap the stand-ins in the prototype, and seat the coral on the new rock
  - All 488 are done, and no `MeshNeeded` is left. `Scenery` is 691 parts, 167 casting shadows: ridges 65, palms 62, ship 23, bar and deck 9,
    containers on the ring 8. The whole place is 821 parts.
  - Names are as before, but each is now one MeshPart, not a model. Still models: `Ship.Hull` (`Stern`, `Middle`, `Bow`), and in `BeachBar`
    `BarStool` (`Leg`, `Seat`), `Umbrella` (`Pole`, `Canopy`), `Lounger` (`Frame`, `Back`), `StringLights` (`Line` and 7 `Bulb`) and `Bottles`
    (`Low`, `Middle`, `Top` and 3 `Coconut`).
  - **A part's color does nothing on a textured mesh.** Tinted meshes need a `SurfaceAppearance` with `ColorMap` set to the palette and `Color` to the tint. The 258
    placed ones have it, and the same color on the part. Studio made one texture pack for them all by itself, asset `95726228071670`. To make more,
    clone a `SurfaceAppearance` that is already placed and change its `Color`, which makes no new asset.
  - **Rock has the material `Rock`**, not `SmoothPlastic`, which mirrored the sky and drew gray lines along the edges. For the same reason palms and
    bushes have `Grass`, and the roof, counter, shelf and lounger frames `Wood`. Only the shine changes, not the look.
  - Ship: containers on deck are at Y 3.28, 9.86 and 16.44 in the ship frame. A few moved up to 0.4 so that none run into each other or the hold. The leaning one,
    `Container16`, now has its bow end up on the coaming, at 8.6°. Numbers 2, 6 and 16 are dented, and 3 on the ring.
    Lifeboats have their davits toward the house. The crane's cable hangs along the world's vertical.
  - Leaks weren't moved: their water starts 1.1 to 1.9 in front of the hull, or of the dark wall inside the cracks.
  - Ridge posts are turned at random. All 65 wall boxes are covered, with 0.2 to spare: 577,485 points checked, none outside the rock.
  - Coral was seated by working it out from the `.glb` files, not with raycasts. Every foot, and the skirt of every `CoralBrain`, is in rock or sand. None is
    above Y 14.28, or further than 3.32 from a wall box. Most moved less than 2 studs. 13 on the floor moved up to 9 along their ridge, as too
    much of them was inside the wider foot of the new rock. At least a third of each one shows.
  - Water edge: 133,000 rays from 19 places, against the terrain and the hull meshes. None got through. No edge in 3 screenshots at 28. Drained: 0 wet cells.
  - The hull reaches offset X 96.24 at most below Y 40, bent plates included.
  - Nothing new collides, touches or can be hit by rays, so the build camera's distances are as before. The build areas are clear, and there are no scripts or tags.
  - Those 13 have been looked at since. All stand in the sand or the rock, and none float or are swallowed, so none were moved.
  - A chip of the terrain's rock, about 2 studs, sticks out through the hull at about (377, 25, -17), left of the first leak. The terrain wasn't changed.
  - Palms: 20 `PalmA`, 21 `PalmB` and 21 `PalmC`, none next to its own kind. Checked with points all over the meshes: no leaf is over the invisible
    walls (0.35 to spare), the deck (0.55) or the bar's roof, or in the ship. For that, 3 palms were turned by 10 to 60° and 3 bushes moved by 1 to 2 studs.
    Every trunk ends in the ground.
  - Umbrellas are at 0.85 of their size, 9.3 across and 8.9 high. At full size the string lights went through all four, as they did through the stand-ins.
  - Surfboards moved 0.74 toward the rail, so that they rest on it. Bulbs didn't need moving: they sit in the sockets of the new wires.
  - The 10 invisible boxes weren't changed. Posts are 1.1 thick in boxes of 1.2. Loungers stick out of theirs by 0.3 at the feet and 0.4 at the head, and their
    backs stand 1.6 above it, about as with the stand-ins.
  - Nothing in the 16 build volumes, no scripts or new tags, and nothing decorative collides but those 10 boxes.
  - Playtest, `Config` untouched: one round of full length, flooded (17,828 wet cells) and dry after it (0). Jumping at all four sides of the deck, the west
    one too, doesn't get over. No errors from the game's scripts.
    - Lobby, looking at the ship: 450 draws, 377,000 triangles, 16.7 ms. Over the full lagoon: 364 draws, 312,000 triangles, 16.7 ms. Compare part 3.
      The counter for shadow draws showed 0, so those weren't compared.
    - The player was a plain block figure put in by script, and couldn't die. This Studio had lost its own files, see below.

Before the next playtest, **save and reopen the map's place**. Opening Float on 2026-12-30 updated Studio, and that deleted the version the map was still running in.
Until it is reopened, playtests there can't load the player's character. Sounds and many of the game's own meshes don't load either, probably for the
same reason. The lagoon's meshes still show.
