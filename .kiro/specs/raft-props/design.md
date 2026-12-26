# Raft prop meshes

Every mesh the raft props need, with sizes, triangle budgets, colliders and
colors. Prices, health and density are in [requirements.md](requirements.md).
Status: all 62 meshes are modeled, pass the file checks and were uploaded on
2026-12-24. Their sizes, colors and facing were checked in Studio, where they stand
in `Workspace.PropShowcase`. Only batch 1 (`Drum`, `Bathtub`, `Couch`, `Fridge`) has
been float-tested one by one. All of them are used by raft building.

**62 meshes** cover 59 of the 66 new props and 5 existing parts (Barrel,
Pontoon, Crate, Old Door, Pool Float). Barrel, Plastic Drum and Fuel Drum share
one mesh, `Drum`.

These 7 new props stay plain parts and need no mesh: Plywood Sheet, Wooden Beam,
Scaffold Pole, Sheet Metal, Bulletproof Glass, Manhole Cover, Cardboard Box.

## Rules for every mesh

### Size and axes

- Model at **1 Blender unit = 1 stud**.
- The mesh must fill its size box exactly on all three axes, including handles,
  feet and antennas. Studio stretches a mesh to the part's size, so a mesh that
  falls short comes out distorted.
- Blender is Z-up and Studio is Y-up, so the last two numbers swap. Both sizes
  are in the tables.
- The front faces **+Y in Blender** and −Z (front) in Studio. Studio's importer turns
  a glTF half way round, so `propkit.py` turns it on export to cancel that out.
- Round props run along **X**, like Roblox cylinders. Flat ones such as `Tire`
  and `Trampoline` therefore stand on edge until the build system turns them.
- Origin at the center of the size box, with transforms applied.

### Geometry

- One mesh object per prop, watertight, with no zero-thickness faces.
- Quads where possible, triangles otherwise, no n-gons.
- Stay near the target and never go over the max, which is 1.5 × the target
  rounded up to 50. Roblox's own limit is 20,000 per mesh.
- Chunky low-poly style: flat colors, small bevels on large edges, 12 to 16
  sides on large cylinders and 6 to 8 on small ones.
- Leave out any detail smaller than about 0.1 studs.
- No transparency. Windows are open holes or painted on.

Budget check: the targets average 419 triangles, and the finished meshes 479. A
30-prop raft is then about 14k, and 8 such rafts about 115k. The 8 is only an example, since players per
server is undecided.

### Color

- All meshes except `Drum` use one shared texture, `palette.png`: 128 × 128, an
  8 × 8 grid of flat swatches. Shared textures let copies of a mesh draw together.
- Place each face's UVs inside a single swatch, away from its edges.
- `Drum` has no texture, so its color comes from the part: Barrel `#2F6FB5` (as
  now), Plastic Drum `#8CCBE8`, Fuel Drum `#D13B34`.

| Swatch | Hex | Swatch | Hex |
| --- | --- | --- | --- |
| White | `#F2F2EC` | Mustard | `#D9A426` |
| Cream | `#E8DCC0` | Lime | `#8CC63F` |
| Sand | `#C8B07A` | Green | `#3E8E4B` |
| Skin | `#E3A97F` | Olive | `#6F7540` |
| Tan | `#C99A5B` | Sky | `#8CCBE8` |
| Brown | `#7A5230` | Blue | `#2F6FB5` |
| Maroon | `#8C3B2E` | Purple | `#6B4BA3` |
| Rust | `#A4502F` | Pink | `#FF6FAE` |
| Red | `#D13B34` | Steel | `#A9B0B8` |
| Orange | `#F07A24` | Gray | `#6D737B` |
| Yellow | `#F4C531` | Black | `#26282C` |

### Files

- Build script: `assets/props/scripts/<Mesh>.py`, using the shared `propkit.py`.
  `build.sh <Mesh> [render-dir]` checks it against the tables here, then writes the
  two files below, so change the script and not the `.blend`.
- Source: `assets/props/<Mesh>.blend`
- Export: `assets/props/<Mesh>.glb`, mesh only, modifiers applied
- Texture: `assets/props/palette.png`

