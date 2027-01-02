# Custom sounds: tasks

Builds [design.md](design.md). One subagent per task, one at a time, as they share one REAPER. Each task lists what it made.

## 1. Pilot

- [x] Shared tools and the AK47: generators, packer, checker, its handling sounds, and three versions of its shot
  (A realistic, B punchy arcade, C chunky and toy-like)
  - Version A became `AK47_Fired.wav`. B and C, and the first handling sounds, are gone
  - Tools, in `assets/audio/scripts`. The top of each file says how to use it:
    - `synth.py`: noise bands, thumps and shock waves for shots; `metal`, `contact`, `slide` and `heft` for handling
    - `fetch.py find SKS`, `fetch.py get <Name> U_2`: real recordings of guns being handled, CC0
    - `rpp.py`: writes the whole REAPER project from Python: tracks, folders, EQ, compressor, limiter, clipper,
      distortion, delay, reverb, sends, regions, and parts of recordings. Its settings show up in REAPER as normal knobs
    - `AK47.py`: the example to copy. It holds the layers and the mix, with one region per sound
    - `pack.py AK47 MagOut MagIn BoltBack BoltForward` (`Motor:loop` for loops, no names for effects)
    - `check.py <files> --gap 0.12 --pictures <scratch folder>`: numbers, broken rules, spectrograms
    - `preview.py AK47 --gap 0.12 --reload MagOut=0.26 MagIn=1.34 ...`
  - One round of changes: run `<Gun>.py`, `open_project`, `render_regions` into `renders` with `overwrite`, then pack, check
    and look at the PNGs. Call `save_project` at the end. Running `<Gun>.py` again replaces the project, and any change made by hand in it:
    `<Gun>.py layers` leaves it alone
  - REAPER: no dialogs came up. Region numbers start at 1. The clipper leaves peaks at -2 dB, which `pack.py` raises
    to -1. `render_stems` writes each layer on its own, to compare their levels
  - For shots: stop the thump before the next shot, and distort a layer before shaping how it fades. Aim for 20 to 35% of
    the energy below 250 Hz
- [x] `[review]` Listen to the three shots: the user picked A, realistic
- [x] Redo the AK47's handling sounds in two ways: H1 synthesized, H2 from CC0 recordings
  - Made `AK47_Handling_H1.wav` and `AK47_Handling_H2.wav`, both in `src/AK47/AK47.rpp`. To listen: `src/AK47/renders/compare_H.wav`,
    `preview_H1.wav` and `preview_H2.wav`. Once one is picked, take the other out of `AK47.py`, and pack without `--version`
  - H2 comes from the Free Firearm Sound Library: a real AK-47's magazine and bolt, with an AR-15, SKS, PPSh and Carl Gustav layered in.
    `assets/audio/SOURCES.md` has the license, `recordings.tsv` all 440 recordings. It covers the 1911, AR-15, SKS, AK-47, Mosin Nagant, other
    bolt actions, pistols and shotguns. It has nothing for the M240's cover, the Minigun, the ball launchers or the harpoon gun
  - `check.py` has a new column, `1 note`: how much rings at one pitch. The real AK-47 has 7 to 23%, the first sounds 29 to 57%,
    H1 10 to 16%, H2 10 to 19%. It flags more than 25%
  - For handling sounds, whichever is picked: several uneven contacts 10 to 30 ms apart instead of one clean hit, all pitches gone
    within about 30 ms, and a low, dead knock (`heft`) underneath, as the recordings have almost nothing below 250 Hz.
    Never use `ring`, `hit` or `scrape` for them
  - For recordings: find the contacts with `check.py --pictures`, cut 1 ms before them, and layer 2 to 5 different recordings a few
    ms apart. Play them at 0.72 to 0.95 speed for a heavier gun. Put the movement before a slam at the end of the sound before it
- [ ] `[review]` Listen to both, and pick one for every weapon

## 2. Weapons

