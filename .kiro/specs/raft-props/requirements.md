# Raft props

66 new props for the build phase, inspired by the everyday junk people build with
in Garry's Mod.
Status: the 59 with a mesh are in the shop (`src/shared/Config.luau`), along with the 5
older parts that got one: Barrel, Pontoon, Crate, Old Door and Pool Float. The other 8
placeholder parts are gone. The 7 props without a mesh are not in the shop.

[prop-values.xlsx](prop-values.xlsx) has the values for every prop with a mesh, with
prices and floatability as formulas, for tuning. The labels in `Workspace.PropShowcase`
show the same numbers. Keep the tables below in step when values change.

## How to read the tables

- **Size** is X × Y × Z in studs. Cylinders run along X.
- **Density** is the physical part's density, where water is 1: 0.1 rides high, 1
  barely floats, above 1 sinks.
- **Floatability** is the score behind the rating: volume × (1 − density), worked out by
  `src/shared/Floatability.luau` and never stored. Below 0, other parts have to
  carry the prop.
- **Float rating** is the word players see instead of the score: Poor (below 0,
  sinks), Fair (0 to 10), Good (10 to 25), Great (25 to 50) or Excellent (50 and up).
  The cutoffs are `FloatRatings` in `src/shared/Config.luau`.
- **Price** is a starting point: 2 per point of positive floatability plus 0.25
  per health, minus 1 per point of negative floatability, rounded to 5. That lands
  close to most of the existing prices.
- **\*** marks a prop whose note needs behavior the game doesn't have yet. It
  works as a plain part without it.

No prop is beaten by another on price, floatability and health all at once,
counting the existing parts, which is the rule `tests/raft-parts.luau` enforces.

## Floats (9)

Lots of lift, mostly fragile.

| Prop | Shape | Size | Density | Floatability | Health | Price | Material | Note |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Beach Ball | Ball | 4 × 4 × 4 | 0.05 | 32 | 5 | 65 | SmoothPlastic | Pops in one hit |
| Swim Ring | Cylinder | 1 × 4 × 4 | 0.05 | 12 | 10 | 25 | SmoothPlastic | Cheap emergency lift |
| Air Mattress | Block | 4 × 1 × 8 | 0.05 | 30 | 10 | 65 | SmoothPlastic | Large, cheap, very fragile |
| Mooring Buoy | Ball | 4 × 4 × 4 | 0.15 | 28 | 90 | 80 | Plastic | A tougher ball float |
| Water Jug | Cylinder | 3 × 2 × 2 | 0.15 | 8 | 12 | 20 | Plastic | Fits in small gaps |
| Plastic Drum | Cylinder | 4 × 3 × 3 | 0.15 | 24 | 40 | 60 | Plastic | Lighter, weaker Barrel |
| Cooler | Block | 4 × 2 × 2 | 0.2 | 13 | 45 | 35 | Plastic | Compact lift |
| Dock Float | Block | 6 × 2 × 6 | 0.25 | 54 | 120 | 140 | Plastic | Flat top, so it is also a floor |
| Tractor Tube \* | Cylinder | 2 × 7 × 7 | 0.1 | 69 | 50 | 150 | Rubber | Bouncy to land on |

## Hulls and big pieces (7)

Expensive centerpieces to build around.

| Prop | Shape | Size | Density | Floatability | Health | Price | Material | Note |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Bathtub | Block | 4 × 3 × 7 | 0.5 | 42 | 180 | 130 | CeramicTiles | The classic one-person boat |
| Rowboat | Block | 5 × 2 × 12 | 0.4 | 72 | 180 | 190 | WoodPlanks | Ready-made starter hull |
| Canoe | Block | 3 × 2 × 12 | 0.35 | 47 | 110 | 120 | Wood | Long and narrow, tips easily |
| Hot Tub | Block | 8 × 3 × 8 | 0.55 | 86 | 260 | 240 | Plastic | Wide and stable |
| Dumpster | Block | 6 × 5 × 10 | 0.7 | 90 | 500 | 305 | CorrodedMetal | Floating bunker |
| Phone Booth | Block | 4 × 8 × 4 | 0.65 | 45 | 150 | 125 | Glass | Cover while standing, top-heavy |
| Shipping Container | Block | 8 × 8 × 16 | 0.75 | 256 | 900 | 735 | CorrodedMetal | The most expensive prop in the shop |