## Mesh list

Batch 1 is the pilot, batch 2 the most recognizable props, batch 3 the rest.

### Floats (11)

| Mesh | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Collider | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | --- | ---: | --- | --- |
| `BeachBall` | 4 × 4 × 4 | 4 × 4 × 4 | 320 | 500 | Ball | 3 | Red, Yellow, Blue, White | Six color wedges, valve cap flush with the surface |
| `SwimRing` | 1 × 4 × 4 | 1 × 4 × 4 | 400 | 600 | Cylinder | 3 | Pink, White | Torus with four wide stripes |
| `AirMattress` | 4 × 1 × 8 | 4 × 8 × 1 | 350 | 550 | Box | 3 | Blue, Sky | Five long tubes, raised pillow end |
| `MooringBuoy` | 4 × 4 × 4 | 4 × 4 × 4 | 350 | 550 | Ball | 3 | Orange, White | White band around the middle, sunken rope eye at the top |
| `WaterJug` | 3 × 2 × 2 | 3 × 2 × 2 | 300 | 450 | Cylinder | 3 | Sky, Blue | Ribbed body, narrow neck and cap at one end |
| `Drum` | 4 × 3 × 3 | 4 × 3 × 3 | 400 | 600 | Cylinder | 1 | None (see Color) | Two raised rolling ribs, rim at each end, two bung caps |
| `Cooler` | 4 × 2 × 2 | 4 × 2 × 2 | 250 | 400 | Box | 2 | Red, White | White lid, side handles, drain plug |
| `DockFloat` | 6 × 2 × 6 | 6 × 6 × 2 | 250 | 400 | Box | 3 | Black, Gray | Ribbed sides, flat top, corner lugs |
| `TractorTube` | 2 × 7 × 7 | 2 × 7 × 7 | 400 | 600 | Cylinder | 3 | Black | Fat torus, valve stem inside the hole |
| `PoolFloat` | 4 × 1 × 4 | 4 × 4 × 1 | 300 | 450 | Box | 3 | Pink, White | Rounded square ring, two cup holders |
| `Pontoon` | 12 × 4 × 4 | 12 × 4 × 4 | 400 | 600 | Cylinder | 3 | Mustard, Gray | Domed ends, three straps, flat mounting rails |

### Hulls and big pieces (7)

| Mesh | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Collider | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | --- | ---: | --- | --- |
| `Bathtub` | 4 × 3 × 7 | 4 × 7 × 3 | 700 | 1050 | Hollow | 1 | White, Steel | Rolled rim, four claw feet, taps and plughole |
| `Rowboat` | 5 × 2 × 12 | 5 × 12 × 2 | 800 | 1200 | Hollow | 2 | Brown, Tan, Red | Pointed bow, two bench seats, plank lines |
| `Canoe` | 3 × 2 × 12 | 3 × 12 × 2 | 600 | 900 | Hollow | 3 | Red, Tan | Pointed at both ends, two crossbars |
| `HotTub` | 8 × 3 × 8 | 8 × 8 × 3 | 700 | 1050 | Hollow | 3 | Tan, Sky, White | Paneled outside, molded seats, jets, steps |
| `Dumpster` | 6 × 5 × 10 | 6 × 10 × 5 | 600 | 900 | Hollow | 2 | Green, Black | Sloped front, side fork pockets, lid folded back |
| `PhoneBooth` | 4 × 8 × 4 | 4 × 4 × 8 | 700 | 1050 | Hollow | 2 | Red, White, Black | Open window grid, roof sign, phone on the back wall |
| `ShippingContainer` | 8 × 8 × 16 | 8 × 16 × 8 | 1000 | 1500 | Hollow | 2 | Rust, Steel | Corrugated sides, corner castings, one end open |

### Decks (7)

