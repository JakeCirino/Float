# Custom sounds: tasks

Builds [design.md](design.md). One subagent per task, one at a time, as they share one REAPER. Each task lists what it made.

## 1. Pilot

- [x] Shared tools and the AK47: generators, packer, checker, its handling sounds, and three versions of its shot
  (A realistic, B punchy arcade, C chunky and toy-like)
  - Version A became `AK47_Fired.wav`. B and C, and the first handling sounds, are gone
  - Tools, in `assets/audio/scripts`. The top of each file says how to use it:
    - `synth.py`: noise bands, thumps and shock waves for shots; `heft` for handling (`metal`, `contact` and `slide` too, where no recording exists)
    - `fetch.py find SKS`, `fetch.py get <Name> U_2`: real recordings of guns being handled, CC0
    - `rpp.py`: writes the whole REAPER project from Python: tracks, folders, EQ, compressor, limiter, clipper,
      distortion, delay, reverb, sends, regions, and parts of recordings. Its settings show up in REAPER as normal knobs.
      `p.handling` makes all handling sounds from a table of cuts
    - `AK47.py`: the example to copy. It holds the layers and the mix, with one region per sound
    - `pack.py AK47 MagOut MagIn BoltBack BoltForward` (`Motor:loop` for loops, no names for effects)
    - `check.py <files> --gap 0.12 --pictures <scratch folder>`: numbers, broken rules, spectrograms. `--contacts` lists every contact in a recording
    - `preview.py AK47 --gap 0.12 --reload MagOut=0.26 MagIn=1.34 ...`, and `preview.py RPK --compare AK47` for the handling sounds of both
  - One round of changes: run `<Gun>.py`, `open_project`, `render_regions` into `renders` with `overwrite`, then pack, check
    and look at the PNGs. Call `save_project` at the end. Running `<Gun>.py` again replaces the project, and any change made by hand in it:
    `<Gun>.py layers` leaves it alone
  - REAPER: no dialogs came up. Region numbers start at 1. The clipper leaves peaks at -2 dB, which `pack.py` raises
    to -1. `render_stems` writes each layer on its own, to compare their levels
  - For shots: stop the thump before the next shot, and distort a layer before shaping how it fades. Aim for 20 to 35% of
    the energy below 250 Hz
- [x] `[review]` Listen to the three shots: the user picked A, realistic
- [x] Redo the AK47's handling sounds in two ways: H1 synthesized, H2 from CC0 recordings
  - H2 is now `AK47_Handling.wav`, the same to the byte. H1 is gone, and `--version` with it: both are only in git, in commit 45861d3
  - H2 comes from the Free Firearm Sound Library: a real AK-47's magazine and bolt, with an AR-15, SKS, PPSh and Carl Gustav layered in.
    `assets/audio/SOURCES.md` has the license, `recordings.tsv` all 440 recordings. It covers the 1911, AR-15, SKS, AK-47, Mosin Nagant, other
    bolt actions, pistols and shotguns. It has nothing for the M240's cover, the Minigun, the ball launchers or the harpoon gun
  - `check.py` has a new column, `1 note`: how much rings at one pitch. The real AK-47 has 7 to 23%, the first sounds 29 to 57%,
    H1 10 to 16%, H2 10 to 19%. It flags more than 25%
  - For handling sounds: several uneven contacts 10 to 30 ms apart instead of one clean hit, all pitches gone
    within about 30 ms, and a low, dead knock (`heft`) underneath, as the recordings have almost nothing below 250 Hz.
    Never use `ring`, `hit` or `scrape` for them. H1 was made with `metal`, `contact` and `slide`: only for what no recording has
  - For recordings: find the contacts with `check.py --contacts`, cut 1 ms before them, and layer 2 to 5 different recordings a few
    ms apart. Play them at 0.72 to 0.95 speed for a heavier gun. Put the movement before a slam at the end of the sound before it
- [x] `[review]` Listen to both, and pick one for every weapon: the user picked H2, recordings, on 2027-01-01

## 2. Weapons

- [x] RPK: its shot and its handling sounds
  - `RPK_Fired.wav` (1.2 s), from `RPK.py`. To hear it after the AK47, one shot and a burst each: `src/RPK/renders/compare_AK47.wav`
  - Apart from the AK47 by 3 to 7 dB less at 800 to 1,600 Hz, more at 200 to 500 Hz and below 80 Hz, one clunk of the bolt at 54 ms instead of two, and a longer tail
  - `RPK_Handling.wav` (1.95 s): MagOut 0.36 s, MagIn 0.4, BoltBack 0.17, BoltForward 0.42, all from recordings. To hear each after the AK47's: `src/RPK/renders/compare_handling.wav`
  - Each has the AK47's own catch or bolt in it, at 0.72 to 0.8 speed, so they are related. Apart by a center of 2,050 to 2,850 Hz (AK47 2,660 to 4,630), more at
    350 to 1,400 Hz in the magazine and below 180 Hz in the bolt, a drum that drags and comes free 0.13 s in (AK47 0.1), rounds that settle in it, and 0.1 s of shaking after the bolt shuts
  - Echoes and lumps of the tail that land on the bolt make it sound like a second shot: keep the first echo clear of it (here 77 ms)
