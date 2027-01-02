# Recordings used

Everything not listed here is synthesized by the scripts in `scripts/`. Only public domain (CC0) recordings may be
added, and only after reading the license on the page they come from.

## The Free Firearm Sound Library

- **Authors:** Ben Jaszczak, Brian Nelson, Kevin Heras and Matthew Nanney (Still North Media), 2014
- **License:** [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Their site said: "Our team holds CC0 NO RIGHTS
  RESERVED for this library. It may be used without royalty or credit [...] for any application, personal or professional."
  ([their home page in 2014](http://web.archive.org/web/20140304081714/http://freefirearmsfx.com:80/home/4582574709))
- **Downloaded from:** [archive.org](https://archive.org/details/the-free-firearm-sound-effects-library-by-still-north-media),
  `Raw Master Tracks.zip`, also marked CC0. It is as large to the byte as the one on the authors' own
  [download page](http://web.archive.org/web/20150106000731/http://freefirearmsfx.com:80/firearm-sound-library/4582574710).
  [OpenGameArt](https://opengameart.org/content/the-free-firearm-sound-library) has the gunshots of the same library, as CC0 too
- **Changed:** from 192 kHz to 48 kHz, and one side kept, as both were the same. Cut, layered, pitched and mixed in REAPER.
  The harpoon gun's reel (Motor) and the clicks of its crank (HarpoonIn) are cut and layered by `scripts/HarpoonGun.py`

`scripts/fetch.py` gets more of them. [recordings.tsv](recordings.tsv) lists all 440 that aren't gunshots.

| File in `src/<Name>/Media` | Title in the library | Used in |
| --- | --- | --- |
| `rec_A_2.wav` | 1911, insert empty mag | M1911 MagOut, MagIn |
| `rec_A_3.wav` | 1911, detach empty mag | M1911 MagOut |
| `rec_A_4.wav` | 1911, insert loaded mag | M1911 MagIn |
| `rec_A_5.wav` | 1911, detach loaded mag | M1911 MagOut |
| `rec_A_13.wav` | 1911, lock back slide empty mag | M1911 SlideForward |
| `rec_A_18.wav` | 1911, drop slide loaded mag | M1911 SlideForward |
| `rec_A_26.wav` | 1911, full rack loaded mag | M1911 SlideForward |
| `rec_B_0.wav` | 1917, load mag | Kar98 ShellIn; M240 CoverOpen, MagOut, MagIn, BoltForward |
| `rec_B_10.wav` | 1917, full cycle loaded mag | M240 CoverOpen |
| `rec_C_0.wav` | AK-47, pull slide no mag | AK47 and RPK BoltBack |
| `rec_C_1.wav` | AK-47, release slide no mag | AK47 BoltBack, BoltForward |
| `rec_C_10.wav` | AK-47, insert empty mag | AK47 and RPK MagIn |
| `rec_C_11.wav` | AK-47, detach empty mag | AK47 and RPK MagOut |
| `rec_C_12.wav` | AK-47, pull slide empty mag | AK47 and RPK BoltBack |
| `rec_C_13.wav` | AK-47, release slide empty mag | AK47 BoltBack, BoltForward; RPK and Barrett50 BoltBack; M240 BoltBack |
| `rec_C_14.wav` | AK-47, full cycle empty mag | AK47 BoltForward; RPK BoltBack, BoltForward; M1911 SlideForward; SemiShotgun BoltForward |
| `rec_C_15.wav` | AK-47, load round into mag | RPK and Barrett50 MagIn; SKS ClipIn, RoundsIn; M240 MagIn; Minigun MagOut, MagIn |
| `rec_C_16.wav` | AK-47, unload round from mag | RPK and Barrett50 MagOut; Minigun MagOut; M1911 MagOut |
| `rec_D_2.wav` | AR-15, insert empty mag | RPK, M4A4 and Barrett50 MagIn; M1911 MagIn; HarpoonGun HarpoonIn, Motor |
| `rec_D_3.wav` | AR-15, detach empty mag | RPK and Barrett50 MagOut, BoltForward; M4A4 MagOut, BoltForward; SKS BoltOpen, RoundsIn, BoltForward; Minigun MagOut, BarrelsTurned; M1911 MagOut, SlideForward; HarpoonGun HarpoonIn, HarpoonHome, Motor |
| `rec_D_4.wav` | AR-15, insert loaded mag | AK47 MagIn; M4A4 MagOut, MagIn |
| `rec_D_5.wav` | AR-15, detach loaded mag | AK47, RPK and M4A4 MagOut; Minigun BarrelsTurned; Glock MagIn |
| `rec_D_6.wav` | AR-15, pull back bolt no mag | M4A4 MagIn, BoltBack; PumpShotgun PumpForward |
| `rec_D_9.wav` | AR-15, pull back bolt empty mag | M4A4 MagOut, BoltBack; M240 BoltBack; Minigun BarrelsTurned; Glock SlideForward; PumpShotgun PumpBack |
| `rec_D_11.wav` | AR-15, drop bolt empty mag | M4A4 BoltForward |
| `rec_D_13.wav` | AR-15, drop bolt loaded | M4A4 BoltForward |
| `rec_D_14.wav` | AR-15, full rack loaded mag | M4A4 BoltForward |
| `rec_D_17.wav` | AR-15, extend stock | HarpoonGun HarpoonIn, Motor; Glock MagOut, MagIn; PumpShotgun PumpBack |
| `rec_D_18.wav` | AR-15, collapse stock | SKS BoltForward; Minigun MagIn, BarrelsTurned; SemiShotgun BoltForward; HarpoonGun HarpoonHome, Motor |
| `rec_E_8.wav` | Arisaka, bolt down | BallLauncher MagIn |
| `rec_G_2.wav` | Carl Gustav M45, lock back bolt no mag | M240 MagOut, MagIn |
| `rec_G_8.wav` | Carl Gustav M45, insert empty mag | AK47 MagIn; SKS ClipIn, ClipOut; M240 CoverOpen |
| `rec_G_9.wav` | Carl Gustav M45, detach empty mag | AK47 MagOut |
| `rec_G_10.wav` | Carl Gustav M45, lock back bolt empty mag | M240 CoverClosed |
| `rec_H_3.wav` | Charles Daly, load mag | SemiShotgun ShellIn |
| `rec_H_13.wav` | Charles Daly, unlock action | PumpShotgun PumpForward |
| `rec_I_4.wav` | Marlin 336, lever up loaded mag | M240 CoverOpen, MagOut, MagIn, CoverClosed |
| `rec_K_0.wav` | Model 12, open action empty mag | PumpShotgun PumpBack |
| `rec_K_1.wav` | Model 12, close action empty mag | RPK and Barrett50 BoltForward; M240 BoltForward; Minigun MagIn; M1911 SlideForward; SemiShotgun BoltForward |
| `rec_K_2.wav` | Model 12, full cycle empty mag | Barrett50 BoltBack, BoltForward; Minigun BarrelsTurned; HarpoonGun HarpoonHome |
| `rec_K_3.wav` | Model 12, load mag | SemiShotgun ShellIn |
| `rec_K_5.wav` | Model 12, close action loaded mag | PumpShotgun PumpForward; SemiShotgun BoltForward |
| `rec_K_7.wav` | Model 12, dry fire | Click |
| `rec_M_1.wav` | Mosin Nagant, load mag | Kar98 ShellIn; M240 CoverOpen, MagOut, MagIn, BoltForward; Minigun MagOut, MagIn |
| `rec_M_3.wav` | Mosin Nagant, bolt back empty mag | Kar98 BoltBack; HarpoonGun HarpoonIn |
| `rec_M_5.wav` | Mosin Nagant, bolt forward empty mag | Kar98 BoltBack, BoltForward |
| `rec_M_8.wav` | Mosin Nagant, open mag hatch | M240 MagIn, BoltForward |
| `rec_M_9.wav` | Mosin Nagant, close mag hatch | M240 CoverOpen, CoverClosed; BallLauncher MagOut |
| `rec_M_10.wav` | Mosin Nagant, dry fire | Click |
| `rec_M_13.wav` | Mosin Nagant, full cycle empty mag | M240 CoverClosed |
| `rec_M_18.wav` | Mosin Nagant, insert round into breach | Kar98 ShellIn |
| `rec_N_6.wav` | Mossberg, bolt back empty mag | Kar98 BoltBack; HarpoonGun HarpoonHome |
| `rec_N_9.wav` | Mossberg, bolt down | Kar98 BoltForward; BallLauncher MagOut, MagIn |
| `rec_N_11.wav` | Mossberg, detach loaded mag | RPK and Barrett50 MagOut; SKS RoundsIn, BoltBack; Minigun MagOut, BarrelsTurned; M1911 and Glock MagOut; HarpoonGun HarpoonIn, Motor |
| `rec_N_18.wav` | Mossberg, dry fire | Click |
| `rec_O_0.wav` | Nova, open action empty mag | PumpShotgun PumpBack |
| `rec_O_1.wav` | Nova, close action empty mag | HarpoonGun HarpoonIn |
| `rec_O_3.wav` | Nova, load mag | PumpShotgun ShellIn |
| `rec_O_5.wav` | Nova, close action loaded mag | PumpShotgun PumpForward |
| `rec_O_6.wav` | Nova, full cycle loaded mag | PumpShotgun PumpBack |
| `rec_O_7.wav` | Nova, insert round into chamber | SKS RoundsIn; Kar98 ShellIn; Barrett50 MagIn; PumpShotgun and SemiShotgun ShellIn |
| `rec_P_6.wav` | PPSh, insert empty mag | AK47 and RPK MagIn; SKS BoltForward; Barrett50 MagOut, MagIn; M240 MagOut, MagIn, CoverClosed; Minigun MagIn; M1911 MagIn; PumpShotgun PumpForward; BallLauncher MagOut, MagIn; HarpoonGun HarpoonIn, HarpoonHome, Motor |
| `rec_P_8.wav` | PPSh, lock back bolt empty mag | RPK and Barrett50 BoltBack, BoltForward; M240 BoltBack, BoltForward; Minigun MagOut, BarrelsTurned; SemiShotgun BoltForward |
| `rec_Q_2.wav` | Ruger 10/22, insert empty mag | Glock MagOut |
| `rec_T_2.wav` | Savage 10, bolt back empty mag | SKS BoltOpen, ClipOut |
| `rec_T_4.wav` | Savage 10, bolt forward empty | HarpoonGun HarpoonIn |
| `rec_T_6.wav` | Savage 10, bolt down | Kar98 BoltForward; BallLauncher MagOut |
| `rec_T_8.wav` | Savage 10, full cycle empty mag | M240 CoverOpen |
| `rec_T_9.wav` | Savage 10, full cycle loaded mag | SKS ClipIn; Barrett50 MagOut; Minigun BarrelsTurned |
| `rec_T_10.wav` | Savage 10, insert round into chamber | Kar98 ShellIn |
| `rec_U_0.wav` | Norinco SKS, load mag | SKS ClipIn, ClipOut; Minigun MagOut, MagIn; M1911 MagIn |
| `rec_U_1.wav` | Norinco SKS, lock back bolt empty mag | SKS BoltOpen, BoltBack |
| `rec_U_2.wav` | Norinco SKS, drop bolt empty mag | AK47 BoltForward; M240 CoverOpen |
| `rec_U_3.wav` | Norinco SKS, pull back slide loaded mag | AK47 and SKS BoltBack |
| `rec_U_4.wav` | Norinco SKS, release slide loaded mag | SKS BoltForward |
| `rec_V_19.wav` | Smith & Wesson 642, spin loaded cylinder | Minigun BarrelsTurned; HarpoonGun HarpoonIn |
| `rec_W_2.wav` | Tikka, insert unloaded mag | HarpoonGun HarpoonIn, Motor |
| `rec_W_7.wav` | Tikka, bolt back no mag | Barrett50 BoltForward; M240 MagOut, CoverClosed, BoltForward; Minigun BarrelsTurned; SemiShotgun BoltForward; BallLauncher MagIn |
| `rec_W_8.wav` | Tikka, bolt back empty mag | HarpoonGun HarpoonHome |
| `rec_W_9.wav` | Tikka, bolt back loaded mag | Kar98 and Barrett50 BoltBack; M240 MagOut, MagIn, BoltBack; Minigun MagOut, BarrelsTurned |
| `rec_W_10.wav` | Tikka, bolt forward no mag | Barrett50 MagIn; Minigun MagIn; HarpoonGun HarpoonIn |
| `rec_W_12.wav` | Tikka, bolt forward loaded mag | Kar98 BoltForward |
| `rec_X_2.wav` | Walther PPQ, insert mag | Glock MagOut, MagIn |
| `rec_X_3.wav` | Walther PPQ, detach mag | Glock MagOut |
| `rec_X_4.wav` | Walther PPQ, insert loaded mag | Glock MagIn |
| `rec_X_5.wav` | Walther PPQ, detach loaded mag | Glock MagOut |
| `rec_X_12.wav` | Walther PPQ, lock back slide | Glock MagOut, SlideForward |
| `rec_X_16.wav` | Walther PPQ, drop slide empty mag | Glock SlideForward |
| `rec_X_17.wav` | Walther PPQ, drop slide loaded mag | Glock SlideForward |
| `rec_X_23.wav` | Walther PPQ, full cycle loaded mag | Glock SlideForward |
| `rec_X_25.wav` | Walther PPQ, release trigger from reset position | Click |