| Mesh | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Collider | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | --- | ---: | --- | --- |
| `Pallet` | 4 × 1 × 4 | 4 × 4 × 1 | 250 | 400 | Box | 2 | Tan | Top slats, three runners, bottom slats |
| `PicnicTable` | 6 × 3 × 6 | 6 × 6 × 3 | 300 | 450 | Box | 3 | Brown | Slatted top, two benches, A-frame legs |
| `PingPongTable` | 5 × 1 × 9 | 5 × 9 × 1 | 200 | 300 | Box | 3 | Green, White, Gray | White lines, low net, folded legs underneath |
| `DockSection` | 6 × 1 × 12 | 6 × 12 × 1 | 400 | 600 | Box | 3 | Tan, Brown | Cross planks, side beams, four cleats |
| `GarageDoor` | 10 × 1 × 8 | 10 × 8 × 1 | 350 | 550 | Box | 3 | White, Gray | Four panel rows, one handle, side rails |
| `Mattress` | 5 × 1 × 7 | 5 × 7 × 1 | 250 | 400 | Box | 2 | Cream, Sky | Rounded edges, piping, shallow tufts |
| `Trampoline` | 1 × 8 × 8 | 1 × 8 × 8 | 500 | 750 | Cylinder | 3 | Black, Blue, Steel | Mat, padded rim, short legs behind the mat |

### Furniture (10)

| Mesh | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Collider | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | --- | ---: | --- | --- |
| `Couch` | 8 × 3 × 3 | 8 × 3 × 3 | 600 | 900 | Box | 1 | Olive, Brown | Three seat cushions, back, two arms, short feet |
| `Armchair` | 3 × 3 × 3 | 3 × 3 × 3 | 450 | 700 | Box | 3 | Maroon, Brown | Wide arms, one cushion, buttoned back |
| `WoodenChair` | 2 × 4 × 2 | 2 × 2 × 4 | 250 | 400 | Box | 3 | Brown | Four legs, slatted back |
| `OfficeChair` | 2 × 4 × 2 | 2 × 2 × 4 | 600 | 900 | Box | 3 | Black, Gray | Five-spoke base, casters, armrests |
| `ParkBench` | 6 × 3 × 2 | 6 × 2 × 3 | 350 | 550 | Box | 3 | Green, Black | Wood slats, cast side frames |
| `Desk` | 6 × 3 × 3 | 6 × 3 × 3 | 300 | 450 | Box | 3 | Brown, Steel | Three drawers on one side, knee hole |
| `Bookcase` | 4 × 7 × 1 | 4 × 1 × 7 | 400 | 600 | Box | 3 | Brown, Red, Blue | Four shelves with blocks of books |
| `Wardrobe` | 4 × 7 × 3 | 4 × 3 × 7 | 300 | 450 | Box | 3 | Brown, Steel | Two doors, handles, crown trim, feet |
| `BedFrame` | 5 × 2 × 7 | 5 × 7 × 2 | 350 | 550 | Box | 3 | Brown | Headboard, footboard, slats |
| `Piano` | 6 × 5 × 3 | 6 × 3 × 5 | 600 | 900 | Box | 2 | Black, White | Upright case, raised black keys, pedals |

### Appliances (8)

| Mesh | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Collider | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | --- | ---: | --- | --- |
| `Fridge` | 3 × 7 × 3 | 3 × 3 × 7 | 350 | 550 | Box | 1 | White, Steel | Freezer and fridge doors, two handles, rounded edges |
| `ChestFreezer` | 6 × 3 × 3 | 6 × 3 × 3 | 250 | 400 | Box | 3 | White, Gray | Overhanging lid, front handle, vent |
| `WashingMachine` | 3 × 4 × 3 | 3 × 3 × 4 | 400 | 600 | Box | 3 | White, Steel, Black | Round front door, dial, drawer |
| `Stove` | 3 × 4 × 3 | 3 × 3 × 4 | 500 | 750 | Box | 3 | White, Black, Steel | Four burners, oven door and handle, knobs |
| `VendingMachine` | 4 × 7 × 3 | 4 × 3 × 7 | 450 | 700 | Box | 2 | Red, Black, Sky | Painted window with rows of drinks, buttons, slot |
| `ArcadeCabinet` | 3 × 7 × 3 | 3 × 3 × 7 | 450 | 700 | Box | 2 | Purple, Black, Yellow | Side profile, screen, joystick, marquee |
| `Toilet` | 2 × 3 × 3 | 2 × 3 × 3 | 600 | 900 | Box | 2 | White, Steel | Tank, open bowl, seat, flush lever |
| `OldTV` | 3 × 3 × 3 | 3 × 3 × 3 | 350 | 550 | Box | 2 | Brown, Black, Gray | Bulged screen, two knobs, antenna inside the box |

