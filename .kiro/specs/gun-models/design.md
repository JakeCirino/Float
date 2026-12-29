# Gun models

The 12 guns to model in Blender, split into pieces so that shooting and reloading can be
animated in Roblox Studio, plus the shells, casings and clips those animations need.
Status: all 12 guns and 7 extras are modeled, pass the file checks, were uploaded on 2026-12-26
and stand assembled in `Workspace.PropShowcase.Guns`. All 12 are rigged and animated, with 50
clips, all published, and the game uses them. See
[As built](#as-built) and [Animations as built](#animations-as-built).

The `BallLauncher` came later, and the counts here leave it out. It was uploaded on 2026-12-26 and stands
in `Workspace.PropShowcase.Guns.Launchers`, once for each label. It isn't rigged or animated yet.

The `HarpoonGun` came later too, and isn't counted either. It was modeled, uploaded, rigged and animated on
2026-12-28, and stands in `Workspace.PropShowcase.Guns.Harpoon guns`. Its clips aren't published yet. What
it does is in [harpoon-gun](../harpoon-gun/design.md).

**42 meshes:** 35 gun pieces and 7 extras. The RPK's bolt has its own file, but it is the
same mesh as the AK47's, so only one of them needs uploading. Prices, damage and ammo
counts are in [gun-stats](../gun-stats/requirements.md).

Guns follow every rule in [the raft prop spec](../raft-props/design.md) (axes, watertight
meshes, quads, flat palette colors) except where this file says otherwise.

## Guns

Sizes are the whole gun at rest: magazine in, bolt closed, bipod folded. Triangles are
for all of its pieces together. Max is 1.5 × the target, rounded up to 50.

### Pistols (2)

| Gun | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Pieces | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `M1911` | 0.25 × 0.9 × 1.4 | 0.25 × 1.4 × 0.9 | 900 | 1350 | 4 | 1 | Black, Gray, Brown, Mustard | Flat slab slide, brown grip panels, spur hammer, grip safety |
| `Glock` | 0.25 × 0.9 × 1.3 | 0.25 × 1.3 × 0.9 | 800 | 1200 | 3 | 2 | Black, Gray, Mustard | Square slide, raked grip, no hammer, rail under the muzzle |

### Shotguns (2)

| Gun | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Pieces | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `PumpShotgun` | 0.3 × 1 × 4.9 | 0.3 × 4.9 × 1 | 1100 | 1650 | 2 | 1 | Black, Gray, Brown | Wood stock and ribbed wood pump, tube under the barrel, bead sight |
| `SemiShotgun` | 0.35 × 1.1 × 5.05 | 0.35 × 5.05 × 1.1 | 1300 | 1950 | 2 | 3 | Black, Gray, Steel | All black, pistol grip, top rail, ring sight, bright bolt |

### Rifles (3)

| Gun | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Pieces | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `SKS` | 0.35 × 1 × 5.1 | 0.35 × 5.1 × 1 | 1400 | 2100 | 2 | 3 | Black, Gray, Brown, Steel | Full wood stock, short fixed magazine, hooded front sight, folded bayonet |
| `AK47` | 0.35 × 1.35 × 4.4 | 0.35 × 4.4 × 1.35 | 1600 | 2400 | 3 | 1 | Black, Gray, Rust, Mustard | Curved magazine, wood stock and handguard, gas tube, tall front sight |
| `M4A4` | 0.35 × 1.3 × 4.2 | 0.35 × 4.2 × 1.3 | 1900 | 2850 | 3 | 2 | Black, Gray, Mustard | Railed handguard, sliding stock, flat top with rear sight, birdcage muzzle |

### Snipers (2)

| Gun | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Pieces | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `Kar98` | 0.45 × 1.15 × 5.55 | 0.45 × 5.55 × 1.15 | 1500 | 2250 | 2 | 2 | Black, Gray, Brown, Steel | Long wood stock, turned-down bolt handle, scope on high mounts |
| `Barrett50` | 0.5 × 1.65 × 7.25 | 0.5 × 7.25 × 1.65 | 2400 | 3600 | 4 | 3 | Black, Gray, Steel, Mustard | Arrowhead muzzle brake, slim receiver with vent slots, wedge-shaped magazine housing, open loop stock, big scope, folded bipod |

### LMGs (3)

| Gun | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Pieces | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `RPK` | 0.45 × 1.5 × 5.2 | 0.45 × 5.2 × 1.5 | 2000 | 3000 | 3 | 2 | Black, Gray, Rust, Mustard | Drum magazine, long barrel, club-shaped stock, folded bipod |
| `M240` | 0.8 × 1.5 × 6.3 | 0.8 × 6.3 × 1.5 | 2800 | 4200 | 5 | 3 | Black, Gray, Olive, Mustard | Ammo belt into the left side, olive ammo box, carry handle, folded bipod |
| `Minigun` | 0.95 × 1.5 × 5.3 | 0.95 × 5.3 × 1.5 | 3200 | 4800 | 3 | 4 | Black, Gray, Steel, Olive, Mustard | Six long barrels in a ring with two clamp discs, fat motor housing behind them, rear grip and a carry handle across the top, olive ammo box with a belt on the left |

### Launchers (1)

One model for all three [ball launchers](../ball-launchers/design.md#models).

| Gun | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Pieces | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `BallLauncher` | 1.36 × 2 × 4.6 | 1.36 × 4.6 × 2 | 4000 | 6000 | 4 | 5 | Black, Gray, Steel, Sand, Brown, Cream, Tan, Olive, White, Red, Yellow | Wide tiled barrel with a fluted mouth and a plunger in it, steel collar, ribbed drum, twin gas canisters, control box with loose wires and a label panel, hazard-striped butt plate, raked foregrip |

### Harpoon guns (1)

| Gun | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Pieces | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `HarpoonGun` | 1.1 × 1.4 × 5.5 | 1.1 × 5.5 × 1.4 | 3200 | 4800 | 4 | 6 | Black, Gray, Steel, Mustard, Brown, Tan, Sand, Yellow, Red, White | Barbed steel harpoon lying in an open cradle, rope reel with a crank on the left, line from the reel to the harpoon, brass-banded breech with a pressure gauge, wood forend, yellow gas tank as the stock |

Batch 1 is the pilot. Its three guns cover the three main kinds of reload: magazine from
the grip, one shell at a time, and a magazine that rocks in.

### Where the sizes come from

- Lengths, and pistol heights, are the real gun's: 5 studs per meter, or 6.5 for pistols,
  which would look tiny otherwise. The toolbox guns in the place now are close to this.
- Other heights are estimates. Widths are about 25% over real, to suit the chunky style.
- Variants: Pump Shotgun is a Remington 870 with an 18.5 in barrel, Semi Shotgun a
  Benelli M4 with its stock out, Glock a 17, Barrett an M82A1 with the 29 in barrel, and
  M240 a B.
- No logos, maker names or serial numbers on any model.

### Triangle budget

Guns get about 3 times a prop's triangles, because one fills a corner of the screen the
whole flood. Only held guns are drawn: 12 players average about 19k triangles, and 50k if
all of them held an M240 at its max. Twelve rafts are about 170k.

## Pieces

Everything that moves on its own is a separate mesh. Travel is how far a piece moves at
full stroke, in studs, as modeled.

| Gun | Piece | Target tris | Moves | Pivot |
| --- | --- | ---: | --- | --- |
| M1911 | `Body` | 430 | – | Grip |
| | `Slide` | 270 | Back 0.35, stays back when empty | Its center |
| | `Hammer` | 40 | Turns 45° back | Hammer pin |
| | `Magazine` | 160 | 0.82 down along the grip | Top of the magazine |
| Glock | `Body` | 400 | – | Grip |
| | `Slide` | 240 | Back 0.3, stays back when empty | Its center |
| | `Magazine` | 160 | 0.88 down along the grip | Top of the magazine |
| Pump Shotgun | `Body` | 860 | – | Grip |
| | `Pump` | 240 | Back 0.5. Includes the bolt and action bars | Its center |
| Semi Shotgun | `Body` | 1200 | – | Grip |
| | `Bolt` | 100 | Back 0.45, stays back when empty | Its center |
| SKS | `Body` | 1290 | – | Grip |
| | `Bolt` | 110 | Back 0.5, stays back when empty | Its center |
| AK47 | `Body` | 1250 | – | Grip |
| | `Bolt` | 100 | Back 0.55 | Its center |
| | `Magazine` | 250 | Turns 35° forward, then down 1 | Front edge, level with the receiver's underside |
| M4A4 | `Body` | 1650 | – | Grip |
| | `ChargingHandle` | 60 | Back 0.45, only when reloading | Its center |
| | `Magazine` | 190 | Straight down 0.6 | Top of the magazine |
| Kar98 | `Body` | 1330 | – | Grip |
| | `Bolt` | 170 | Turns 90° up, then back 0.6 | On the bolt's own axis |
| Barrett50 | `Body` | 1650 | – | Grip |
| | `Barrel` | 420 | Back 0.25 with every shot | Its center |
| | `Bolt` | 80 | Back 0.8 | Its center |
| | `Magazine` | 250 | Turns 20° forward, then down 1.1 | Top edge of its front wall |
| RPK | `Body` | 1550 | – | Grip |
| | `Bolt` | 100 | Same mesh as the AK47's | Its center |
| | `Magazine` | 350 | As the AK47's | As the AK47's |
| M240 | `Body` | 1850 | – | Grip |
| | `Cover` | 200 | Turns 70° up, rear end first | Hinge at its front end |
| | `Bolt` | 70 | Charging handle, back 0.7 | Its center |
| | `Belt` | 430 | Out to the left 0.6 and up 0.35 | Where it enters the gun |
| | `Magazine` | 250 | Ammo box, down 1 | Top of the box |
| Minigun | `Body` | 1700 | – | Grip |
| | `Barrels` | 900 | Turns around its long axis, 60° per shot | On the spin axis, at its rear end |
| | `Magazine` | 600 | Ammo box and its belt as one piece, out to the left 0.6, then down 1 | Where the belt enters the gun |
| Ball Launcher | `Body` | 2700 | – | Grip |
| | `Barrel` | 850 | Back 0.18 with every shot | Its center |
| | `Plunger` | 100 | Forward 0.45 with every shot, throwing the ball out | Its center |
| | `Magazine` | 350 | Both gas canisters as one piece, straight up 1 | Its center |
| Harpoon Gun | `Body` | 2000 | – | Grip |
| | `Harpoon` | 350 | Forward 2.4, out through the muzzle ring | Its center |
| | `Line` | 150 | Forward 2.4 with the harpoon, when loading | Its center |
| | `Reel` | 700 | Turns around its axle, any amount | On the axle |

Triggers don't move, since the block hands cover them. Bipods stay folded.

### Modeling for animation

- **Model what moving pieces uncover:** the barrel under a slide, the empty magazine well,
  the ejection port, the feed tray under the M240's cover. Slides are hollow.
- **Model magazines in full**, including the part inside the gun, with rounds on top.
- **Leave a gap** of about 0.01 studs around moving pieces, so they don't flicker.
- **Keep pieces rigid.** No bones or skinning.
- Details can go down to 0.03 studs, not the props' 0.1: these are seen up close.
- Round parts have 10 to 12 sides on barrels and scopes, and 6 to 8 on small ones.

## Extra models

Small, and shared between guns where possible. They are 1.3 to 1.5 times real size so
that they show up. All point forward, with the length along Z in Studio.

| Mesh | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Pieces | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `PistolCasing` | 0.12 × 0.12 × 0.22 | 0.12 × 0.22 × 0.12 | 40 | 100 | 1 | 1 | Mustard, Black | Straight case with a dark mouth |
| `RifleCasing` | 0.1 × 0.1 × 0.35 | 0.1 × 0.35 × 0.1 | 60 | 100 | 1 | 1 | Mustard, Black | Narrow neck with a dark mouth |
| `ShotgunShell` | 0.14 × 0.14 × 0.4 | 0.14 × 0.4 × 0.14 | 80 | 150 | 1 | 1 | Red, Mustard | Red hull, brass base |
| `RifleRound` | 0.1 × 0.1 × 0.55 | 0.1 × 0.55 × 0.1 | 80 | 150 | 1 | 2 | Mustard, Rust | Whole cartridge with a copper tip |
| `BigCasing` | 0.15 × 0.15 × 0.65 | 0.15 × 0.65 × 0.15 | 60 | 100 | 1 | 3 | Mustard, Black | As the rifle casing, clearly bigger |
| `SksClip` | 0.12 × 0.65 × 0.08 | 0.12 × 0.08 × 0.65 | 60 | 100 | 1 | 3 | Steel | Flat strip with folded edges |
| `SksClipRounds` | 0.08 × 0.6 × 0.35 | 0.08 × 0.35 × 0.6 | 300 | 450 | 1 | 3 | Mustard, Rust | Ten stacked rounds, which slide down off the clip |

| Used for | Mesh |
| --- | --- |
| Ejected by pistols | `PistolCasing` |
| Ejected by the SKS, AK47, M4A4, Kar98, RPK and M240 | `RifleCasing` |
| Ejected by the Barrett | `BigCasing` |
| Loaded into both shotguns, and ejected by them | `ShotgunShell` |
| Loaded into the Kar98 | `RifleRound` |
| Loaded into the SKS | `SksClip`, `SksClipRounds` |

Two balls came later, for the ball launchers, and the counts here leave them out. They were uploaded
on 2026-12-26. The game uses the copies in `ReplicatedStorage.BallMeshes`, and they are on show in
`Workspace.PropShowcase.Guns.Launchers`.

| Mesh | Size (each way) | Tris | Must show |
| --- | ---: | ---: | --- |
| `Dodgeball` | 2.2 | 488 | Red rubber with dark seams |
| `BowlingBall` | 2 | 390 | Purple and black, with three finger holes on top |

Not needed: dropped magazines are copies of the gun's own `Magazine`, muzzle flashes
exist already, and the arms are copied from the player's character.

## Animations

Generated by scripts, and editable in Studio's Animation Editor. Each gun needs three:
**Fire**, **Reload** and **Equip**. Fire has to fit inside the gun's `cooldown`.

| Guns | Fire | Reload |
| --- | --- | --- |
| M1911, Glock | Slide goes back and forward, M1911 hammer follows | Magazine drops, new one goes in, slide is released |
| Pump Shotgun | Shot, then the pump goes back and forward | One shell at a time into the bottom, repeated, then pump |
| Semi Shotgun | Bolt goes back and forward | One shell at a time, repeated, then the bolt is released |
| SKS | Bolt goes back and forward | Bolt back, clip in the top, rounds pushed down, clip removed |
| AK47, RPK | Bolt goes back and forward | Magazine rocks out, new one rocks in, bolt is pulled |
| M4A4 | No outside movement | Magazine swap, charging handle is pulled |
| Kar98 | Shot, then the bolt goes up, back, forward, down | Bolt open, one round at a time, repeated, bolt closed |
| Barrett50 | Barrel and bolt go back | Magazine rocks out, new one rocks in, bolt is pulled |
| M240 | Belt twitches, bolt handle stays still | Cover up, box and belt swapped, cover down, bolt is pulled |
| Minigun | Barrels turn 60°, evenly, so that repeats join up | Box and belt pulled off to the left, new one pushed on, barrels turned by hand |
| Ball launchers | Plunger jumps forward, barrel goes back, the whole launcher bucks | Both canisters lifted out by the handle on top, new pair pushed in |

The Minigun has two more clips. **SpinUp** (0.5) plays while the trigger is held before the first
shot, and **SpinDown** (0.6) after the last one. Six barrels look the same every 60°, so every
clip has to start and end on a multiple of that. Fire turns 60° in 0.05 seconds, which is 1200° a
second: SpinUp speeds up evenly to that over 300°, and SpinDown slows from it over 360°.

One-at-a-time reloads are three clips: start, a loop played once per round, and end. The
Kar98's scope sits where a clip would go, so it loads single rounds.

### Rig

- `Handle` is an invisible part at the grip, as now. A **Motor6D** joins `Body` to it,
  and one joins each other piece to `Body`, at the pivot in the table. Roblox recommends
  AnimationConstraint for avatars, but still Motor6D for mechanical rigs like these.
- Parts are named after the piece only (`Bolt`, not `AK47_Bolt`). Animations find parts
  by name, so guns that work alike, such as the AK47 and RPK, can start from the same clip.
- For first person, both arms and the gun are one rig, so one clip moves the hands and
  the magazine together.
- Shells, rounds and clips that a hand holds are extra parts in the rig, hidden until used.

### What is animated and what is physics

- **Animated:** slides, bolts, magazines and hands.
- **Physics:** recoil and sway stay on the springs in `Viewmodel.luau`, so don't put gun
  kick in the clips. Casings and dropped magazines are loose parts thrown by an impulse.

### Animations as built

The rigs are in `Workspace.PropShowcase.GunRigs`. The clips are in
`ServerStorage.RBX_ANIMSAVES`, where the Animation Editor keeps its own: select a rig, open
the editor and use **Load**. They are written by `assets/guns/animations`:

| File | Holds |
| --- | --- |
| `GunClips.luau` | How each gun is held, and every clip. Change timing and poses here |
| `GunRig.luau` | Builds a rig from the showcase models and `<Gun>.json` |
| `ClipBuilder.luau` | Works out the joint poses, so that hands stay on what they hold |
| `Preview.luau` | Contact sheets of clips as the player sees them, and a check for visible shoulders |

`GunClips.luau` can also turn a gun in its hold (`aim`), give it another place for the shoulders its
arms point at (`shoulders`), and turn a hand around its arm (`rolls`). Only the Minigun does. Avatars'
fingers close around an upright grip, so a hand on a bar that runs across the gun has to be rolled 90°.
`GunRig.luau` then also works out how the wrist has to bend for the hand to sit square on the bar, as
the `Wrist` attribute of the arm. `CharacterArms.luau` bends the character's hand by that, and corrects
for hands that are modeled leaning forward, going by their attachments. The bend is the same through
every clip, so the hand stays rolled in all of them. The block arms show none of this: check with real
characters' arms, of more than one kind.

To run it again, with `rojo serve` connected: `assets/guns/animations/sync.sh on`, then in
Studio `require(ReplicatedStorage.Shared.GunAnimations:Clone()).build(eyes)`, where `eyes` maps
gun names to the CFrame of each rig's camera, then `sync.sh off`. **This replaces the rigs and
clips of the guns in `eyes`, including any changes made by hand in the Animation Editor.** Other guns
are left alone, so `build({ Minigun = CFrame.new(42, 6, 15) })` only does that one.

| Gun | Fire | Reload | Equip |
| --- | ---: | --- | ---: |
| M1911 | 0.15 | 1.6 | 0.4 |
| Glock | 0.12 | 1.6 | 0.4 |
| PumpShotgun | 0.7 | 0.35 + 0.55 per shell + 0.8 | 0.5 |
| SemiShotgun | 0.2 | 0.35 + 0.55 per shell + 0.8 | 0.5 |
| SKS | 0.15 | 2.2 | 0.5 |
| AK47 | 0.1 | 2.4 | 0.5 |
| M4A4 | 0.1 | 2.05 | 0.45 |
| Kar98 | 1.15 | 0.75 + 0.6 per round + 0.85 | 0.55 |
| Barrett50 | 0.4 | 3.0 | 0.75 |
| RPK | 0.1 | 2.7 | 0.6 |
| M240 | 0.1 | 3.7 | 0.75 |
| Minigun | 0.05, SpinUp 0.5, SpinDown 0.6 | 4.5 | 0.9 |
| Ball launchers | 0.3 | 2.6, loaded at 1.86 | 0.7 |
| HarpoonGun | 0.35, Pull 1 | 2.4, loaded at 2 | 0.7 |

Seconds. A gun's `cooldown` can't be shorter than its Fire.

- **`Root` is the camera.** The joints hold the gun in place, so the game only has to put
  `Root` where the camera is. With no clip playing, the rig is in its normal hold.
- **Markers** say when things happen, for sounds, casings and ammo: `Eject`, `MagOut`,
  `MagIn`, `ShellIn`, `BoltBack`, `BoltForward` and so on. `MagDrop` on the pistols is when
  the old magazine is out of view, so a loose one can be dropped from there.
- **Empty guns:** the M1911, Glock, Semi Shotgun and SKS start reloading with the slide or
  bolt already back. To match, the game freezes Fire at its `Eject` marker on the last shot.
  With rounds left it plays `EarlyReload` (or `EarlyReloadStart` and so on), as long as the usual
  clip but with the slide or bolt closed.
- **One at a time:** play `ReloadStart`, `ReloadLoop` once per round, then `ReloadEnd`.
- **M1911 hammer:** the rig's rest is cocked, unlike the model's. Fire drops it, and the
  slide cocks it again.
- **M4A4 Fire** moves nothing. It is only there for its `Eject` marker.
- **Minigun barrels** always turn clockwise, as the player sees them. SpinUp and SpinDown have a key
  every 1/30 s, since no easing speeds up evenly. Measured, they are within 0.4° of the right angle.
- **Minigun Reload** has the `BarrelsTurned` marker at 3.2, when the hand turns them by 100° to feed the
  belt. They run on to 240°. A reload doesn't wait for the barrels to stop, so the game shows
  SpinDown on top of it until they have (`getSpinDown` in `GunState.luau`).
- **Spare rounds and clips** are inside the stock until a hand has them, so nothing has to
  be hidden by code.

**Guns that share a model:** the three ball launchers have a rig and a Tool each, but one set of clips.
`model` in `GunClips.luau` says whose clips and `.json` a gun uses, so theirs are in
`RBX_ANIMSAVES.BallLauncher`. Changing one of those clips means installing all three again. If a `.json`
has a `label`, `GunRig.luau` puts the showcase model's `Label` there, joined to `Body`.

### In the game

`Install.luau` puts a gun in `ReplicatedStorage.GunRigs` and `ReplicatedStorage.Guns`, with the
sound and flash from `GunLook.luau`. After changing a clip, with `sync.sh on`:

```lua
local GA = require(game.ReplicatedStorage.Shared.GunAnimations:Clone())
GA.buildClips("SKS", { "EarlyReload" }) -- only these clips, unlike build()
GA.install("SKS")
```

`Viewmodel.luau` moves only the rig's root, and poses the clip that `GunState.luau` says.

The rig's block arms are stand-ins that the clips move. In the game `CharacterArms.luau` hides
them and welds on copies of the character's own hands, forearms and upper arms, with the palm
where the block ends. Hands on the grip bend at the wrist by `WristBend`: the right one, and on
pistols the left one too. `ArmWidth` and `ArmLength` in `Config.luau` size them. Clips reach at most
3.3 studs from the palm before the arm is out of view, so check that if a new one reaches further.

**The clips are published**, and their IDs are in [Published clips](#published-clips). Installing
a gun empties the IDs in its rig, and then its clips only play in Studio. So afterwards, put the IDs
back, and publish each changed clip on the ID it already has:

```lua
local clip = game.ReplicatedStorage.GunRigs.SKS.Clips.EarlyReload
clip.AnimationId = "rbxassetid://92863792739985"
game:GetService("AssetService"):CreatePlatformContentAsync(clip.Source, Enum.AssetType.Animation, { UpdateTarget = clip.AnimationId })
```

That is an upload too, so get approval first.

### Sounds

`Viewmodel.luau` plays a sound as a clip passes a marker, for the player holding the gun only,
since nobody else sees the clips. `Sounds` in `GunLook.luau` says which part of which recording
goes with each marker, and `handling` sets their pitch for each gun. `Install.luau` puts them in
the rig's `Sounds` folder.

- Fire clips have them too, for the Kar98's bolt and the Pump Shotgun's pump.
- All of them are from Pro Sound Effects on the Creator Store. Many other gun sounds there are
  taken from other games, so don't use those.
- **Motor:** `motor` in `GunLook.luau` is a sound that repeats while certain clips play, with its pitch
  at the start and end of each. The Minigun has a cordless drill, which rises with SpinUp, holds
  through Fire and falls with SpinDown. Like the reload sounds, only the player holding it hears it.
- **Minigun shots** are the rifle recording the other guns use, by Roblox. Nearly all of it is in the first 0.06
  seconds, so it can start over 20 times a second.
- **Ball launchers** have a low blast of air by Pro Sound Effects (`9125577719`), deeper for heavier balls.
  It loads, and its waveform is a single thump after 0.3 seconds of silence, which `part` skips. Their
  `flash` is 0, so they still have the `Flash` that `GunEffects.luau` turns on, but it can't be seen.
- `Eject` and `MagDrop` are silent.
- A Barrett shot alone peaks at 1.21 times full volume, and the Kar98 and M240 are just under it.
  So everything 3D goes through `SoundService.Limiter`, or it would crackle: see
  `SoundOutput.luau`. `SoundService.DefaultListenerLocation` has to stay on None for that.

## Files

- Build script: `assets/guns/scripts/<Gun>.py`, one for each gun and extra
- Source: `assets/guns/<Gun>.blend`, assembled, one object per piece, plus empties for the
  pivots and for `Grip`, `LeftHand`, `Muzzle` and `Eject`
- Exports: `assets/guns/<Gun>_<Piece>.glb`, one mesh each, origin at the center of the
  piece. Extras are `<Mesh>.glb`.
- Rig data: `assets/guns/<Gun>.json`, with each piece's position, its pivot and the four
  points above, written by the build script and used to place the parts and joints in Studio
- Texture: the props' `palette.png`, already uploaded. No new colors.

`gunkit.py`, next to the build scripts, adds pieces, pivots and travel to the props'
`propkit.py`, and reads the tables above. `build.sh <Gun> [render-dir]` checks a gun
against them and writes its files, so change the script and not the `.blend`.

## As built

Every gun and extra is over its target and under its max, mostly from the insides that
moving pieces uncover. Guns average 2,275 triangles, so 12 held guns are about 27k.

| Gun | Triangles | Notes for assembly and animation |
| --- | ---: | --- |
| M1911 | 1268 | The slide passes through the hammer unless the hammer turns with it: 24° by 20% of the slide's travel, 41° by 40% |
| Glock | 1114 | – |
| Pump Shotgun | 1550 | `LeftHand` has to move with the pump. Hide each shell once it is most of the way in |
| Semi Shotgun | 1846 | Hide each shell once it is most of the way in |
| SKS | 1876 | Hide the rounds before the bolt closes. Clip positions are below |
| AK47, RPK | 1890, 2352 | Same joints and travel, so they can share clips. Use `pivot` for joints: the magazines' centers differ |
| M4A4 | 2744 | – |
| Kar98 | 2060 | The scope is right above the opening, so rounds go in from the side and tip down |
| Barrett50 | 3036 | No carry handle: the real one folds away when a scope is on. The bolt handle slides along the ejection port, and sticks out only 0.08, since the muzzle brake fills the width |
| M240 | 3498 | Open the cover at least 30° before the belt moves, then lift the belt left and up before it goes down. Casings drop out of the bottom |
| Minigun | 4130 | Notes below |
| Ball Launcher | 5994 | The heaviest, for its size and detail. Notes below |
| Harpoon Gun | 4232 | Notes below |

Minigun, in Studio axes:

- `Barrels` clears the body at every angle and looks the same every 60°. Its pivot is on the spin
  axis, so it turns around Z only.
- `Magazine` has to go all the way left (0.6) before it goes down (1), as the box sits on a bracket. That is `via` in
  `Minigun.json`, on the way to `move`. The new one goes back the same way.
- It is held at the hip, low and to the right, straight ahead, turned 2° up and leaning only 4° to the right.
  The left hand is on the carry handle, palm down, with its forearm coming in from right behind the bar,
  so the wrist only bends 11° to sit square on it. With the elbow further left the wrist has to bend 25° or more,
  even with the gun leaning 18° to help, and the hand looks twisted. The muzzle, belt and box are in view, and the
  arm covers much of the housing.
- **Equip** lifts it by the carry handle, with both hands on it all the way. **Reload** takes the left hand off
  the bar backward, the way the fingers open, and puts it back the same way. It takes the box by the rim
  on its left, still palm down. While the hand is off the bar the elbow swings further out (`shoulder` on
  its keys), or the arm would go through the box and belt.
- `Eject` is a chute low on the right side, facing 38° down.
- The carry handle's bar runs across the gun, on two posts standing on the flange. It ran along the gun
  at first, which is the wrong way for a gun held at the hip. The size and position of `Body` did not
  change. The new one was uploaded on 2026-12-26, and the game uses it. The old one, model
  `123306248849883`, isn't used anymore.

Ball Launcher, in Studio axes:

- **Held over the shoulder**, with the grip 1 right, 1.55 below and 1.3 ahead of the camera. The butt
  plate is then out of view, and the control box and canisters are in it. At the other guns' distance
  the plate fills the screen. Checked in Studio with the arms of two avatars: both hands are on their
  grips, and the gun stays right of the crosshair and below it. The right hand is out of view.
- **Reload** leans the gun 42° left, so that the handle on the canisters faces the player and the plate
  stays mostly out of view. The left hand goes around the control box and takes the handle from above,
  with its elbow out to the left (`over`), or it would go through the left canister. They only lift by 0.36,
  not the full 1: any higher and they fill the screen.
- **Fire** hardly shows in first person: the plunger is inside the barrel. It has no `Eject` marker, as
  there are no casings.
- The clips are **not published yet**. There are three, `BallLauncher_Fire`, `BallLauncher_Reload` and
  `BallLauncher_Equip`, and each ID goes in the rigs of all three launchers. Until then they only play in Studio.
- No piece passes through another at rest or along its travel, each moved on its own. `Plunger` stops
  0.17 short of the mouth, or level with it when the barrel is all the way back.
- The bore is 0.9 wide at its narrowest, so a ball shown inside has to be smaller than that.
- `Eject` is a vent on the right of the main tank. It throws no casings, but could puff gas.

Harpoon Gun, in Studio axes:

- **Hold it low and close**, about (0.95, -1.6, -1.45) from the camera, as with the Ball Launcher. The harpoon,
  the reel and the gauge are then in view, and the gas tank is not. At the other guns' distance the tank fills
  the screen. Checked in Studio with an avatar's arms.
- `Harpoon` works alone as the projectile: its tip is at the front, and the line ties to the eye on its left.
- `Line` is only the slack between the muzzle's eye and the harpoon. Hide it along with `Harpoon` after a shot, and
  draw the line in flight from the muzzle's eye, (-0.235, 0.78, -2.5) from `Handle`, to the harpoon. The
  stretch from the reel to that eye is part of `Body`, so it stays. The rig has that spot as `LineEye`: see
  `points` in `GunClips.luau`.
- `Harpoon` and `Line` have to move together. They touch at the knot, and `Line` starts inside the
  muzzle's eye. Nothing else passes through anything, at rest or along its travel.
- `Reel` turns around X only, at any angle, with its crank.
- `Eject` is a vent on the right of the breech. It throws no casings, but could puff gas.

SKS clip, relative to `Handle` in Studio axes, with the bolt back: `SksClip` at
(0, 0.665, -0.755), `SksClipRounds` at (0, 0.665, -0.93), sliding down to (0, 0.022, -0.93).

## Uploaded assets

Set the props' `palette.png` (image `120309854658518`) as the `TextureID` of every mesh,
with the part color white: the uploads don't carry a texture. Use the mesh ID for
`MeshId`; the model ID is the asset in the owner's inventory. The RPK uses `AK47_Bolt`.

All of them were compared with their `.glb` files after uploading: size, facing, triangle count and
palette swatches match.

| Mesh | Model ID | Mesh ID |
| --- | --- | --- |
| `AK47_Body` | `111059982906015` | `134326158948470` |
| `AK47_Bolt` | `136623506525839` | `126167543183148` |
| `AK47_Magazine` | `122769285139329` | `118175374329631` |
| `Barrett50_Barrel` | `82963266304017` | `71065275375997` |
| `Barrett50_Body` | `139126590828901` | `80979012223184` |
| `Barrett50_Bolt` | `116688879262005` | `137087991885491` |
| `Barrett50_Magazine` | `94013442984888` | `134396119688879` |
| `BallLauncher_Barrel` | `72522506622186` | `121117151428337` |
| `BallLauncher_Body` | `126125894954251` | `129544685705831` |
| `BallLauncher_Magazine` | `118227309104345` | `127695756062231` |
| `BallLauncher_Plunger` | `124652321315413` | `133040054735331` |
| `BigCasing` | `100513638734659` | `71942093159239` |
| `BowlingBall` | `92727686330242` | `140689267692726` |
| `Dodgeball` | `110012473278469` | `129222331548311` |
| `Glock_Body` | `81129267725084` | `104860631358865` |
| `Glock_Magazine` | `114875157887264` | `109134966374689` |
| `Glock_Slide` | `114906663322177` | `92138285941341` |
| `HarpoonGun_Body` | `79830067689326` | `127476505096620` |
| `HarpoonGun_Harpoon` | `110618987692949` | `94614334730142` |
| `HarpoonGun_Line` | `125996060039536` | `100894927088990` |
| `HarpoonGun_Reel` | `86858808771262` | `129313350413446` |
| `Kar98_Body` | `107749045133003` | `113472670889862` |
| `Kar98_Bolt` | `105049933920018` | `119621967591001` |
| `M1911_Body` | `91265745679343` | `139153902327227` |
| `M1911_Hammer` | `118403358737763` | `71727899680176` |
| `M1911_Magazine` | `124042262534684` | `100190130141672` |
| `M1911_Slide` | `104361492447941` | `108707744109620` |
| `M240_Belt` | `94792049299443` | `130808340335767` |
| `M240_Body` | `125985176970613` | `122742003675670` |
| `M240_Bolt` | `138637190987131` | `125964541361384` |
| `M240_Cover` | `130899875779447` | `127323103757794` |
| `M240_Magazine` | `125968204083860` | `92213447024058` |
| `M4A4_Body` | `72650242629994` | `82416238612305` |
| `M4A4_ChargingHandle` | `113312870919073` | `108153173108746` |
| `M4A4_Magazine` | `109980966356847` | `130199292402659` |
| `Minigun_Barrels` | `96248892941343` | `100353971136480` |
| `Minigun_Body` | `115492701813944` | `91023114177980` |
| `Minigun_Magazine` | `109123184700779` | `108916854526767` |
| `PistolCasing` | `114436444261299` | `114271217292588` |
| `PumpShotgun_Body` | `84880042033576` | `111646075321139` |
| `PumpShotgun_Pump` | `78840320797599` | `76824938137095` |
| `RifleCasing` | `135249677911318` | `98091566203117` |
| `RifleRound` | `92228263290865` | `122756260151090` |
| `RPK_Body` | `135421996210190` | `96054196641876` |
| `RPK_Magazine` | `93756533422160` | `121018369221149` |
| `SemiShotgun_Body` | `131429671427311` | `85653907975355` |
| `SemiShotgun_Bolt` | `115813923159667` | `128018441956055` |
| `ShotgunShell` | `135682190570183` | `84216929572073` |
| `SKS_Body` | `137897758946037` | `121396787339602` |
| `SKS_Bolt` | `98172173973105` | `125777889763166` |
| `SksClip` | `80296582145332` | `79289626151269` |
| `SksClipRounds` | `127795365049859` | `139279922280786` |

### Published clips

All 50 were downloaded again after uploading and match their KeyframeSequences. In a playtest, each
plays from its ID, with the right length. The Minigun's Reload and Equip are on version 2, for the
new carry handle.

To check a clip after publishing it again, load it with `AssetService:LoadAssetAsync(<ID>)`.
`KeyframeSequenceProvider:GetKeyframeSequenceAsync` can keep returning the old version if it was
used on that ID before.

| Clip | Animation ID |
| --- | --- |
| `AK47_Fire` | `79321232478665` |
| `AK47_Reload` | `94144030348693` |
| `AK47_Equip` | `85687034453909` |
| `Barrett50_Fire` | `106689902065368` |
| `Barrett50_Reload` | `82959370607046` |
| `Barrett50_Equip` | `114136491210446` |
| `Glock_Fire` | `100764794006628` |
| `Glock_Reload` | `140590761976822` |
| `Glock_EarlyReload` | `87541720684442` |
| `Glock_Equip` | `83530445900437` |
| `Kar98_Fire` | `85181912433483` |
| `Kar98_ReloadStart` | `96752826375561` |
| `Kar98_ReloadLoop` | `118084975272236` |
| `Kar98_ReloadEnd` | `93040964977864` |
| `Kar98_Equip` | `86681829864866` |
| `M1911_Fire` | `81042261657710` |
| `M1911_Reload` | `109550465200122` |
| `M1911_EarlyReload` | `73020408429901` |
| `M1911_Equip` | `121479847292873` |
| `M240_Fire` | `123643515719515` |
| `M240_Reload` | `137996369429511` |
| `M240_Equip` | `131242797598519` |
| `Minigun_Fire` | `100733148142017` |
| `Minigun_SpinUp` | `115730150011276` |
| `Minigun_SpinDown` | `86756390791323` |
| `Minigun_Reload` | `88136456957462` |
| `Minigun_Equip` | `94302664090656` |
| `M4A4_Fire` | `98674747168737` |
| `M4A4_Reload` | `136227394985114` |
| `M4A4_Equip` | `74726399520219` |
| `PumpShotgun_Fire` | `100313460408689` |
| `PumpShotgun_ReloadStart` | `130807776120740` |
| `PumpShotgun_ReloadLoop` | `94943117025367` |
| `PumpShotgun_ReloadEnd` | `99792480796382` |
| `PumpShotgun_Equip` | `73238440554601` |
| `RPK_Fire` | `134036209241110` |
| `RPK_Reload` | `71262469871290` |
| `RPK_Equip` | `83072354611823` |
| `SemiShotgun_Fire` | `105613390518219` |
| `SemiShotgun_ReloadStart` | `135640525351248` |
| `SemiShotgun_ReloadLoop` | `138759823128582` |
| `SemiShotgun_ReloadEnd` | `121243790381089` |
| `SemiShotgun_EarlyReloadStart` | `112165235090028` |
| `SemiShotgun_EarlyReloadLoop` | `118032036242279` |
| `SemiShotgun_EarlyReloadEnd` | `131146865057958` |
| `SemiShotgun_Equip` | `80402393292153` |
| `SKS_Fire` | `123423483295707` |
| `SKS_Reload` | `90452264066028` |
| `SKS_EarlyReload` | `92863792739985` |
| `SKS_Equip` | `131993222067065` |

## Continuation work

Left over from putting the guns in the game on 2026-12-26.

### Flaws, fixed on 2026-12-26

- [x] **Right arm through the stock:** the Pump Shotgun, and also the Kar98 and SKS, which have
  the same straight stock. The hand is now 0.2 lower on all three, so the stock lies on top of
  the forearm: `UNDER_STOCK` in `GunClips.luau`, through `palm` in `GunRig.luau`.
- [x] **Kar98, `ReloadLoop`:** the hand and the round go around the right of the stock.
- [x] **Kar98 and Pump Shotgun, casing:** put away before they are cycled, they are cycled when they
  come back, casing included. See `cycles` in [gun-stats](../gun-stats/requirements.md#as-built).
- [x] **Ammo counter:** moved to the bottom left, which reloads hardly ever cover. Touch screens
  have the thumbstick there, so theirs is above the shoot button, in `StarterGui.ShootGui`.
- [x] **Reload sounds:** see [Sounds](#sounds).

### Publish the clips, done on 2026-12-26

- [x] All 50 are on the owner's account, with their IDs in `ReplicatedStorage.GunRigs`. See
  [Published clips](#published-clips).
- [x] The Minigun's new Reload and Equip are published on the IDs they had, and those are back in the rig

### Still to test

- [ ] Gamepad controls, and touch on a real phone. On a simulated iPhone 7, shooting and reloading
  work and nothing overlaps
- [ ] How the guns sound, reloads included: everything in `GunLook.luau` was picked without
  listening, from waveforms at best
- [ ] The balance, in a real round
- [x] The Minigun in play, on 2026-12-26: equipping, spinning, long bursts, whole reloads from empty and
  early, and switching away in the middle of both. Nothing covers the crosshair or shows an arm's end,
  and the barrels turn evenly. On a PC that keeps up 60 FPS, it held that while firing, like the M240.
  Two rounds, a death and a player leaving while it fired left nothing behind.
- [x] **Sounds of a gun put away:** they paused, and went on when it was taken out again. Now they stop.
- [x] **Flash of a gun that is gone:** a round ending within 0.05 seconds of a shot gave an error. Fixed.
- [ ] The Minigun with a real second player. A copy of the character stood in for one, sent the same
  messages: it holds the gun by the grip, facing forward, with flash, sound and tracers. Its barrels
  don't turn for others, as no gun moves in another player's hands.

## Done when

1. The assembled gun matches the size table to within 0.01 studs.
2. Its pieces together are at or under the max triangles.
3. Every piece is watertight, with no n-gons or loose geometry.
4. Renders at rest and with every piece at full travel show no holes, missing insides or
   pieces passing through each other.
5. You can tell which gun it is in first person, and from about 40 studs away.
6. In Studio, the joints turn and slide around the right points, and the hands, muzzle
   and ejection port line up.

Uploads are permanent on the owner's Roblox account, so get approval before each batch.
How to upload is in the project's `CLAUDE.md`.

## To decide

- **RPK drum:** it faces sideways, to fit the 0.45 width. The real one faces forward and
  would need a width of about 0.8.

- **Other players' view:** should they see reloads? That needs a second set of
  animations for the whole character. The models work either way.