- [x] M4A4: its shot and its handling sounds
  - `M4A4_Fired.wav` (0.65 s), from `M4A4.py`. To hear it after the AK47 and RPK, one shot and a burst each: `src/M4A4/renders/compare_rifles.wav`
  - Brighter than the AK47 (center 2,030 Hz, not 1,531): twice its share at 2 to 4 kHz, half at 500 to 1,000 Hz, and no more above 8 kHz. The bolt shuts at 63 ms
  - `M4A4_Handling.wav` (1.3 s): MagOut 0.2 s, MagIn 0.2, BoltBack 0.1, BoltForward 0.2, all from the AR-15 at nearly its own speed. To hear each after the AK47's: `src/M4A4/renders/compare_handling.wav`
  - The brightest and shortest set of the rifles: centers of 2,630 to 4,380 Hz, 8 to 11% below 250 Hz (AK47 10 to 20), and each contact is 20 dB down after 12 to 30 ms. One contact per sound, two in MagOut. Its BoltForward comes 0.1 s after BoltBack, not 0.12
  - It is 20 dB down after 0.1 s, so the Minigun has to fade well before that to be drier
  - An echo right after the gap (109 ms at first) measured like a second shot. More body from 20 to 60 ms makes a shot louder, more thump makes it quieter
- [x] SKS: its shot and its handling sounds
  - `SKS_Fired.wav` (1.1 s), from `SKS.py`. To hear it after the AK47 and M4A4, one shot and a burst each: `src/SKS/renders/compare_rifles.wav`
  - Apart from the AK47 by 4 dB less at 800 to 1,600 Hz and 4 dB more at 250 to 500 Hz (the stock), a sharper first 4 ms, and the bolt after the blast, at 86 and 160 ms
  - `SKS_Handling.wav` (2.06 s): BoltOpen 0.18 s, ClipIn 0.14, RoundsIn 0.22, ClipOut 0.1, BoltBack 0.12, BoltForward 0.3, from the SKS and seven other guns. To hear the bolt after the AK47's, then all: `src/SKS/renders/compare_handling.wav`
  - One contact in each, and RoundsIn is one push of 78 ms that ends in a stop. Duller than the AK47's bolt (BoltForward 1,990 Hz, not 4,630), with a wooden body that holds for 16 ms. Centers of
    1,990 to 3,470 Hz. From loud to soft: BoltForward, RoundsIn and BoltOpen, BoltBack, ClipIn, ClipOut
  - Two markers come late: the rounds are pushed down from 0.94 to 1.1 s, but RoundsIn is at 1.1, and the clip comes off at 1.24 to 1.36, but ClipOut is at 1.56. So the stop is heard 0.08 s after the
    rounds are down. Moving the markers would be better, but the clips have to be published again for that
  - For the Kar98: this one is as loud as a peak of -1 dB easily allows, so make that one bigger with length, low end and a longer crack
  - `shape` clips above 0 dB. Too much on `FIRED` flattens the crack, but `limit` alone ducks it and dulls it, so this uses some of both
- [x] Kar98: its shot and its handling sounds
  - `Kar98_Fired.wav` (1.9 s), from `Kar98.py`. To hear it after the AK47 and SKS: `src/Kar98/renders/compare_rifles.wav`
  - 3 dB louder than the SKS over 0.4 s, by holding its blast for 80 ms. Brighter in its first 20 ms, 29% below 250 Hz, and no metal at all
  - `Kar98_Handling.wav` (1.01 s): BoltBack 0.2 s, BoltForward 0.26, ShellIn 0.15, from the Mosin Nagant and four other bolt actions, with a little of a shotgun under the round. To hear the bolt after the SKS's, then all: `src/Kar98/renders/compare_handling.wav`
  - BoltForward shuts, and turns down 0.1 s later, just as loud. ShellIn is a brass snap (2,880 Hz) after a short slide, and 6 dB quieter than the bolt, as it plays up to five times in a row. The shot's tail is 21 dB below BoltBack and 23 dB below BoltForward
  - BoltBack is marked when the bolt is all the way back, so lifting and drawing it can't be heard. It also plays as a reload starts, where the bolt stays open: so the push forward in it is quiet
  - For the Barrett50: little here is below 60 Hz, and the tail is at -51 dB by 1.3 s. Go below and beyond both, with the thump apart from the crack
  - Lows of two noise layers can cancel out and leave a hole, and tails can swell: try some seeds, and measure the sum. `Kar98.py` says which were picked
- [x] Barrett50: its shot and its handling sounds
  - `Barrett50_Fired.wav` (2.7 s), from `Barrett50.py`. To hear it after the SKS and Kar98: `src/Barrett50/renders/compare_big.wav`
  - Half a dB louder than the Kar98 over 0.4 s, 45% below 250 Hz and twice its share at 35 to 120 Hz. One dull slam at 170 ms, and a tail 6 to 9 dB above the Kar98's after 1 s
  - `Barrett50_Handling.wav` (2.2 s): MagOut 0.42 s, MagIn 0.5, BoltBack 0.18, BoltForward 0.5, from eight guns at 0.52 to 0.7 speed. To hear each after the RPK's: `src/Barrett50/renders/compare_handling.wav`
  - The lowest set: centers of 1,260 to 1,570 Hz (RPK 2,050 to 2,840), 26 to 36% below 250 Hz (RPK 18 to 25), and no more than 22% at one pitch. For the M240, stay between the two
  - For small speakers it has the thump twice: as a tone, and distorted with noise at 120 to 350 Hz. Above 150 Hz it is as loud as the Kar98
  - A falling tone longer than about 60 ms looks like a dance music kick: keep it short, with noise at the same pitches after it. For the M240, leave 35 to 80 Hz to this gun