## Decks (8)

Flat pieces to stand on.

| Prop | Shape | Size | Density | Floatability | Health | Price | Material | Note |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Pallet | Block | 4 × 1 × 4 | 0.55 | 7 | 45 | 25 | WoodPlanks | Cheap basic floor |
| Plywood Sheet | Block | 8 × 1 × 4 | 0.6 | 13 | 50 | 40 | Wood | Wide but weak |
| Picnic Table | Block | 6 × 3 × 6 | 0.65 | 38 | 110 | 105 | WoodPlanks | Raised standing spot |
| Ping Pong Table | Block | 5 × 1 × 9 | 0.6 | 18 | 70 | 55 | Wood | Big floor, low health |
| Dock Section | Block | 6 × 1 × 12 | 0.6 | 29 | 240 | 120 | WoodPlanks | Premium deck |
| Garage Door | Block | 10 × 1 × 8 | 0.9 | 8 | 280 | 85 | Metal | Tough floor with little lift |
| Mattress | Block | 5 × 1 × 7 | 0.5 | 18 | 50 | 50 | Fabric | Soft landing |
| Trampoline \* | Cylinder | 1 × 8 × 8 | 0.7 | 15 | 60 | 45 | Fabric | Launches whoever lands on it |

## Furniture (10)

Mid-price, odd shapes, the heart of the GMod feel.

| Prop | Shape | Size | Density | Floatability | Health | Price | Material | Note |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Couch | Block | 8 × 3 × 3 | 0.55 | 32 | 120 | 95 | Fabric | Low cover |
| Armchair | Block | 3 × 3 × 3 | 0.55 | 12 | 60 | 40 | Leather | Captain's seat |
| Wooden Chair | Block | 2 × 4 × 2 | 0.6 | 6 | 25 | 20 | Wood | Filler |
| Office Chair \* | Block | 2 × 4 × 2 | 0.9 | 2 | 50 | 15 | Plastic | Spins when hit |
| Park Bench | Block | 6 × 3 × 2 | 0.7 | 11 | 80 | 40 | WoodPlanks | Long and narrow |
| Desk | Block | 6 × 3 × 3 | 0.65 | 19 | 90 | 60 | Wood | Low cover |
| Bookcase | Block | 4 × 7 × 1 | 0.65 | 10 | 100 | 45 | Wood | Tall thin wall |
| Wardrobe | Block | 4 × 7 × 3 | 0.6 | 34 | 140 | 100 | Wood | Thick wall that still floats |
| Bed Frame | Block | 5 × 2 × 7 | 0.7 | 21 | 100 | 65 | Wood | Low, wide base |
| Piano \* | Block | 6 × 5 × 3 | 0.85 | 14 | 220 | 80 | Wood | Plays notes when hit |

## Appliances (8)

Sturdy boxes that barely float or slowly sink.

| Prop | Shape | Size | Density | Floatability | Health | Price | Material | Note |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Fridge | Block | 3 × 7 × 3 | 0.8 | 13 | 230 | 85 | Metal | Stands up as a wall, lies down as a hull |
| Chest Freezer | Block | 6 × 3 × 3 | 0.65 | 19 | 200 | 90 | Metal | Best floater of the group |
| Washing Machine | Block | 3 × 4 × 3 | 1.1 | -4 | 240 | 55 | Metal | Heavy block of health |
| Stove | Block | 3 × 4 × 3 | 1.2 | -7 | 280 | 65 | Metal | Tougher, sinks faster |
| Vending Machine | Block | 4 × 7 × 3 | 1.1 | -8 | 320 | 70 | Metal | Tall cover |
| Arcade Cabinet | Block | 3 × 7 × 3 | 0.9 | 6 | 150 | 50 | Wood | Tall cover that floats |
| Toilet | Block | 2 × 3 × 3 | 1.3 | -5 | 90 | 15 | CeramicTiles | A throne, for morale |
| Old TV | Block | 3 × 3 × 3 | 0.7 | 8 | 10 | 20 | Plastic | Shatters |

## Walls and armor (9)

Protection that costs you lift.

