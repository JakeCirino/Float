# Gun models

The 11 guns to model in Blender, split into pieces so that shooting and reloading can be
animated in Roblox Studio, plus the shells, casings and clips those animations need.
Status: all 11 guns and 7 extras are modeled, pass the file checks and were uploaded on
2026-12-26. They stand assembled in `Workspace.PropShowcase.Guns`. All 11 are rigged and
animated too, with 45 clips, published the same day, and the game uses them. See [As built](#as-built) and [Animations as built](#animations-as-built).

**39 meshes:** 32 gun pieces and 7 extras. The RPK's bolt has its own file, but it is the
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

### LMGs (2)

| Gun | Size in Studio (X × Y × Z) | Size in Blender (X × Y × Z) | Target tris | Max tris | Pieces | Batch | Swatches | Must show |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `RPK` | 0.45 × 1.5 × 5.2 | 0.45 × 5.2 × 1.5 | 2000 | 3000 | 3 | 2 | Black, Gray, Rust, Mustard | Drum magazine, long barrel, club-shaped stock, folded bipod |
| `M240` | 0.8 × 1.5 × 6.3 | 0.8 × 6.3 × 1.5 | 2800 | 4200 | 5 | 3 | Black, Gray, Olive, Mustard | Ammo belt into the left side, olive ammo box, carry handle, folded bipod |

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

To run it again, with `rojo serve` connected: `assets/guns/animations/sync.sh on`, then in
Studio `require(ReplicatedStorage.Shared.GunAnimations:Clone()).build(eyes)`, where `eyes` maps
gun names to the CFrame of each rig's camera, then `sync.sh off`. **This replaces the rigs and
clips, including any changes made by hand in the Animation Editor.**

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
- **Spare rounds and clips** are inside the stock until a hand has them, so nothing has to
  be hidden by code.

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
moving pieces uncover. Guns average 2,112 triangles, so 12 held guns are about 25k.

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

SKS clip, relative to `Handle` in Studio axes, with the bolt back: `SksClip` at
(0, 0.665, -0.755), `SksClipRounds` at (0, 0.665, -0.93), sliding down to (0, 0.022, -0.93).

## Uploaded assets

Set the props' `palette.png` (image `120309854658518`) as the `TextureID` of every mesh,
with the part color white: the uploads don't carry a texture. Use the mesh ID for
`MeshId`; the model ID is the asset in the owner's inventory. The RPK uses `AK47_Bolt`.

All 39 were compared with their `.glb` files after uploading: size, facing, triangle
count and palette swatches match.

| Mesh | Model ID | Mesh ID |
| --- | --- | --- |
| `AK47_Body` | `111059982906015` | `134326158948470` |
| `AK47_Bolt` | `136623506525839` | `126167543183148` |
| `AK47_Magazine` | `122769285139329` | `118175374329631` |
| `Barrett50_Barrel` | `82963266304017` | `71065275375997` |
| `Barrett50_Body` | `139126590828901` | `80979012223184` |
| `Barrett50_Bolt` | `116688879262005` | `137087991885491` |
| `Barrett50_Magazine` | `94013442984888` | `134396119688879` |
| `BigCasing` | `100513638734659` | `71942093159239` |
| `Glock_Body` | `81129267725084` | `104860631358865` |
| `Glock_Magazine` | `114875157887264` | `109134966374689` |
| `Glock_Slide` | `114906663322177` | `92138285941341` |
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

All 45 were downloaded again after uploading and match their KeyframeSequences. In a playtest,
each plays from its ID, with the right length.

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

- [x] All 45 are on the owner's account, with their IDs in `ReplicatedStorage.GunRigs`. See
  [Published clips](#published-clips).

### Still to test

- [ ] Gamepad controls, and touch on a real phone. On a simulated iPhone 7, shooting and reloading
  work and nothing overlaps
- [ ] How the guns sound, reloads included: everything in `GunLook.luau` was picked without
  listening, from waveforms at best
- [ ] How hard shots push real rafts
- [ ] The balance, in a real round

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