### Walls and armor (6)

| Mesh | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Collider | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | --- | ---: | --- | --- |
| `RoadSign` | 4 × 4 × 1 | 4 × 1 × 4 | 200 | 300 | Box | 3 | Yellow, Black, Steel | Diamond sign, black border and arrow, back brackets |
| `ChainLinkFence` | 8 × 6 × 1 | 8 × 1 × 6 | 600 | 900 | Box | 3 | Steel | Pipe frame, chunky modeled wire at 1 stud spacing |
| `CarDoor` | 4 × 4 × 1 | 4 × 1 × 4 | 450 | 700 | Box | 3 | Blue, Black, Steel | Open window, handle, side mirror, inner panel |
| `Sandbags` | 6 × 2 × 2 | 6 × 2 × 2 | 500 | 750 | Box | 3 | Sand | Two offset rows of sagging bags |
| `ConcreteBarrier` | 8 × 3 × 2 | 8 × 2 × 3 | 150 | 250 | Box | 2 | Gray, Yellow | Sloped sides, chipped corners, lifting slots |
| `BlastDoor` | 8 × 8 × 1 | 8 × 1 × 8 | 600 | 900 | Box | 2 | Steel, Yellow, Black | Hazard stripes, central wheel, locking bars |

### Frames and connectors (4)

| Mesh | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Collider | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | --- | ---: | --- | --- |
| `SteelIBeam` | 12 × 1 × 1 | 12 × 1 × 1 | 100 | 150 | Box | 3 | Rust | I profile, bolt holes painted on |
| `Ladder` | 2 × 10 × 1 | 2 × 1 × 10 | 250 | 400 | Box | 3 | Steel | Two rails, nine rungs |
| `CableSpool` | 4 × 6 × 6 | 4 × 6 × 6 | 400 | 600 | Cylinder | 2 | Tan, Brown | Two plank discs, narrower core, center hole |
| `Truss` | 8 × 2 × 2 | 8 × 2 × 2 | 450 | 700 | Box | 3 | Steel | Four chords with diagonal bracing |

### Junk and hazards (9)

| Mesh | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Collider | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | --- | ---: | --- | --- |
| `Tire` | 1 × 4 × 4 | 1 × 4 × 4 | 500 | 750 | Cylinder | 2 | Black, Gray | Blocky tread, sidewall lip, open center |
| `TrafficCone` | 2 × 3 × 2 | 2 × 2 × 3 | 150 | 250 | Box | 2 | Orange, White | Square base, two white bands |
| `TrashCan` | 4 × 3 × 3 | 4 × 3 × 3 | 400 | 600 | Cylinder | 3 | Steel | Vertical ribs, domed lid, two handles |
| `ShoppingCart` | 3 × 4 × 5 | 3 × 5 × 4 | 900 | 1350 | Box | 2 | Steel, Red | Chunky wire basket, handle, four wheels |
| `Watermelon` | 2 × 2 × 2 | 2 × 2 × 2 | 250 | 400 | Ball | 2 | Green, Lime | Jagged stripes, stem |
| `GardenGnome` | 1 × 2 × 1 | 1 × 1 × 2 | 500 | 750 | Box | 2 | Red, Blue, White, Skin | Pointed hat, beard, round belly |
| `PropaneTank` | 4 × 2 × 2 | 4 × 2 × 2 | 400 | 600 | Cylinder | 2 | White, Red, Steel | Domed ends, valve, collar, foot ring |
| `Crate` | 3 × 3 × 3 | 3 × 3 × 3 | 300 | 450 | Box | 3 | Tan, Brown | Framed edges, diagonal brace on each side |
| `Door` | 4 × 1 × 7 | 4 × 7 × 1 | 250 | 400 | Box | 3 | Maroon, Steel | Four panels, knob on both faces, hinges |

## Colliders