- [ ] RPK: the shot is made, its handling sounds are not
  - `RPK_Fired.wav` (1.2 s), from `RPK.py`. To hear it after the AK47, one shot and a burst each: `src/RPK/renders/compare_AK47.wav`
  - Apart from the AK47 by 3 to 7 dB less at 800 to 1,600 Hz, more at 200 to 500 Hz and below 80 Hz, one clunk of the bolt at 54 ms instead of two, and a longer tail
  - Handling sounds go from 2 s on in the project, and need a folder track of their own next to `FIRED`
  - Echoes and lumps of the tail that land on the bolt make it sound like a second shot: keep the first echo clear of it (here 77 ms)
- [ ] M4A4: the shot is made, its handling sounds are not
  - `M4A4_Fired.wav` (0.65 s), from `M4A4.py`. To hear it after the AK47 and RPK, one shot and a burst each: `src/M4A4/renders/compare_rifles.wav`
  - Brighter than the AK47 (center 2,030 Hz, not 1,531): twice its share at 2 to 4 kHz, half at 500 to 1,000 Hz, and no more above 8 kHz. The bolt shuts at 63 ms
  - Handling sounds go from 2 s on in the project, in a folder track of their own next to `FIRED`
  - It is 20 dB down after 0.1 s, so the Minigun has to fade well before that to be drier
  - An echo right after the gap (109 ms at first) measured like a second shot. More body from 20 to 60 ms makes a shot louder, more thump makes it quieter
- [ ] SKS: the shot is made, its handling sounds are not
  - `SKS_Fired.wav` (1.1 s), from `SKS.py`. To hear it after the AK47 and M4A4, one shot and a burst each: `src/SKS/renders/compare_rifles.wav`
  - Apart from the AK47 by 4 dB less at 800 to 1,600 Hz and 4 dB more at 250 to 500 Hz (the stock), a sharper first 4 ms, and the bolt after the blast, at 86 and 160 ms
  - Handling sounds go from 2 s on in the project, in a folder track of their own next to `FIRED`
  - For the Kar98: this one is as loud as a peak of -1 dB easily allows, so make that one bigger with length, low end and a longer crack
  - `shape` clips above 0 dB. Too much on `FIRED` flattens the crack, but `limit` alone ducks it and dulls it, so this uses some of both
- [ ] Kar98: the shot is made, its handling sounds are not
  - `Kar98_Fired.wav` (1.9 s), from `Kar98.py`. To hear it after the AK47 and SKS: `src/Kar98/renders/compare_rifles.wav`
  - 3 dB louder than the SKS over 0.4 s, by holding its blast for 80 ms. Brighter in its first 20 ms, 29% below 250 Hz, and no metal at all
  - Handling sounds go from 3 s on in the project. With the AK47's bolt as a stand-in, the tail is 20 dB below it at 0.56 s and 25 dB at 0.76 s
  - For the Barrett50: little here is below 60 Hz, and the tail is at -51 dB by 1.3 s. Go below and beyond both, with the thump apart from the crack
  - Lows of two noise layers can cancel out and leave a hole, and tails can swell: try some seeds, and measure the sum. `Kar98.py` says which were picked
- [ ] Barrett50: the shot is made, its handling sounds are not
  - `Barrett50_Fired.wav` (2.7 s), from `Barrett50.py`. To hear it after the SKS and Kar98: `src/Barrett50/renders/compare_big.wav`
  - Half a dB louder than the Kar98 over 0.4 s, 45% below 250 Hz and twice its share at 35 to 120 Hz. One dull slam at 170 ms, and a tail 6 to 9 dB above the Kar98's after 1 s
  - Handling sounds go from 4 s on in the project, in a folder track of their own next to `FIRED`
  - For small speakers it has the thump twice: as a tone, and distorted with noise at 120 to 350 Hz. Above 150 Hz it is as loud as the Kar98
  - A falling tone longer than about 60 ms looks like a dance music kick: keep it short, with noise at the same pitches after it. For the M240, leave 35 to 80 Hz to this gun