- [x] M240: its shot and its handling sounds
  - `M240_Fired.wav` (1 s), from `M240.py`. To hear it after the AK47, RPK and M4A4, one shot and 12 each, then 40 in a row: `src/M240/renders/compare_auto.wav`
  - Lows stop at 60 ms and dip 23 dB between shots (RPK 15). Then a "ka-chunk" at 43 and 66 ms, 17 small, uneven touches of the belt, and 4 dB less around 700 Hz
  - `M240_Handling.wav` (3.51 s): CoverOpen 0.55 s, MagOut 0.42, MagIn 0.6, CoverClosed 0.3, BoltBack 0.19, BoltForward 0.45, all from recordings. To hear those the RPK has after its own: `src/M240/renders/compare_handling.wav`
  - Between the RPK and Barrett50: centers of 1,460 to 2,040 Hz, 23 to 32% below 250 Hz, 14 to 19% at one pitch. The cover is steel only: bolts, magazines and a hinged hatch, of rifles and submachine guns. It opens 2 dB softer than it shuts
  - The belt is `links` in `M240.py`: brass rounds from magazines being loaded, in soft runs 18 dB or more below the blows. It has no markers: CoverOpen ends with it being lifted out, MagIn with it being laid in, and CoverClosed with the charging handle being drawn.
    CoverOpen is marked when the cover is all the way up, so unlatching it, 0.24 s earlier, can't be heard
  - A hard hit after 60 ms, as loud as the shot, looks like a second shot: many soft touches over 20 ms, 5 dB below it, don't
  - For the Minigun: its tone is between the AK47's and the RPK's, so rhythm has to tell it apart. Its belt is at 1 to 5 kHz
- [x] Minigun: its shot, its handling sounds and its motor
  - `Minigun_Fired.wav` (0.6 s), from `Minigun.py`. To hear 1.5 s each of the M4A4, M240 and this, then 5 s of this: `src/Minigun/renders/compare_auto.wav`
  - In a burst it is 2.5 dB louder than the M240 and 3.6 dB louder than the M4A4. It dips 12 dB between shots, where those dip 19 and 22, so it roars
  - `Minigun_Handling.wav` (11.27 s): MagOut 0.5 s, MagIn 0.42, BarrelsTurned 1.15, all from recordings, and Motor, a loop of 8.5 s from 2.72 to 11.22. To hear MagOut and MagIn after the Barrett50's: `src/Minigun/renders/compare_handling.wav`
  - The lowest set: centers of 1,090 to 1,260 Hz, 24 to 35% below 250 Hz, 17 to 18% at one pitch. BarrelsTurned follows the clip: a clunk each time a barrel comes around (0.23, 0.35, 0.51 and, when they stop, 0.9 s), with the clicks of a revolver in between
  - The motor is synthesized: a low hum (160 Hz at 0.85, the speed while firing), a whirr and a little air, with a flutter of 60 a second. Nothing in it stands out, as that would come back with each round of the loop:
    each pitch is kept as loud all the way through (`evened` in `Minigun.py`). One round lasts 10 s at 0.85, as long as a full magazine
  - Play the motor at 0.14, which is 0.28 times the shot. It is then 18 dB under a burst. Alone, and with 2 s of shots over it: the end of `src/Minigun/renders/preview.wav`, from 15.9 s on
  - Tones that go on under a burst have to be multiples of 20 Hz, as its own are. One of 799 Hz next to 800 swells once a second
  - A burst repeats its first 0.05 s exactly, so one uneven pitch becomes a hum. `steady` makes noise without one, and the other seeds were searched for as a set
  - Distorting the sum (`shape(38)` on `FIRED`) made a burst 2 dB louder. The limiter alone did nothing for it