- **Box, Cylinder, Ball:** one simple shape that matches the prop's size. Holes
  in rings, tires and fences are solid to touch.
- **Hollow:** a floor and walls 0.5 studs thick, so players can get inside.

Hollow props need a **thick floor**. Buoyancy comes from collider volume, and
thin walls alone don't have enough: a Bathtub with a 0.5-stud floor has 39 cubic
studs of collider but needs a floatability of 42. Model the visible
inside floor at the height below.

| Prop | Floor thickness | Roof thickness | Opening | Collider volume | Floatability | Collider density |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| Bathtub | 2 | – | Open top | 66 | 42 | 0.36 |
| Rowboat | 1.25 | – | Open top | 87 | 72 | 0.17 |
| Canoe | 1.25 | – | Open top | 56 | 47 | 0.16 |
| Hot Tub | 1.5 | – | Open top | 118 | 86 | 0.27 |
| Dumpster | 1.5 | – | Open top | 142 | 90 | 0.37 |
| Phone Booth | 1 | 1 | Front side | 65 | 45 | 0.31 |
| Shipping Container | 1 | 0.5 | Front end | 319 | 256 | 0.20 |

Collider density is 1 − floatability ÷ collider volume. It differs from the
density in requirements.md, which treats the prop as a solid box, but gives the
same floatability score. The colliders are plain boxes, so they stick out slightly
past pointed bows.

Some rims dip below the top of the size box. Full-height walls there would be
invisible barriers, so lower them to the rim and work out the volume and density
again. Heights are from the center of the size box:

| Prop | Box top | Visible rim |
| --- | ---: | --- |
| Bathtub | 1.5 | 1.5 at the back, sloping to 1.16 at the taps |
| Rowboat | 1 | About 0.75 along the sides, 0.99 at the bow |
| Dumpster | 2.5 | 2.0 at the back, sloping to 1.0 at the front |

The Phone Booth's phone sticks out 0.5 studs from the back wall and has no collider.

## Done when

A mesh is finished when:

1. Its bounding box matches the size table to within 0.01 studs.
2. Its triangle count is at or under the max.
3. It is watertight, with no n-gons or loose geometry.
4. It is recognizable in a render from about 40 studs away.
5. In Studio, its size, front direction and colors are right.
6. A solid prop floats at the same height as the plain part it replaces. A hollow
   one carries the weight its floatability promises.

## Settled by the pilot (batch 1)

- **How the mesh attaches.** Keep an invisible collider part (several for hollow
  props) and weld on the mesh, massless and non-colliding. In still water this
  floated exactly like the plain part for `Couch`, `Fridge` and `Drum`. A lone
  MeshPart didn't, even with box collision, because its mass comes from the mesh's
  real volume: the couch weighed 20 instead of 40.
- **Hollow props.** The Bathtub colliders above, at density 0.36, carried a load of
  39 and sank at 46, so the promised 42 holds.
- **Import.** 1 Blender unit arrives as 1 stud, with no rescaling.
- **Style.** Approved from renders. Triangle counts ran 21-34% over target.
- **Uploads.** Each one creates a permanent asset on the owner's Roblox account
  that Open Cloud can't delete, so get approval first.