- [ ] M240: the shot is made, its handling sounds are not
  - `M240_Fired.wav` (1 s), from `M240.py`. To hear it after the AK47, RPK and M4A4, one shot and 12 each, then 40 in a row: `src/M240/renders/compare_auto.wav`
  - Lows stop at 60 ms and dip 23 dB between shots (RPK 15). Then a "ka-chunk" at 43 and 66 ms, 17 small, uneven touches of the belt, and 4 dB less around 700 Hz
  - Handling sounds go from 2 s on in the project, in a folder track of their own next to `FIRED`. `links` in `M240.py` is the belt, for the cover and magazine
  - A hard hit after 60 ms, as loud as the shot, looks like a second shot: many soft touches over 20 ms, 5 dB below it, don't
  - For the Minigun: its tone is between the AK47's and the RPK's, so rhythm has to tell it apart. Its belt is at 1 to 5 kHz
- [ ] Minigun: the shot is made, its handling sounds and motor are not
  - `Minigun_Fired.wav` (0.6 s), from `Minigun.py`. To hear 1.5 s each of the M4A4, M240 and this, then 5 s of this: `src/Minigun/renders/compare_auto.wav`
  - In a burst it is 2.5 dB louder than the M240 and 3.6 dB louder than the M4A4. It dips 12 dB between shots, where those dip 19 and 22, so it roars
  - Handling sounds and the motor go from 2 s on in the project, in a folder track of their own next to `FIRED`. The motor has the most room at 600 to 1,000 Hz
  - A burst repeats its first 0.05 s exactly, so one uneven pitch becomes a hum. `steady` makes noise without one, and the other seeds were searched for as a set
  - Distorting the sum (`shape(38)` on `FIRED`) made a burst 2 dB louder. The limiter alone did nothing for it