- [x] M1911: its shot and its handling sounds
  - `M1911_Fired.wav` (0.75 s), from `M1911.py`. To hear it after the M4A4 and SKS, one shot and 4 each: `src/M1911/renders/compare_small.wav`
  - No shock wave, so 3% above 4 kHz (M4A4 12%), and a center of 922 Hz (M4A4 2,030). 5 to 11 dB below the M4A4 above 2.5 kHz from 25 to 45 ms. Two dull slams of the slide at 45 and 86 ms
  - `M1911_Handling.wav` (1.14 s): MagOut 0.25 s, MagIn 0.24, SlideForward 0.25, mostly from a 1911 at 0.62 to 0.8 speed. To hear each, then the Glock's: `src/Glock/renders/compare_handling.wav`
  - Duller and heavier than the Glock: centers of 2,220 to 3,140 Hz, 14 to 16% below 250 Hz (Glock 2,440 to 3,340 and 9 to 12%). The magazine slides down the grip for 0.13 s, as in the clip, then comes free
  - Left for the Glock: a shock wave, everything above 2.5 kHz, a body at 600 to 1,500 Hz (this one's is at 125 to 800), and a slide that is lighter, brighter and home by 60 ms
  - A contact is only heard once the blast is out of its way: a blast held for 10 ms with a tau of 12 ms leaves room from 40 ms on
- [x] Glock: its shot and its handling sounds
  - `Glock_Fired.wav` (0.55 s), from `Glock.py`. To hear it after the M4A4 and M1911, and in turn with the M1911: `src/Glock/renders/compare_pistols.wav`
  - Center 1,690 Hz (M1911 922, M4A4 2,030). 20 dB down after 56 ms, where those take 96 and 102. The slide hits at 27 and 50 ms, 8 and 13 dB above what is right before it
  - `Glock_Handling.wav` (1.01 s): MagOut 0.22 s, MagIn 0.19, SlideForward 0.2, from a Walther PPQ at 0.78 to 0.9 speed, with a small Ruger and an AR-15 under it
  - Nearly as long as the M1911 (20 dB down after 54 and 50 ms, there 62 and 54) and about 200 Hz brighter. What tells them apart is its plastic frame: 3 to 8 dB more at 300 to 600 Hz,
    3 to 4 dB less at 1,200 to 2,400 Hz, and less below 150 Hz
  - It is the shortest and driest shot, with almost nothing below 80 Hz and a tail 25 dB down by 70 ms: shotguns have all of that to themselves
  - For a slide right behind the blast, hold the blast at full level for 9 ms and let it fall with a tau of 7 ms: no quieter, and out of the way by 25 ms
- [x] PumpShotgun: its shot and its handling sounds
  - `PumpShotgun_Fired.wav` (1.6 s), from `PumpShotgun.py`. To hear it after the SKS, Kar98 and Barrett50, two shots each: `src/PumpShotgun/renders/compare_big.wav`
  - Between the SKS and Kar98 in loudness. Center 872 Hz (Kar98 1,527), 46% at 120 to 350 Hz (Kar98 29, Barrett50 34). Falls from the start, where the Kar98 holds for 80 ms
  - `PumpShotgun_Handling.wav` (1 s): PumpBack 0.2 s, PumpForward 0.3, ShellIn 0.1, from a Model 12 and a Nova, with a Charles Daly, an AR-15 and a PPSh for the body. To hear them, then the SemiShotgun's: `src/SemiShotgun/renders/compare_handling.wav`
  - One contact for each stroke. Back is hollow and short (1,600 Hz, 5% below 250 Hz), then the slide runs forward, 25 dB below it. Forward is one heavy blow that locks (1,710 Hz, 22%), and fades
    more than twice as slowly below 1 kHz. In their first 30 ms they are 18 and 22 dB over the shot's tail, and 21 dB or more over it above 1 kHz
  - ShellIn is one soft tick, 8 dB quieter than the pump, as it plays up to six times in a row
  - Left for the SemiShotgun: a harder front (this one's first 20 ms center at 1,429 Hz, with no single shock wave), a blow that is 20 dB down well before this one's 218 ms, 500 to 1,500 Hz, and any metal
  - For a round boom, take 700 to 3,000 Hz out of the blast and put it in the first 20 ms: as loud on small speakers, and no longer like the Kar98
- [x] SemiShotgun: its shot and its handling sounds
  - `SemiShotgun_Fired.wav` (1 s), from `SemiShotgun.py`. To hear it after the SKS, M1911 and PumpShotgun, and in turn with the last: `src/SemiShotgun/renders/compare_shotguns.wav`
  - Apart from the PumpShotgun by a harder front (first 20 ms center at 1,708 Hz, not 1,429), a blow that is 14 dB down after 75 ms (there 6), and the bolt: back at 84 ms, shell out, shut at 188 ms
  - The bolt centers at about 900 Hz, the SKS's at 1,700 and 3,000. Below 150 Hz, -49 dB is left when the next shot comes at 0.4 s
  - `SemiShotgun_Handling.wav` (0.67 s): ShellIn 0.17 s, BoltForward 0.3, from three pump shotguns and four other guns
  - ShellIn is duller than the pump gun's (1,490 Hz, not 1,940), with a gate that claps shut 50 ms later. BoltForward (1,910 Hz) fades like the bolt in the shot, with the same second knock at 11 ms
  - A single spike in the bolt peaked as high as the blast, like a second shot. `drive` on the contact took 2 dB off its peak and kept it as loud
- [x] Ball launchers: their three shots, and one set of handling sounds
  - `BeachBallLauncher_Fired.wav` (0.5 s), `DodgeballLauncher_Fired.wav` (0.6 s) and `BowlingBallLauncher_Fired.wav` (1.2 s), all from `BallLauncher.py`. To hear them after the AK47: `src/BallLauncher/renders/compare_launchers.wav`
  - No jump in pressure, and 4 to 12% above 2 kHz (AK47 21). Each has a hollow note that falls: 455 to 350 Hz, 232 to 165 and 104 to 64, 20 dB down after 41, 60 and 104 ms. The bowling ball grinds up the tube for 40 ms first (`LEAVES`)
  - `BallLauncher_Handling.wav` (0.86 s), for all three at pitch 1: MagOut 0.36 s, MagIn 0.3, from the steel of five bolt action rifles and a PPSh. To hear the PumpShotgun's, then these: `src/BallLauncher/renders/compare_handling.wav`
  - What comes out is a pair of big gas canisters with a handle on top, not balls. So: one solid knock as their collar locks or lets go, then one burst of gas, 50 ms later in MagOut and 62 in MagIn. Only a soft touch
    follows in MagOut, 18 dB down, as they swing free. The knocks center at 1,420 to 1,550 Hz, and have 11 to 12% at one pitch
  - The gas is made, not recorded (`release`, its own track): smooth noise through a short tube, as in the shots, with a small pop under it in MagOut. It starts within 1 ms, stays full for 8 to 11, and its highest pitches go first
  - `pack.py BallLauncher MagOut MagIn` packs them, and `preview.py BallLauncher --shot DodgeballLauncher` plays them with a shot
  - For the HarpoonGun: `tube` in `synth.py` is the hollow note, and `puff` in `BallLauncher.py` the air. Left for it: everything above 2 kHz, hiss, metal, and a hard front
  - A note made by one clean push rings like a xylophone. Blowing noise into the tube makes it breathy. Air through it for 2 to 7 ms gets its color without a note
- [x] HarpoonGun: its shot, its handling sounds and the reel
  - `HarpoonGun_Fired.wav` (0.9 s), from `HarpoonGun.py`. To hear it after the Glock and the ball launchers: `src/HarpoonGun/renders/compare_air.wav`
  - Center 2,889 Hz (Glock 1,690, dodgeball 584), 12% below 250 Hz (dodgeball 55), 1 dB louder than the dodgeball. Sear at 0 ms, piston at 17, the zing until 200, then hiss
  - The reel has 300 to 1,500 Hz to itself from 50 ms on: the shot is at -42 dB or less there, and the zing at 2.5 to 7.5 kHz
  - `HarpoonGun_Handling.wav` (5.8 s): HarpoonIn 0.95 s, HarpoonHome 0.35, and Motor, the reel, a loop of 4 s from 1.75 to 5.75. To hear the ball launchers', then these: `src/HarpoonGun/renders/compare_handling.wav`
  - HarpoonIn follows the clip up to HarpoonHome: the tail goes in the ring, nothing for 0.15 s as the hand lets go, and from 0.25 s on the crank pulls the shaft down the barrel, with the clicks of a ratchet.
    HarpoonHome is a clunk, and the catch 46 ms later. Centers of 1,250 and 1,580 Hz, 16 and 18% at one pitch. All from recordings (six bolt and pump guns, a PPSh and an AR-15)
  - The reel is rope and a gear: an AR-15's stock being slid, from recordings, at a half and a quarter of its speed, with a synthesized rumble of the drum, and dull ticks of a ratchet 3 dB under all that. 78 ticks a second at speed 1
  - Play it at 0.55, as loud as the shot, at the speeds it has now: 1.3 to 0.9 (Fire), 0.5 to 0.8 (Pull). It is as loud in both, and ticks 39 to 62 times a second in Pull, which is a purr: the first one, with 21 to 34, was too clicky
  - 77% of it is at 300 to 1,500 Hz, where the shot is quiet from 50 ms on. At 0.8 its level stays within 1 dB, and no pitch is more than 3 dB over those around it. The seam can't be seen: the step there is smaller than most
  - The game only ever plays its first 0.8 s, as it starts over each time. So that is as even as the rest
  - For metal without a note: 30 equally loud, uneven pitches that ring for 65 ms. With 64, or with hiss only 10 dB below them, it measured like plain noise

## 3. Effects

- [x] Hit, Crack and Click
  - `Hit.wav` (0.24 s) and `Crack.wav` (1.2 s), from `Hit.py` and `Crack.py`, each in a project of its own. To hear them, also in gunfire:
    `src/Hit/renders/preview.wav` (AK47) and `src/Crack/renders/preview.wav` (Minigun)
  - Hit at 0.25 is 4 dB over the AK47 (0.5) above 2.8 kHz, but 1 dB under the Minigun. If it gets lost there, play it at 0.35. 12 a second show no pitch
  - Crack at 0.8 is 5 to 6 dB over both guns above 2.8 kHz for its first 0.4 s, and on each big break 12 to 21 dB (AK47) or 9 to 16 (Minigun). Tearing that gets louder until the next break is what no gun does
  - `splinters` in `synth.py` is new: many tiny breaks, each at a pitch of its own. Sharing one body, as with `metal`, made them ring (`1 note` 25%, now 11)
  - `Click.wav` (0.06 s), from `Click.py`: a tiny catch, and 14 ms later the hammer, from dry fires of a Mosin Nagant, a Model 12 and a Mossberg at half speed or a bit more. Center 2,980 Hz, 13% at one pitch, 20 dB down after 36 ms
  - Play the Click at 0.25, not 0.4: that is between the handling sounds of the Glock and the AK47. How loud the stock one was isn't known. In the place, `PlaybackRegion` 0 to 0.06
  - To hear the Click: `src/Click/renders/preview.wav`, three times up close, then twice after a shot of the Glock (2 s), AK47 (3.6 s) and Barrett50 (5.2 s), as loud as in the game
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
- [ ] `[review]` Waiting for the user since 2027-01-01: changes to shots, and whether the counter should tick
- [x] Handling sounds of every weapon, and the Click, from recordings, as for the AK47. One agent at a time, in these groups:
  - [x] AK47 (take H1 out) and RPK, and the shared code for cutting and layering recordings
    - Copy `RPK.py`: `hefts()` makes a layer `<Sound>_heft` for each sound, `HANDLING` has the cuts, and `p.handling(2, HANDLING, tone=[...])` does the
      rest: tracks, effects and a region for each sound. Start where the weapon's notes above say. `tone` is the EQ: lower and duller for a heavier gun
    - Steps: `fetch.py get <Gun> ...` more than you need, `check.py <recordings> --contacts` to pick from, run `<Gun>.py`, `open_project`, `render_regions` with only the
      handling regions (`region_indices` from 2 on), so that `_Fired.wav` stays the same to the byte, then `pack.py`, `check.py`, `preview.py`. Delete the recordings that weren't used
    - One cut that rings for over 30 ms makes the whole sound ring: rattles of an empty magazine are the worst. Two rattles on top of each other hide it
    - Dark contacts, rare in the library: D_2 at 5.069 and 8.083, D_3 at 1.621, P_6 at 0.279. Rounds moving in a magazine: C_15 at 1.865, C_16 at 3.436. A drag that gets louder: N_11 at 2.231
    - Time the pieces to the clip: the magazine takes 0.12 s to come loose (RPK 0.144), and BoltForward is always 0.12 s after BoltBack, so the run forward ends there
    - For the loudest handling sound to be a third as loud as the shot, play the file at 0.59 (AK47) and 0.6 (RPK) times the shot's volume. `preview.py` prints this
  - [x] M4A4, SKS, Kar98 and Barrett50
    - Times the shot's volume: M4A4 0.58, SKS 0.62, Kar98 0.88, Barrett50 0.78. All six sets so far in a row, equally loud, each sound and then the reload: `src/renders/handling_rifles.wav` (39 s, from before the first listen: M4A4, SKS and Kar98 have changed).
      They start at 0 (AK47), 6 (RPK), 12.6 (M4A4), 18 (SKS), 24.8 (Kar98) and 32.2 s (Barrett50)
    - Read the clip before cutting: many markers are at the end of a movement, and what comes before it has no marker
    - For the PumpShotgun: `preview.py --worked PumpBack=0.32 PumpForward=0.52` plays the pump over each shot. That is new, the rest of `preview.py` does what it did
    - More dark contacts: O_7 at 1.644 (a round pushed in), T_9 at 0.776, N_9 at 0.804, W_10 at 0.492, W_7 at 2.988, P_6 at 2.548. They ring: M_6 at 0.85, M_7 at 0.798, D_8 at 0.775, T_9 at 0.753
    - A cut's length is in seconds as played: at 0.6 speed, 0.1 s takes 0.06 s of the recording. To run up to a slam, stop just before it in the recording
    - To make one sound quieter than the others, turn down all its cuts: every sound that is loud enough ends up at the same peak
  - [x] M240 and Minigun, with its motor
    - Times the shot's volume: M240 0.54, Minigun 0.57, and its motor 0.28
    - More dark contacts: D_18 at 3.506 (big and hollow), D_9 at 0.534. Bright edge: G_1 at 0.816. Something that keeps rolling: T_9 at 1.16, for 0.2 s. A ratchet: the single clicks in `CLICKS` in `Minigun.py`
    - Likely to sound like plastic: D_18 and D_3, with little above 2 kHz (11 to 19 dB down after 8 ms), and O_7, a shotgun shell. Steel that still shimmers after 40 ms: I_4 at 0.617, B_10 at 1.374 and 8.025, M_13 at 0.63
    - A quiet contact with nothing over it has to be without a pitch on its own. Those in `ROUNDS` in `rpp.py` are. N_0 at 5.782 and B_0 at 3.779 have 45% at one pitch
    - For the harpoon gun's reel: everything in a motor comes around exactly (`around` in `Minigun.py`, `sway` and `hiss` in `HarpoonGun.py`), and `Motor:loop` now blends such a loop evenly. Others, such as LagoonRush, stay the same to the byte
    - `preview.py --motor 1 Fire=1.3:0.9:0.35 Pull=0.5:0.8:1` plays a motor at the speeds in `GunLook.luau`, alone and with the shots. New too
  - [x] M1911 and Glock
    - Times the shot's volume: M1911 0.5, Glock 0.45
    - The pistols were recorded very close: centers of 5 to 11 kHz, and most slides of the 1911 ring (A_9, A_10, A_15 to A_17 have over 50% at one pitch)
    - For the Click: the library has dry fires, see `fetch.py find "dry fire"`. The Walther PPQ (X) hardly rings
  - [x] PumpShotgun and SemiShotgun
    - Times the shot's volume: PumpShotgun 0.73, SemiShotgun 0.76
    - Dull plastic, for the ball launchers: O_3 at 1.387 and 6.903, K_3 at 1.335. Hollow: D_18 at 3.505. Something heavy that slides: O_1 at 1.398, for 0.14 s. The Charles Daly's action rings at 49 to 98%, but for H_4
  - [x] Ball launchers, HarpoonGun with its reel, and the Click
    - Times the shot's volume: HarpoonGun 0.52, and its reel 1. The canisters are as loud in all three launchers, a third of the dodgeball's shot: 0.43 (beach ball), 0.34 and 0.26 (bowling ball)
    - To review: `src/renders/all_handling.wav` (79 s), from `preview.py --all`. Each weapon as loud as in the game: one shot, then the whole reload of an empty gun at the clip's times. The Minigun fires for 1 s with its motor, the
      HarpoonGun pulls after its shot, and the launchers reload once. They start at 0 (M1911), 3.4 (Glock), 6.6 (Kar98), 14.1 (M4A4), 17.8 (PumpShotgun), 25.1 (SemiShotgun), 32.1 (SKS), 36.4 (AK47), 40.7 (RPK), 45.5 (Barrett50),
      52.1 (M240), 57.9 (Minigun), 65.3 (BeachBallLauncher), 69 (DodgeballLauncher), 70.3 (BowlingBallLauncher), 72.2 (HarpoonGun) and 78 s (the Click, three times)
  - In the game since 2027-01-02, at these volumes. The files are in `assets/audio`, and the `from` and `to` of each sound in the `.json` of the same name, without `_Handling`. All at pitch 1, but for motors

    | Weapon | File | Times the shot | Volume | Motor |
    | --- | --- | --- | --- | --- |
    | M1911 | `M1911_Handling.wav` | 0.5 | 0.25 | |
    | Glock | `Glock_Handling.wav` | 0.45 | 0.2 | |
    | Kar98 | `Kar98_Handling.wav` | 0.88 | 0.7 | |
    | M4A4 | `M4A4_Handling.wav` | 0.58 | 0.26 | |
    | PumpShotgun | `PumpShotgun_Handling.wav` | 0.73 | 0.44 | |
    | SemiShotgun | `SemiShotgun_Handling.wav` | 0.76 | 0.38 | |
    | SKS | `SKS_Handling.wav` | 0.62 | 0.37 | |
    | AK47 | `AK47_Handling.wav` | 0.59 | 0.29 | |
    | RPK | `RPK_Handling.wav` | 0.6 | 0.36 | |
    | Barrett50 | `Barrett50_Handling.wav` | 0.78 | 0.78 | |
    | M240 | `M240_Handling.wav` | 0.54 | 0.4 | |
    | Minigun | `Minigun_Handling.wav` | 0.57 | 0.28 | 0.14 |
    | BeachBallLauncher | `BallLauncher_Handling.wav` | 0.43 | 0.26 | |
    | DodgeballLauncher | the same | 0.34 | 0.26 | |
    | BowlingBallLauncher | the same | 0.26 | 0.26 | |
    | HarpoonGun | `HarpoonGun_Handling.wav` | 0.52 | 0.29 | 0.55 |
    | All guns, empty | `Click.wav` | | 0.25 | |

  - Motors fade out over 0.15 s, as in the previews: `MOTOR_FADE` in `Viewmodel.luau`

- [x] `[review]` First listen, 2027-01-01. Good as they are: RPK ("sounds good"), Barrett50 ("beautiful"), SemiShotgun ("fine I guess") and the Click. Nothing said about the M1911
  and AK47. The rest is below. One agent per weapon. Nothing that is good may change
  - [x] Glock: too thin
    - It was mostly above 2.5 kHz, and over at once. Now the clicks are slower and duller, with a dark contact and a fuller knock under each, and a softer one after MagIn. MagIn and SlideForward
      have 1 to 6 dB more at 150 to 2,400 Hz. MagOut, which had some body, has more at 600 to 4,800 Hz. All have less above that
    - Listen for: enough body, without becoming a second M1911. `src/Glock/renders/before_after.wav`: old then new, twice each, from 0 s (MagOut), 3.3 (MagIn) and 6.4 s (SlideForward), then whole reloads at 9.6 (old) and 11.8 s (new)
  - [x] Kar98: loading rounds is too thunky. Its clicks have to be more metallic, to be satisfying
    - ShellIn was mostly a shotgun shell over a low knock. Now a round slides under the lips and snaps in, from an M1917 and a Mosin Nagant being loaded: center 2,880 Hz (was 1,604),
      62% above 2 kHz (was 31), and the metal fades after the knock, not before it. As loud and as long as before. The bolt is the same to the byte: it was bright already
    - Listen for: a crisp snap that stays pleasant five times in a row, not sharp or thin. `src/Kar98/renders/before_after.wav`: five rounds old then new, twice, from 0 and 7.4 s (new at 3.5 and 10.9), then whole reloads at 14.8 (old) and 20.2 s (new)
  - [x] M4A4: fine, but too busy
    - 12 contacts in its four sounds became 5: one each, and two in MagOut, the button and the magazine dropping 88 ms later, now softer. Gone are the second clicks of MagIn and BoltForward, and the
      run forward in BoltBack, which is 3 dB softer, so that it leads into BoltForward. Nearly the same tone: BoltForward has a center of 3,895 Hz, as its main click had before without the second (3,958)
    - Listen for: one clean action, without being too bare. `src/M4A4/renders/before_after.wav`: old, new, old, new, from 0 s (MagOut), 3 (MagIn), 6 (BoltBack) and 9 s (BoltForward), then whole reloads at 12.3 (old) and 14.9 s (new)
  - [x] PumpShotgun: a bit too metallic
    - PumpForward had 32% above 4 kHz and little body, and PumpBack had two equal knocks with a note at 1,400 Hz, then a bright slide. Now each stroke is one dark contact with a short edge. At 200 to 1,000 Hz they
      have 46 and 32% (were 30 and 16), above 2 kHz 22 and 29% (were 28 and 54), and the slide is 6 dB softer. ShellIn is the same
    - Listen for: a heavy "chk-chk" of wood and steel that still cuts through the shot, and isn't a dull thud. `src/PumpShotgun/renders/before_after.wav`: old, new, old, new, from 0 s (PumpBack), 3.6 (PumpForward)
      and 7.6 s (both), then over two shots at 12.4 (old) and 15.2 s (new), and whole reloads at 18.2 (old) and 23.3 s (new)
  - [x] SKS: too busy
    - 20 contacts in its six sounds became one strong one each, with the rest 17 dB or more below. RoundsIn was four clicks and is now one soft push and a stop. The rounds at the end of ClipIn and
      the second clunk of BoltForward are gone, and the one of BoltOpen is 15 dB softer. Its bolt is further from the AK47's: 5.5 dB apart on average, was 4.4
    - Listen for: open, clip in, push, clip off, bolt shut, without being bare. `src/SKS/renders/before_after.wav`: old, new, old, new, from 0 s (BoltOpen), 3.4 (ClipIn), 6.8 (RoundsIn), 10.2 (ClipOut),
      13.6 (BoltBack) and 17 s (BoltForward), then whole reloads, empty at 20.6 (old) and 22.9 s (new), and with rounds left at 30.2 (old) and 32.9 s (new)
  - [x] M240: a little like plastic. The question was if its cover sounds like steel
    - It was: an AR-15's plastic stock in the cover, its hollow magazine in three sounds, and a shotgun shell in MagIn. Now all of those are steel. The cover has a hard edge (36 and 35% above 2 kHz, was 13 and 21), a heavy body, and a
      shimmer that is gone in 0.1 s. The belt is brass and softer: 27 contacts in all, was 38. BoltBack is the same, and BoltForward but for its shake and belt
    - Listen for: a big steel lid, heavy and not tinny, and a belt that can still be heard. `src/M240/renders/before_after.wav`: old, new, old, new, from 0 s (CoverOpen), 5 (MagOut), 9.5 (MagIn), 14.7 (CoverClosed)
      and 18.7 s (BoltForward), then whole reloads at 23.3 (old) and 27.8 s (new)
  - [x] Minigun: too loud and overpowering, and it doesn't tile or repeat well. The question was about its motor
    - The motor had a whine at 800 Hz, swells 3 times a second, and single pitches that came and went by 6 dB, the same every 4.7 s. Now it is a low, even whirr: its level stays within 1 dB, and it repeats after 10 s. It is 7 dB
      quieter next to the shots, and 11 dB at 600 to 2,000 Hz. The shot, MagOut, MagIn and BarrelsTurned are the same
    - Listen for: a whirr that says the barrels spin, before the first shot and after the last, without being dull or like a transformer. `src/Minigun/renders/before_after.wav`: the motor alone, three rounds, at 0 (old) and 14.9 s (new), then
      2 s of fire at 45.9 (old), 49.8 (new), 53.8 (old) and 57.7 s (new), and spun without shooting at 61.8 (old) and 65.2 s (new)
  - [x] Ball launchers: the canisters are too airy, and the puff is underwhelming
    - The knock was an AR-15's plastic stock with an echo: 54 to 80% at 500 to 2,000 Hz and 4 to 5% above. Now it is one hit of slowed steel bolts and a drum magazine, with 46 and 57% below 500 Hz and 30% above 2 kHz. The puff was 15 dB
      under the knock. Now it is a burst at 2 to 8 kHz that starts at once, right after it: 1 dB under it in MagOut, 20 dB down after 80 ms, and 4 dB under it in MagIn, 50 ms. The volume goes down to 0.26, as both are denser
    - Listen for: "k-PSHT" and "THUNK-tss": heavy, full bottles, and gas, not a drum and a cymbal. `src/BallLauncher/renders/before_after.wav`: old, new, old, new, from 0 s (MagOut) and 4.6 s (MagIn), then whole reloads at
      9 (old) and 11.6 s (new), and after the dodgeball's shot, as loud as in the game, at 14.5 (old) and 18.3 s (new)
  - [x] HarpoonGun: the reel is too clicky. Its volume is fine
    - Its clicks were 8 dB louder than the drum and rope, and slow enough to hear each one. Now they are duller, 3 dB under them and nearly twice as many, over a rope and a gear from recordings and a low
      rumble: each tooth swings the level by 7 dB, was 16. As loud as before, so the volume stays at 0.55. HarpoonIn and HarpoonHome are the same
    - Listen for: a smooth reel with a gentle purr, without being only hiss. `src/HarpoonGun/renders/before_after.wav`: old, new, old, new, from 0 s (the shot with the line running out) and 7.8 s (pulls),
      then the loop alone, two rounds, at 16.2 (old) and 27.4 s (new)
- [x] `[review]` Second listen: on 2027-01-02 the user approved uploading all 15 files, 14 with handling sounds and the Click, "for now". They may still want changes
- [x] Upload the sounds of the weapons: the 16 shots, Hit and Crack on 2027-01-01, the 14 files with handling sounds and the Click on
  2027-01-02. Their IDs are in [design.md](design.md#uploaded-assets)
- [x] `GunLook.luau`, `Install.luau` and the `AudioPlayer`s in the place
  - Done on 2027-01-01: the shots, in `GunRigs` and `Guns`, with the new step `installSounds`
    (see [design.md](design.md#putting-them-in-the-game)), and Hit and Crack, set by hand
  - Done on 2027-01-02: handling sounds and motors, the same way, and the Click, set by hand: 0.25, at speed 1 (the stock one was at 1.6). No stock
    sound is left on a weapon. Before and after, nothing else on the guns differs, out of 4,449 pieces
  - Volumes stayed as they were, but for the HarpoonGun: 0.55, not 0.8. At 0.8 it was 3 dB louder than the AK47 and as loud as the
    PumpShotgun, though it has no gunpowder. Now it is level with the AK47
  - Hit stayed at 0.25: that is 12 dB louder than the stock one was. Above 2.8 kHz it is 2 dB over the M4A4, AK47 and RPK up close, level with
    the Minigun and 1.5 dB under the M240. It fades with distance, so from 15 studs on it is under all of them
- [x] Playtest in Studio, with rounds off: every weapon's shot and reload, bursts on the fast guns, loops, hits and breaks
  - 2027-01-01: all 16 shots, bursts of the six automatic guns, hits and breaks. All are ready, play at speed 1 to their end,
    and peak within 1 dB of what the files and volumes add up to. No asset or permission errors. The Tools other players see do the same, tried with copies
  - 2027-01-02: on each of the 16 guns a whole reload from empty, and one with rounds left on all but the HarpoonGun, which only holds one. Every marker played its own part
    once, whole, at speed 1, within 17 ms (a frame) of its time. The Kar98's bolt and the PumpShotgun's pump do so after each shot. No errors, and peaks again within 1 dB
  - The Minigun's motor starts once for each burst, and fades after SpinDown, also over a reload, and with the trigger still held when the ammo runs out. Spun for 32 s, it
    repeated three times, with its level within the 2 dB it has anyway. Shooting again during the fade goes on with it, at full volume. The reel does the same with Fire and Pull
  - Putting a gun away stops its reload sounds and motor at once, and they don't come back with it. The tail of its last shot is cut off too, as before
  - The Click plays once for each press on a gun without ammo. `BurstSeconds` (1.6) outlasts Crack
- [ ] Listen in the game, as all of this was only measured
  - Is the BowlingBallLauncher too loud? It is 7 dB louder than the stock one. Is the M240, 1 dB louder in a burst than the Minigun?
  - Shooting again while the Minigun still slows down makes its pitch jump back to 0.3, as SpinUp always starts from a standstill. It did that before too
- [ ] The live game, and a real second player: all of this was in Studio, alone
- [ ] Tick and Coins: upload, and set by hand on `MoneyEffects` (see [Effects](#3-effects)). No script plays Tick, and whether the counter should tick is up to the user
- [ ] LagoonRush and LagoonGroan: upload, and set by hand in the lagoon place
- [ ] Markers that come late: the SKS's RoundsIn and ClipOut, and the M240's CoverOpen (see their notes in [Weapons](#2-weapons)). The clips have to be published again for that