The IDs are in [Uploaded assets](#uploaded-assets).

## Uploaded assets

`palette.png` is image `120309854658518`. Set it as the `TextureID` of every mesh
except `Drum`, with the part color white: the uploads don't carry a texture. Use the
mesh ID for `MeshId`; the model ID is the asset in the owner's inventory.

| Mesh | Model ID | Mesh ID |
| --- | --- | --- |
| `AirMattress` | `81892061266777` | `78531628155462` |
| `ArcadeCabinet` | `107033542775889` | `93169103262835` |
| `Armchair` | `90154523854402` | `78849353953162` |
| `Bathtub` | `84218096383674` | `77010106126537` |
| `BeachBall` | `114660326886503` | `85029656201129` |
| `BedFrame` | `138816786855856` | `114347381311320` |
| `BlastDoor` | `73090003622228` | `91009560236662` |
| `Bookcase` | `128179749104555` | `86816519911705` |
| `CableSpool` | `89370271764182` | `130299649691883` |
| `Canoe` | `135979006980235` | `78372214335817` |
| `CarDoor` | `113992718415449` | `119868546091506` |
| `ChainLinkFence` | `91509945442331` | `98286292097128` |
| `ChestFreezer` | `124631304338530` | `125907552373570` |
| `ConcreteBarrier` | `124584701363828` | `85522962747917` |
| `Cooler` | `122784298877927` | `75074856443899` |
| `Couch` | `101642733482607` | `118013700747992` |
| `Crate` | `84692655768103` | `102536694109148` |
| `Desk` | `137469577512156` | `121015871798098` |
| `DockFloat` | `132492447686357` | `84071022130318` |
| `DockSection` | `101650659371964` | `89174239070554` |
| `Door` | `100426707451384` | `88098969219855` |
| `Drum` | `107236103937305` | `119868123134400` |
| `Dumpster` | `127965945600222` | `82315240379528` |
| `Fridge` | `127040257550984` | `76140940069021` |
| `GarageDoor` | `110232319128864` | `80379703202869` |
| `GardenGnome` | `122706451762336` | `104937468421965` |
| `HotTub` | `101913152973846` | `113338134911749` |
| `Ladder` | `127158955481876` | `136631594335206` |
| `Mattress` | `130957551019942` | `136237206710710` |
| `MooringBuoy` | `132207855381964` | `108382403470826` |
| `OfficeChair` | `130876543085334` | `99219616489832` |
| `OldTV` | `78017753447625` | `101588292792329` |
| `Pallet` | `129539928996000` | `91356053849321` |
| `ParkBench` | `87559139097416` | `121279641363889` |
| `PhoneBooth` | `100844838362541` | `125877026938526` |
| `Piano` | `108463550826017` | `86842859169699` |
| `PicnicTable` | `126542219721599` | `90941261356477` |
| `PingPongTable` | `99732961461236` | `86357533314936` |
| `Pontoon` | `83051353818738` | `100855405788701` |
| `PoolFloat` | `138404329211476` | `81469242541976` |
| `PropaneTank` | `104057385448668` | `97091329375631` |
| `RoadSign` | `96149452298064` | `115809564180124` |
| `Rowboat` | `98530419412135` | `81765047688422` |
| `Sandbags` | `104174613458387` | `135328561969777` |
| `ShippingContainer` | `72096431796430` | `99523339409073` |
| `ShoppingCart` | `106822175994925` | `71375238540237` |
| `SteelIBeam` | `111514721930364` | `108188863578935` |
| `Stove` | `72525832228024` | `112417386271878` |
| `SwimRing` | `129081979042654` | `85208310660396` |
| `Tire` | `118237733029752` | `96608789488164` |
| `Toilet` | `85511742314463` | `88348547393666` |
| `TractorTube` | `111842078798760` | `115172617263525` |
| `TrafficCone` | `127815903950417` | `91738972585527` |
| `Trampoline` | `135061172584571` | `105847752746224` |
| `TrashCan` | `121268900166033` | `103717411450645` |
| `Truss` | `131238177111730` | `91468312986968` |
| `VendingMachine` | `105308203814592` | `78653797478414` |
| `Wardrobe` | `136405907177697` | `73791631900807` |
| `WashingMachine` | `107270788699056` | `135215435921205` |
| `WaterJug` | `91086289973328` | `133420564113933` |
| `Watermelon` | `78929198487276` | `106315704291957` |
| `WoodenChair` | `140702378600302` | `86816312872951` |

The first uploads of `Bathtub` (`130825492687336`), `Couch` (`73267103176373`) and
`Fridge` (`77123449079278`) face backward. Don't use them.

## How the game uses them

- `ReplicatedStorage.PropMeshes` in the place holds one plain copy of each mesh, named
  as in the tables. A new mesh has to be added there, since scripts can't set `MeshId`.
- `src/shared/Config.luau` lists the parts. The 7 hollow ones have a `colliders` list,
  with walls lowered to the visible rims.
- `RaftPart.create` builds the colliders, works out the density of hollow parts from
  their collider volume, and welds on the mesh.