| Prop | Shape | Size | Density | Floatability | Health | Price | Material | Note |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Road Sign | Block | 4 × 4 × 1 | 1.2 | -3 | 120 | 25 | Metal | Light shield |
| Chain-Link Fence \* | Block | 8 × 6 × 1 | 1.1 | -5 | 100 | 20 | Metal | Blocks players but not shots |
| Sheet Metal | Block | 8 × 4 × 1 | 1.3 | -10 | 200 | 40 | CorrodedMetal | Cheap wide cover |
| Car Door \* | Block | 4 × 4 × 1 | 1.2 | -3 | 170 | 40 | Metal | Window to shoot through |
| Sandbags | Block | 6 × 2 × 2 | 1.6 | -14 | 300 | 60 | Fabric | Low cover |
| Concrete Barrier | Block | 8 × 3 × 2 | 1.8 | -38 | 550 | 100 | Concrete | Very tough, very heavy |
| Blast Door | Block | 8 × 8 × 1 | 1.7 | -45 | 900 | 180 | DiamondPlate | Best wall, needs a big raft |
| Manhole Cover | Cylinder | 1 × 4 × 4 | 1.9 | -11 | 350 | 75 | Metal | Small, dense armor plate |
| Bulletproof Glass | Block | 6 × 4 × 1 | 1.4 | -10 | 260 | 55 | Glass | Cover you can see through |

## Frames and connectors (6)

Structure for joining floats and walls.

| Prop | Shape | Size | Density | Floatability | Health | Price | Material | Note |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Steel I-Beam | Block | 12 × 1 × 1 | 1.6 | -7 | 350 | 80 | Metal | Long, strong spine |
| Wooden Beam | Block | 10 × 1 × 1 | 0.65 | 4 | 80 | 25 | Wood | Light spine |
| Scaffold Pole | Cylinder | 10 × 1 × 1 | 1.2 | -2 | 120 | 30 | Metal | Thin mast or railing |
| Ladder \* | Block | 2 × 10 × 1 | 0.8 | 4 | 60 | 25 | Metal | Climb to upper levels |
| Cable Spool | Cylinder | 4 × 6 × 6 | 0.65 | 40 | 180 | 125 | WoodPlanks | Table, wheel or tower base |
| Truss | Block | 8 × 2 × 2 | 0.95 | 2 | 180 | 50 | Metal | Wide support, about neutral |

## Junk and hazards (9)

Cheap filler, plus parts that are risky to own.

| Prop | Shape | Size | Density | Floatability | Health | Price | Material | Note |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Tire \* | Cylinder | 1 × 4 × 4 | 0.7 | 4 | 140 | 45 | Rubber | Bumper that soaks up impacts |
| Traffic Cone | Block | 2 × 3 × 2 | 0.5 | 6 | 15 | 15 | Plastic | Very cheap filler |
| Cardboard Box \* | Block | 3 × 3 × 3 | 0.3 | 19 | 10 | 40 | Cardboard | Loses lift as it gets soggy |
| Trash Can | Cylinder | 4 × 3 × 3 | 0.6 | 11 | 70 | 40 | Metal | Budget barrel |
| Shopping Cart | Block | 3 × 4 × 5 | 1.1 | -6 | 110 | 20 | Metal | Mostly holes, light armor |
| Watermelon | Ball | 2 × 2 × 2 | 0.9 | 0 | 5 | 5 | SmoothPlastic | GMod tribute, splatters |
| Garden Gnome | Block | 1 × 2 × 1 | 1.5 | -1 | 20 | 5 | Plaster | Decoration, for showing off |
| Fuel Drum \* | Cylinder | 4 × 3 × 3 | 0.25 | 21 | 30 | 50 | Metal | Good lift, explodes when destroyed |
| Propane Tank \* | Cylinder | 4 × 2 × 2 | 0.4 | 8 | 40 | 25 | Metal | Small float, bigger explosion |

## Before building these

- **Shapes:** `RaftPartDef` and `Floatability` accept `Ball`, for the 3 ball props
  (Beach Ball, Mooring Buoy, Watermelon). `WaveMotion` hasn't been tested with balls.
- **Looks:** the shape is the collision shape. 59 of the 66 props also need a
  mesh to be recognizable; [design.md](design.md) lists them with sizes and
  triangle budgets. Keep colliders simple, because many rafts float at once.
- **Hollow props** (Bathtub, Rowboat, Dumpster and similar) have open colliders, so
  players can get inside. The build grid still counts them as solid boxes, so parts
  can't be placed inside them.
- **Left out on purpose:** weapons, and engines, fans or sails. Propulsion
  depends on how players reach each other after the flood starts, which is
  undecided.