- [ ] M1911: the shot is made, its handling sounds are not
  - `M1911_Fired.wav` (0.75 s), from `M1911.py`. To hear it after the M4A4 and SKS, one shot and 4 each: `src/M1911/renders/compare_small.wav`
  - No shock wave, so 3% above 4 kHz (M4A4 12%), and a center of 922 Hz (M4A4 2,030). 5 to 11 dB below the M4A4 above 2.5 kHz from 25 to 45 ms. Two dull slams of the slide at 45 and 86 ms
  - Handling sounds go from 2 s on in the project, in a folder track of their own next to `FIRED`
  - Left for the Glock: a shock wave, everything above 2.5 kHz, a body at 600 to 1,500 Hz (this one's is at 125 to 800), and a slide that is lighter, brighter and home by 60 ms
  - A contact is only heard once the blast is out of its way: a blast held for 10 ms with a tau of 12 ms leaves room from 40 ms on
- [ ] Glock: the shot is made, its handling sounds are not
  - `Glock_Fired.wav` (0.55 s), from `Glock.py`. To hear it after the M4A4 and M1911, and in turn with the M1911: `src/Glock/renders/compare_pistols.wav`
  - Center 1,690 Hz (M1911 922, M4A4 2,030). 20 dB down after 56 ms, where those take 96 and 102. The slide hits at 27 and 50 ms, 8 and 13 dB above what is right before it
  - Handling sounds go from 2 s on in the project, in a folder track of their own next to `FIRED`
  - It is the shortest and driest shot, with almost nothing below 80 Hz and a tail 25 dB down by 70 ms: shotguns have all of that to themselves
  - For a slide right behind the blast, hold the blast at full level for 9 ms and let it fall with a tau of 7 ms: no quieter, and out of the way by 25 ms
- [ ] PumpShotgun: the shot is made, its handling sounds are not
  - `PumpShotgun_Fired.wav` (1.6 s), from `PumpShotgun.py`. To hear it after the SKS, Kar98 and Barrett50, two shots each: `src/PumpShotgun/renders/compare_big.wav`
  - Between the SKS and Kar98 in loudness. Center 872 Hz (Kar98 1,527), 46% at 120 to 350 Hz (Kar98 29, Barrett50 34). Falls from the start, where the Kar98 holds for 80 ms
  - Handling sounds go from 3 s on in the project, in a folder track of their own next to `FIRED`. With the AK47's bolt as a stand-in, the tail is 16 dB below it at 0.32 s and 21 dB at 0.52 s
  - Left for the SemiShotgun: a harder front (this one's first 20 ms center at 1,429 Hz, with no single shock wave), a blow that is 20 dB down well before this one's 218 ms, 500 to 1,500 Hz, and any metal
  - For a round boom, take 700 to 3,000 Hz out of the blast and put it in the first 20 ms: as loud on small speakers, and no longer like the Kar98
- [ ] SemiShotgun: the shot is made, its handling sounds are not
  - `SemiShotgun_Fired.wav` (1 s), from `SemiShotgun.py`. To hear it after the SKS, M1911 and PumpShotgun, and in turn with the last: `src/SemiShotgun/renders/compare_shotguns.wav`
  - Apart from the PumpShotgun by a harder front (first 20 ms center at 1,708 Hz, not 1,429), a blow that is 14 dB down after 75 ms (there 6), and the bolt: back at 84 ms, shell out, shut at 188 ms
  - The bolt centers at about 900 Hz, the SKS's at 1,700 and 3,000. Below 150 Hz, -49 dB is left when the next shot comes at 0.4 s
  - Handling sounds go from 2 s on in the project, in a folder track of their own next to `FIRED`. `bolting_shut` is the bolt, for BoltForward
  - A single spike in the bolt peaked as high as the blast, like a second shot. `drive` on the contact took 2 dB off its peak and kept it as loud
- [ ] Ball launchers: the three shots are made, their one set of handling sounds is not
  - `BeachBallLauncher_Fired.wav` (0.5 s), `DodgeballLauncher_Fired.wav` (0.6 s) and `BowlingBallLauncher_Fired.wav` (1.2 s), all from `BallLauncher.py`. To hear them after the AK47: `src/BallLauncher/renders/compare_launchers.wav`
  - No jump in pressure, and 4 to 12% above 2 kHz (AK47 21). Each has a hollow note that falls: 455 to 350 Hz, 232 to 165 and 104 to 64, 20 dB down after 41, 60 and 104 ms. The bowling ball grinds up the tube for 40 ms first (`LEAVES`)
  - Handling sounds go from 7 s on in the project, in a folder track of their own. `pack.py BallLauncher MagOut MagIn` packs them. `preview.py` can't find the shots, as they have other names
  - For the HarpoonGun: `tube` in `synth.py` is the hollow note, and `puff` in `BallLauncher.py` the air. Left for it: everything above 2 kHz, hiss, metal, and a hard front
  - A note made by one clean push rings like a xylophone. Blowing noise into the tube makes it breathy. Air through it for 2 to 7 ms gets its color without a note
- [ ] HarpoonGun: the shot is made, its handling sounds and the reel are not
  - `HarpoonGun_Fired.wav` (0.9 s), from `HarpoonGun.py`. To hear it after the Glock and the ball launchers: `src/HarpoonGun/renders/compare_air.wav`
  - Center 2,889 Hz (Glock 1,690, dodgeball 584), 12% below 250 Hz (dodgeball 55), 1 dB louder than the dodgeball. Sear at 0 ms, piston at 17, the zing until 200, then hiss
  - The reel has 300 to 1,500 Hz to itself from 50 ms on: the shot is at -42 dB or less there, and the zing at 2.5 to 7.5 kHz
  - Handling sounds and the reel go from 2 s on in the project, in a folder track of their own next to `FIRED`. `shaft` in `HarpoonGun.py` is steel sliding on steel, for HarpoonIn
  - For metal without a note: 30 equally loud, uneven pitches that ring for 65 ms. With 64, or with hiss only 10 dB below them, it measured like plain noise

## 3. Effects

- [ ] Hit, Crack and Click
  - Made, without the Click: `Hit.wav` (0.24 s) and `Crack.wav` (1.2 s), from `Hit.py` and `Crack.py`, each in a project of its own. To hear them, also in gunfire:
    `src/Hit/renders/preview.wav` (AK47) and `src/Crack/renders/preview.wav` (Minigun)
  - Hit at 0.25 is 4 dB over the AK47 (0.5) above 2.8 kHz, but 1 dB under the Minigun. If it gets lost there, play it at 0.35. 12 a second show no pitch
  - Crack at 0.8 is 5 to 6 dB over both guns above 2.8 kHz for its first 0.4 s, and on each big break 12 to 21 dB (AK47) or 9 to 16 (Minigun). Tearing that gets louder until the next break is what no gun does
  - `splinters` in `synth.py` is new: many tiny breaks, each at a pitch of its own. Sharing one body, as with `metal`, made them ring (`1 note` 25%, now 11)
- [x] Tick and Coins
  - `Tick.wav` (0.045 s) and `Coins.wav` (0.34 s), from `Tick.py` and `Coins.py`, each in a project of its own. To hear them: `src/Tick/renders/preview.wav`
    (20 a second) and `src/Coins/renders/preview.wav` (at six speeds, then over the AK47)
  - No script plays `MoneyEffects.Tick`. If each payment did, the Minigun would be the fastest, with one every 0.05 s: Tick is shorter than that, so nothing is cut off
  - In the place, set Coins to `PlaybackSpeed` 1, `PlaybackRegion` 0 to 0.34 and `Volume` 0.5 (up to 0.7 if gunfire hides it), and bypass `CoinsFilter`. Tick: region 0 to 0.045, volume 0.15
  - A coin whose lowest pitch rings longest is a little bell (`1 note` 83%). Six coins at once, equally loud and dying together, have 14 to 15%. Check each clink alone, as the whole hides it
- [x] LagoonRush and LagoonGroan
  - `LagoonRush.wav` (a loop of 7.3 s) and `LagoonGroan.wav` (4.6 s), from `LagoonRush.py` and `LagoonGroan.py`, each in a project of its own. To hear them:
    `src/LagoonRush/renders/preview.wav` (the loop three times, seams at 7.3 and 14.6 s) and `src/LagoonGroan/renders/preview.wav` (alone, at 5.6 s with the thin leaks, at 7.6 s the flood)
  - In the lagoon place, `Leak2`. Rush: `Looping` on, `PlaybackRegion` and `LoopRegion` both 0.05 to 7.35, attributes `ThinVolume` 0.06 and `FullVolume` 0.5. Groan: `PlaybackRegion` 0 to 4.6,
    `Volume` 1, neither attribute. `PlaybackSpeed` 1 for both. These volumes are a proposal: the ones in the place weren't looked up. With them the groan is over the rush for 2 s, level with it until 3.3 s, then under it
  - `LagoonFlood.client.luau` plays the rush at `ThinVolume` all the time outside the flood, so much longer than 18 s. At full volume it is heard from 2.5 to 14 s
  - `pack.py LagoonRush LagoonRush:loop` is how to pack an effect that repeats: new in `pack.py`, the rest of it does what it did
  - For noise that isn't a radio: let each band wander by itself, and use real bubbles. For a loop, let what wanders come back around, but not the noise. For steel that groans: only knocks,
    through few pitches that bend (38, as 100 measured like plain noise), and one pair of plates that pulls at the others

## 4. Into the game

- [x] Compare all shots side by side: loudness, length, and whether they can be told apart
  - All in one file: `src/renders/all_shots.wav` (66 s), and effects in `src/renders/all_effects.wav` (22 s)
  - Average difference over 24 bands and the first 0.3 s: 9.3 dB between two typical shots. Closest are Barrett50 and Kar98 (3.2), RPK and SKS (3.3),
    PumpShotgun and SKS, AK47 and SKS (3.7). Most of those differ a lot in rhythm. Only ears can tell for the Barrett50 and Kar98
- [ ] `[review]` Waiting for the user since 2027-01-01: H1 or H2 for handling sounds, changes to shots, and whether the counter should tick
- [ ] Handling sounds of every weapon, and the Click, in the style picked. One agent per weapon: the one that made its shot knows it best
- [ ] `[review]` Listen to everything, and approve the uploads
- [ ] Upload, and list the asset IDs here
- [ ] `GunLook.luau`, `Install.luau` and the `AudioPlayer`s in the place
- [ ] Playtest: every weapon's shot and reload, bursts on the fast guns, loops, hits, breaks and money
