# Drained lagoon map: Blender master list

Every model that needs making in Blender. What to make is in the first table and the notes, and the exact limits, budgets and colors
the build scripts check are in [Build list](#build-list). All are [uploaded](#uploaded-assets), and all are placed in
the prototype. The stand-ins they replaced, and the attribute `MeshNeeded` that marked them, are gone. Sizes are X x Y x Z in studs, and 1 Blender unit is 1 stud.

Offsets are from the middle of the lagoon, (280, 0, 18) in the world.

Roblox allows 20,000 triangles in one mesh. Aim far lower, as the budget is for the whole map.

**Total: 32 meshes for 488 copies in the place.** The list is sorted by priority.

| Priority | Meshes | Copies |
| --- | --- | --- |
| High | 11 | 227 |
| Medium | 12 | 225 |
| Low | 9 | 36 |

The counts match the place. The column "Stand-in now" tells what each one replaced. The bottles are one model in the
place, so they count as 1 copy. `Container`, `Boulder` and `Palm` have 2 or 3 shapes each, and the hull is split
in 3, which aren't counted here. The waterfalls, bubbles and tide pools are effects or flat discs, and need no mesh.

| Name | Where (offset from the middle) | Count | Size X x Y x Z | What it looks like | Collision | Stand-in now | Priority |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ShipHull` | (110, 26, 4.5), Z -54 to 63 | 1 | 27.6 x 39 x 117. Beam 26, deck 32 above the lowest part | Blue cargo ship hull, rust red below the waterline, white line between them, white band on top. Raised bow with a raked stem, square stern, open hold, rust streaks, 3 cracks with plates bent outward. See the notes | None | `Ship.Hull`, 62 parts | High |
| `ShipBridge` | (108, 54, -38) | 1 | 28 x 33 x 18.5, with wings and mast. House 20 x 18 x 16 | White, 3 floors with bands of dark windows, wheelhouse with wings out to both sides, orange-red roof, radar mast | None | `Ship.Bridge`, 18 parts | High |
| `Container` | On deck, Z -28 to 20, Y 37 to 59. Washed up on the ring at both ends of the ship, and 2 further around | 16 on the ship, 8 on the ring | 7.2 x 6.6 x 15.1 | Shipping container with corrugated sides and doors on one end. One mesh, reused in red, blue, yellow, green, white and purple, so keep its texture near white. Best with a dented version too | None | `Ship.Container1` to `16`, 1 or 3 parts each, and `Wreckage.Container`, 3 parts each | High |
| `RidgeA` | Over the 40-stud wall boxes, on lines at -88, -44, 0, 44, 88 on both axes | 13 | 42 x 13.2 x 7.6 | Craggy reef rock, long and narrow, tan to brown with some pink patches. Rough top, wider at the foot | None. Hides a `RoomWalls.Wall` box, 40 x 12 x 4 | `Ridges.RidgeA`, 1 union | High |
| `RidgeB` | Same | 13 | 42 x 13.2 x 7.6 | Same rock, other shape | Same | `Ridges.RidgeB`, 1 union | High |
| `RidgeC` | Same | 14 | 42 x 13.2 x 7.6 | Same rock, other shape | Same | `Ridges.RidgeC`, 1 union | High |
| `RidgePost` | Where the ridges meet or turn, at -88, -44, 0, 44, 88 on both axes | 25 | 8.4 x 13.3 x 8.4, round | Stump of the same rock, covering the ends of 2 to 4 ridges | None. Hides a `RoomWalls.Post` box, 4 x 12 x 4 | `Ridges.RidgePost`, 1 union | High |
| `CoralTable` | Ridge tops (40), sides (19), floor (13) | 72 | 2.9 to 5.4 x 1.4 to 2.5 x 2.9 to 5.5 | Flat, slightly tilted plate with a wavy edge, on a short stem. Seen most from above | None | `Coral.CoralTable`, 2 parts each | High |
| `Palm` | On the ring, all around but the ship's gap and the lobby's view, thickest on the outer slopes | 62 | 25 x 32 x 24 at scale 1, from the ground up about 24. Used at 0.82 to 1.24 | Coconut palm: ringed, slightly curved trunk, 10 to 12 drooping leaves in two greens. 2 or 3 shapes would help | None | `Palms.Palm`, 2 trunk cylinders and 2 leaf unions | High |
| `ThatchRoof` | Over the bar, (-152, 47, 0). World X 113 to 143, Z 0 to 36 | 1 | 30.4 x 22.6 x 36.4, with posts. Roof alone from Y 46 to 58.6 | Two-tier thatched roof with ragged straw edges, on 4 dark wood posts with beams | None. The 2 posts on the deck have invisible boxes, 1.2 x 11 x 1.2 | `BeachBar.ThatchRoof`, 20 parts | High |
| `BarCounter` | (-153, 36, 0), just behind the deck's west rail | 1 | 3.2 x 3.8 x 25.6 | Wood or bamboo bar with a pale top and a teal band | None. Behind an invisible rail | `BeachBar.BarCounter`, 3 parts | High |
| `ShipFunnel` | (107.5, 62, -44.5), on the back of the bridge | 1 | 6.3 x 14.6 x 7.2 | Orange with a white band and black cap, leaning back 5°, thin exhaust pipe | None | `Ship.Funnel`, 4 parts | Medium |
| `ShipCrane` | (108, 54, 20.5), foot at Z 33.5 | 1 | 5.2 x 28.4 x 29.6 | Yellow deck crane: round pedestal, cab, lattice boom pointing at the stern 28° up, cable and hook. The cable hangs straight down in the world, not with the list | None | `Ship.Crane`, 13 parts | Medium |
| `Boulder` | At the foot of the ship: X 94 to 96, Z -31 to 33, Y -2 to 8. Small ones on the lagoon floor, between the ridges and the build areas | 8 at the ship, 11 on the floor | Ship: 4 to 5 x 3.5 to 9 x 5 to 9. Floor: 2 to 3.2 x 1.9 to 3.3 x 2 to 3.3, partly buried | Rough reef rock, tan to brown, with some coral. 2 or 3 shapes, turned and scaled | None | `Ship.Boulder1` to `8` and `LagoonFloor.Boulder`, 1 part each | Medium |
| `CoralBranch` | On the floor along the ridges (31), their sides (7) and tops (4) | 42 | 1.6 to 4.2 x 1.8 to 4.3 x 2.1 to 4.5 | Branching coral, thick stubby fingers from one foot | None | `Coral.CoralBranch`, 4 parts each | Medium |
| `CoralBrain` | Ridge tops (34), sides (14), floor (12) | 60 | Ball 2.6 to 4.5 across, partly sunk | Low dome with winding grooves. Only the dome needs making | None | `Coral.CoralBrain`, 1 part each | Medium |
| `CoralTube` | Floor (24), ridge tops (2) | 26 | 1.4 to 3.2 x 1.8 to 4.2 x 1.4 to 3.3 | 3 upright tubes of different heights, open at the top | None | `Coral.CoralTube`, 3 parts each | Medium |
| `Bush` | On the ring, near grass and the rim | 44 | About 9.4 x 6.6 x 7.9 at scale 1. Used at 0.55 to 1.05 | Low tropical plant, broad pointed leaves from one foot | None | `Palms.Bush`, 1 union | Medium |
| `BarShelf` | (-163, 36, 0), behind the counter | 1 | 2.3 x 7.5 x 22 | Cabinet with two shelves above and a plank back | None | `BeachBar.BarShelf`, 4 parts | Medium |
| `BarStool` | Along the counter, X 129.35 in the world | 7 | 1.35 x 2.7 x 1.35 | Round seat in coral or yellow on a white leg | None | `BeachBar.BarStool`, 2 parts each | Medium |
| `Umbrella` | On the deck, (-131 and -115, 36, -22.5 and 22.5) | 4 | About 11 across x 10.5. Placed at 0.85, to clear the string lights | Beach umbrella with 8 panels, white pole. Coral, yellow, teal and orange | None | `BeachBar.Umbrella`, pole and 1 union | Medium |
| `Lounger` | 2 at each umbrella, 3.2 to each side | 8 | 6.8 x 2.8 x 2.3 | Wooden sun lounger with a white cushion and raised, colored back | Invisible box, 6 x 1.2 x 2.3 | `BeachBar.Lounger`, 3 parts each | Medium |
| `DeckRail` | On all 4 sides of the deck, except at the bar | 12 | 16 x 3.5 x 0.5 | White wooden railing, 2 posts and 2 thin rails, very open | None. The invisible `Rail` boxes collide | `BeachBar.DeckRail`, 4 parts each | Medium |
| `ShipForemast` | (109, 53, 44), on the raised bow | 1 | 6 x 16 x 5.9 | White pole with a yard and light, winch at its foot | None | `Ship.Foremast`, 3 parts | Low |
| `ShipLifeboat` | (97, 46, -38) and (121, 48, -38) | 2 | 2.6 x 2.4 x 9.6 | Closed orange lifeboat, pointed at both ends, on small davits | None | `Ship.Lifeboat`, 3 parts each | Low |
| `Pebbles` | Lagoon floor, between the ridges and the build areas | 14 | 1.6 to 2.3 x 0.6 to 1 x 1.7 to 2.2 | A few small, rounded stones as one mesh | None | `LagoonFloor.Pebbles`, 3 parts each | Low |
| `Starfish` | Same | 4 | 1.9 x 0.2 x 1.9 | Orange or red starfish with 5 arms | None | `LagoonFloor.Starfish`, 5 parts each | Low |
| `Shell` | Same | 8 | 0.7 x 0.7 x 0.7, about half buried | Pale pink spiral or fan shell | None | `LagoonFloor.Shell`, 1 part each | Low |
| `BarBottle` | On the shelves and cabinet. 3 coconuts on the counter are in the same model | 18 bottles, 3 coconuts | Bottles 0.5 to 0.7 x 0.9 to 1.5. Coconuts 0.9 across | Bottles without labels, as 2 or 3 rows in one mesh each. Coconut drinks with straws | None | `BeachBar.Bottles`, 21 parts in 1 model | Low |
| `BarSign` | On the roof edge toward the lagoon, (-137.5, 48.9, 0) | 1 | 0.6 x 3.2 x 9 | Painted board, a setting sun over waves. No words | None | `BeachBar.BarSign`, 4 parts | Low |
| `StringLights` | From the roof's front posts to the deck's east corners | 2 | 33.3 x 10.5 x 15.9 | White pole and a sagging wire with 7 round bulbs. The bulbs stay glowing parts | None | `BeachBar.StringLights`, 12 parts each | Low |
| `Surfboard` | Leaning on the north rail, west end | 3 | 2 x 7.6 x 0.35 | Surfboard with a fin and one stripe | None | `BeachBar.Surfboard`, 1 part each | Low |

## Ship

- **Facing:** bow along +Z, up along +Y, lagoon side along -X. Model it level, with its origin at deck level in the middle of the
  beam, then place all of it with the ship frame in [tasks.md](tasks.md), which adds the list and the bow-up tilt. Sizes in the
  table are before that tilt, and the middles are after it.
- **The lagoon side hides the edge of the water.** At offset X 97.2 to 97.6 at sea level (Y 28), and no further out than 98.5 at Y 14, all the
  way from Z -40 to 40. No holes there: cracks need a dark back wall. So keep the side flat, and only taper it past Z 38 and before Z -46.
  Bilge curves and other shaping have to stay below about Y 10, inside the bank.
- **The ocean side hides where the ocean starts**, at offset X 110. It is at about X 123 at Y 28 now.
- **It must not reach past X 96** below Y 40, apart from a stud or so of bent plates.
- **Cracks go where the leaks are:** (97.57, 23.7, -25.5), (97.56, 24.6, -5.5) and (97.59, 25.1, 19.5), 13, 8 and 15 wide. Leaks fall from there.
- **Land covers the ends** up to Y 31 to 36, past about Z -39 and 39. Detail below that is never seen.
- **Split the hull** into 3 meshes: stern (Z -54 to -14), middle (to 26) and bow (to 63). Then each has its own triangle limit and is drawn only when
  in view. The joints must line up, as gaps would show water.

## Ridges and coral

- **Origin and facing:** a ridge runs along X, its origin at the bottom middle of the wall box (Y 0). Each stand-in's pivot is there
  and already turned, so a mesh with the same origin can take its CFrame. Ridges are turned 0, 90, 180 or 270°, so both
  long sides are seen: make neither one a back.
- **Least size:** solid rock over X -20 to 20, Y 0 to 12 and Z -2 to 2, with at least 0.25 to spare on the sides and top. For the post, -2 to 2
  on X and Z. The wall box is invisible, so a hole would show the next room, not the wall.
- **Most size:** Z -3.8 to 3.8 and Y 13.2. The camera stays 3 studs from the walls, so rock further than that from one gets in its way.
- **Joints:** a ridge runs 1 stud past its box at both ends, to X -21 and 21, and ends inside the post, which reaches 4.2 out from its middle.
  Ends don't need to match. Any piece fits next to any other, either way round.
- **Bottom:** cut flat at Y 0. The sand is at 0.4 to 0.5, so what is below that is never seen.
- **One mesh for each piece**, about 1,500 triangles or fewer, as all 65 can be in view at once. The stand-ins have 430 to 1,460.
- **Coral** has its origin at its foot, up along +Y. On ridge sides, `CoralBranch` and `CoralBrain` lean outward and `CoralTable` stays level, partly in the rock.
  The attribute `Scale` is the size used: at 1, a table is 3.4 across, a dome 2.6, and a branch or tube about 2.5 high.
- **Coral stays below Y 14.3** and within 3.3 studs of the wall box, so rafts and the camera hardly meet it.
- **Colors**, so keep the texture near white: (255, 123, 107), (255, 159, 90), (232, 93, 158), (154, 107, 224), (255, 209, 92) and (79, 208, 184).
  Under water, all but the teal fade a lot.
- Tide pools and damp sand are flat discs, and need no mesh.

## Beach bar, palms and wreckage

- **Origin:** every piece at its foot, in the middle, up along +Y. For `Palm` that is where the trunk meets the ground, and the trunk has to go
  2 studs further down, as the ground slopes. `Surfboard` has it at its lower end.
- **Facing:** the crown of `Palm` leans toward +X, 4 studs out and 20 up at scale 1. Each palm is turned so it leans away from the lagoon or along it, so
  a mesh that leans the same way can take its CFrame. `Lounger` has its feet toward +X, the lagoon, and its back at -X. `DeckRail` runs along X.
  `BarCounter`, `BarShelf` and `BarSign` run along Z, with their front toward +X.
- **Leaves:** no further than 11 studs from the top of the trunk at scale 1, so none reach over the invisible walls or the bar.
- **What has to fit the deck** (48 x 64, top at Y 36, X 128 to 176 and Z -14 to 50 in the world):
  - `DeckRail` is 16 long: 4 on the east side, 3 each on the north and south, and 1 on each side of the bar. Its top stays below Y 39.5, or it blocks the view.
  - The bar is 32 wide between the rails, Z 2 to 34. `BarCounter` can't go east of X 129, and the stools stay west of the spawn pad, at X 130.
  - The front posts of `ThatchRoof` are at X 141.5, Z 3 and 33, just outside the spawn pad (Z 6 to 30). Nothing in the roof hangs below Y 46.
- **Shadows:** only roof, posts, umbrellas, palms and the bodies of containers cast them.
- **Plain parts for good:** the bar's floor and its piles, the boards over the spawn pad, and the corner posts of the rail.
- The props in the wreckage and on the deck (`Cooler`, `BeachBall`, `SwimRing`) are the shop's own meshes, and need no work.

## Build list

`assets/lagoon/scripts/mapkit.py` reads the two tables here, and every mesh is checked against its row. One script for each mesh,
`assets/lagoon/scripts/<Mesh>.py`, run with `build.sh <Mesh> [render-dir]`, writes `assets/lagoon/<Mesh>.blend`, `.glb` and `.json`.
Change the script, never the `.blend`.

- **Limits** are in Studio's axes, from the mesh's origin. A mesh may not reach outside them, and has to fill at least 85% of each.
  Roblox puts a MeshPart by the middle of its bounds, so the `.json` has that middle, `center`, measured from the origin.
- **Axes:** Studio (X, Y, Z) is Blender (X, Z, -Y), so Blender (x, y, z) is Studio (x, z, -y). `S(x, y, z)` in the kit takes Studio's.
- **Color:** `Palette` meshes use the swatches below. `Tinted` ones get their color from a `SurfaceAppearance` in Studio, so they use only the `Tint`
  swatches, which are whites and grays that the color is multiplied by. Things with a colored and a plain half are two meshes
  with the same origin.
- **Must cover** is solid rock with no gap, checked with points on its surface.
- Style: the shop props' chunky low-poly look, flat colors, small bevels on large edges, nothing smaller than about 0.1 studs, no
  words or logos. Watertight pieces, no n-gons, no z-fighting.
- All `Ship` meshes but `ShipLifeboat` share one origin, the ship frame's: deck level, middle of the beam. The hull is split at Z -14 and 30, not
  26, so that the hold and the third crack are in one piece.
- `ShipLifeboat`: origin in the middle of the boat, davits on its -X side. One is at (12, 9.3, -38) in the ship frame, the other at
  (-12, 9.3, -38), turned half round.
- `StringLights`: one mesh for both, as the pole is round. The other one is turned about the pole. Bulbs stay parts.
- `Boulder` and `Container` meshes have their origin in the middle, like the stand-in parts, so they can take their CFrame and size.

| Mesh | For | Limits X | Limits Y | Limits Z | Target tris | Max tris | Color | Must cover |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `ShipHullStern` | `ShipHull` | -14.3..13.4 | -32..3.2 | -54..-14 | 1800 | 3000 | Palette | |
| `ShipHullMiddle` | `ShipHull` | -14.3..13.4 | -32..7 | -14..30 | 2200 | 3500 | Palette | |
| `ShipHullBow` | `ShipHull` | -14.3..13.4 | -32..7.2 | 30..63 | 1800 | 3000 | Palette | |
| `ShipBridge` | `ShipBridge` | -14..14 | 0..33 | -47..-28.5 | 1800 | 3000 | Palette | |
| `ShipFunnel` | `ShipFunnel` | -3.3..3.3 | 17.7..32.5 | -47.5..-40.1 | 350 | 600 | Palette | |
| `ShipCrane` | `ShipCrane` | -2.7..2.7 | 0..28.5 | 6.3..36 | 1400 | 2200 | Palette | |
| `ShipForemast` | `ShipForemast` | -3..3 | 4.5..20.5 | 41.5..47.5 | 400 | 700 | Palette | |
| `ShipLifeboat` | `ShipLifeboat` | -1.9..1.3 | -2.6..2 | -4.8..4.8 | 400 | 700 | Palette | |
| `Container` | `Container` | -3.6..3.6 | -3.3..3.3 | -7.55..7.55 | 500 | 800 | Tinted | |
| `ContainerDented` | `Container` | -3.6..3.6 | -3.3..3.3 | -7.55..7.55 | 600 | 900 | Tinted | |
| `RidgeA` | `RidgeA` | -21..21 | 0..13.2 | -3.8..3.8 | 1200 | 1500 | Palette | -20.8..20.8, 0..12.25, -2.25..2.25 |
| `RidgeB` | `RidgeB` | -21..21 | 0..13.2 | -3.8..3.8 | 1200 | 1500 | Palette | -20.8..20.8, 0..12.25, -2.25..2.25 |
| `RidgeC` | `RidgeC` | -21..21 | 0..13.2 | -3.8..3.8 | 1200 | 1500 | Palette | -20.8..20.8, 0..12.25, -2.25..2.25 |
| `RidgePost` | `RidgePost` | -4.2..4.2 | 0..13.3 | -4.2..4.2 | 500 | 800 | Palette | -2.25..2.25, 0..12.25, -2.25..2.25 |
| `BoulderA` | `Boulder` | -2..2 | -2..2 | -2.5..2.5 | 180 | 300 | Palette | |
| `BoulderB` | `Boulder` | -2..2 | -2..2 | -2.5..2.5 | 180 | 300 | Palette | |
| `BoulderC` | `Boulder` | -2..2 | -2..2 | -2.5..2.5 | 180 | 300 | Palette | |
| `Pebbles` | `Pebbles` | -1.15..1.15 | -0.25..0.6 | -1..1 | 120 | 200 | Palette | |
| `CoralTable` | `CoralTable` | -1.75..1.75 | -0.4..1.25 | -1.75..1.75 | 160 | 250 | Tinted | |
| `CoralBranch` | `CoralBranch` | -1.4..1.4 | -0.4..2.5 | -1.4..1.4 | 280 | 400 | Tinted | |
| `CoralBrain` | `CoralBrain` | -1.3..1.3 | -0.7..0.8 | -1.3..1.3 | 260 | 400 | Tinted | |
| `CoralTube` | `CoralTube` | -1..1.2 | -0.4..2.5 | -1.1..1.1 | 200 | 300 | Tinted | |
| `Starfish` | `Starfish` | -0.95..0.95 | -0.04..0.2 | -0.95..0.95 | 80 | 150 | Tinted | |
| `Shell` | `Shell` | -0.35..0.35 | -0.3..0.4 | -0.35..0.35 | 120 | 200 | Tinted | |
| `PalmA` | `Palm` | -7..15 | -2..25 | -11..11 | 900 | 1300 | Palette | |
| `PalmB` | `Palm` | -7..15 | -2..25 | -11..11 | 900 | 1300 | Palette | |
| `PalmC` | `Palm` | -7..15 | -2..25 | -11..11 | 900 | 1300 | Palette | |
| `Bush` | `Bush` | -4.7..4.7 | -0.5..6 | -4.2..4.2 | 260 | 400 | Palette | |
| `ThatchRoof` | `ThatchRoof` | -15.2..15.2 | 0..22.6 | -18.2..18.2 | 3000 | 4500 | Palette | |
| `BarCounter` | `BarCounter` | -1.5..1.7 | 0..3.8 | -12.8..12.8 | 700 | 1100 | Palette | |
| `BarShelf` | `BarShelf` | -1.05..1.3 | 0..7.5 | -11..11 | 450 | 700 | Palette | |
| `BarStoolLeg` | `BarStool` | -0.6..0.6 | 0..2.4 | -0.6..0.6 | 140 | 220 | Palette | |
| `BarStoolSeat` | `BarStool` | -0.68..0.68 | 2.3..2.75 | -0.68..0.68 | 80 | 130 | Tinted | |
| `BarBottlesLow` | `BarBottle` | -0.6..0.6 | 2.8..4.3 | -9.7..9.9 | 350 | 550 | Palette | |
| `BarBottlesMiddle` | `BarBottle` | -0.6..0.6 | 4.52..6.1 | -9.7..9.9 | 350 | 550 | Palette | |
| `BarBottlesTop` | `BarBottle` | -0.6..0.6 | 6.42..7.95 | -9.7..9.9 | 350 | 550 | Palette | |
| `CoconutDrink` | `BarBottle` | -0.5..0.5 | 0..1.5 | -0.5..0.5 | 140 | 220 | Palette | |
| `BarSign` | `BarSign` | -0.3..0.35 | -1.3..1.9 | -4.5..4.5 | 200 | 350 | Palette | |
| `UmbrellaPole` | `Umbrella` | -5.6..5.6 | 0..10.5 | -5.6..5.6 | 250 | 400 | Palette | |
| `UmbrellaCanopy` | `Umbrella` | -5.6..5.6 | 7.5..10.5 | -5.6..5.6 | 120 | 200 | Tinted | |
| `LoungerFrame` | `Lounger` | -3.53..3.3 | 0..2.6 | -1.15..1.15 | 400 | 600 | Palette | |
| `LoungerBack` | `Lounger` | -3.53..-0.8 | 0.8..2.8 | -1.15..1.15 | 80 | 130 | Tinted | |
| `DeckRail` | `DeckRail` | -8..8 | 0..3.5 | -0.25..0.25 | 140 | 220 | Palette | |
| `StringLights` | `StringLights` | -33.2..0.3 | 0..10.5 | -15.7..0.3 | 300 | 450 | Palette | |
| `Surfboard` | `Surfboard` | -1..1 | 0..7.6 | -0.18..0.8 | 160 | 260 | Tinted | |

The texture is `assets/lagoon/palette.png`, laid out like the shop props' palette. Its first 22 swatches are the
[props' own](../raft-props/design.md#color), in the same places, and these follow:

| Swatch | Hex | For |
| --- | --- | --- |
| RockPale | `#D2AC7E` | Rock, sunlit tops and edges |
| RockTan | `#C4966A` | Rock |
| RockMid | `#B4865E` | Rock, main color |
| RockBrown | `#967254` | Rock, sides and foot |
| RockDark | `#6E5440` | Rock, cracks and undersides |
| RockPink | `#D08A80` | Coral crust on rock |
| RockPinkDark | `#B06C68` | Same, in shade |
| HullBlue | `#266280` | Ship's side |
| HullBlueDark | `#1C4A62` | Strakes, bent plates, winches |
| HullRed | `#B0422E` | Below the waterline |
| HullRedDark | `#8A3426` | Same, worn |
| ShipWhite | `#ECF0F0` | Ship's white paint |
| RustDark | `#68361E` | Rust streaks |
| DeckRed | `#864838` | Ship's decks |
| Glass | `#162E3A` | Windows |
| ShipYellow | `#EEB63A` | Crane, hatches |
| FunnelOrange | `#FF6F48` | Funnel, bridge roof |
| Ink | `#0E141A` | Cables, dark holes |
| LifeOrange | `#FF7A28` | Lifeboats |
| LeafLight | `#71B547` | Upper leaves |
| LeafDark | `#348A48` | Lower leaves |
| LeafYellow | `#A9C452` | Leaf tips, young leaves |
| LeafDeep | `#256B3C` | Undersides |
| Trunk | `#A37A4C` | Palm trunk |
| TrunkDark | `#7E5C3A` | Trunk rings |
| Coconut | `#5E4028` | Coconuts |
| Straw | `#E8C87C` | Thatch, upper |
| StrawMid | `#D6B062` | Thatch, lower |
| StrawDark | `#B08C48` | Thatch, underside and gaps |
| WoodPale | `#F0D9A4` | Counter top |
| WoodLight | `#C4965C` | Shelves, loungers |
| WoodWarm | `#A87443` | Bar front, cabinet |
| WoodDark | `#6B4628` | Posts, beams |
| Teal | `#4FBEB8` | Bar band, sign waves |
| Coral | `#FF6F5E` | Accents |
| SignBlue | `#265C6E` | Sign board |
| SunOrange | `#FFAA46` | Sign sun |
| TintWhite | `#FFFFFF` | Tinted meshes, main color |
| TintLight | `#E6E6E6` | Same, second shade |
| TintMid | `#C4C4C4` | Same, grooves and shade |
| TintDark | `#8E8E8E` | Same, holes and undersides |

## Uploaded assets

All 45 were uploaded on 2026-12-30, once each. `palette.png` is image `103830841972081`. Set it as the `TextureID` of every mesh, as
the uploads don't carry a texture. The part's color doesn't show through it: `Tinted` ones need a `SurfaceAppearance` too, with the palette as
its `ColorMap` and the color wanted as its `Color`. Use the mesh ID for `MeshId`; the model ID is the asset in the owner's inventory.

`ServerStorage.LagoonMeshes` in the map's place has one finished part of each, named as here. Clone those instead of loading the IDs.

| Mesh | Model ID | Mesh ID |
| --- | --- | --- |
| `BarBottlesLow` | `89880632263327` | `133195449598021` |
| `BarBottlesMiddle` | `134397462125276` | `115765964616394` |
| `BarBottlesTop` | `122883025451020` | `103477800733465` |
| `BarCounter` | `82482098420894` | `105551473367543` |
| `BarShelf` | `123990402812579` | `111690024598074` |
| `BarSign` | `124031366112870` | `94374850997297` |
| `BarStoolLeg` | `97198151206616` | `93481158833086` |
| `BarStoolSeat` | `76341492149979` | `129655937707069` |
| `BoulderA` | `78623235473765` | `137407415530560` |
| `BoulderB` | `79821608056195` | `126427350070811` |
| `BoulderC` | `121075253089458` | `129510899320637` |
| `Bush` | `80749674186041` | `127464331445631` |
| `CoconutDrink` | `91175557956738` | `70730961559396` |
| `Container` | `84791043238694` | `95255514310268` |
| `ContainerDented` | `73521818477857` | `127155777892162` |
| `CoralBrain` | `91835863856914` | `112767752093025` |
| `CoralBranch` | `89213545848691` | `104151385874085` |
| `CoralTable` | `79662433749550` | `82690345725373` |
| `CoralTube` | `112982282150910` | `126576396983098` |
| `DeckRail` | `100828545613158` | `117969234300947` |
| `LoungerBack` | `98929067187040` | `102322385327872` |
| `LoungerFrame` | `93688938634781` | `77766033814443` |
| `PalmA` | `128691958170080` | `84313127259581` |
| `PalmB` | `90736992555761` | `75651510401949` |
| `PalmC` | `110304320642682` | `85489295195876` |
| `Pebbles` | `87840241803152` | `138089219380382` |
| `RidgeA` | `84487292426417` | `114900423603215` |
| `RidgeB` | `91056703136157` | `118930160798975` |
| `RidgeC` | `89490125171093` | `109129789545728` |
| `RidgePost` | `108068079660030` | `123532265111365` |
| `Shell` | `103362003128242` | `83143486480504` |
| `ShipBridge` | `105900550978067` | `106295700633137` |
| `ShipCrane` | `125695866299846` | `129753767057868` |
| `ShipForemast` | `125209783129646` | `81059947516714` |
| `ShipFunnel` | `113839525141885` | `85872803970040` |
| `ShipHullBow` | `71915865652493` | `75416531368557` |
| `ShipHullMiddle` | `118361539747312` | `124526324668565` |
| `ShipHullStern` | `81209531170040` | `73642377458816` |
| `ShipLifeboat` | `136597783742797` | `96745347775772` |
| `Starfish` | `81258508103276` | `111521240709503` |
| `StringLights` | `82367294739802` | `108586219539569` |
| `Surfboard` | `75093282944231` | `134487092713994` |
| `ThatchRoof` | `126256971875893` | `113541302731995` |
| `UmbrellaCanopy` | `80546153492481` | `83794703834644` |
| `UmbrellaPole` | `129771638478532` | `131149934632560` |
