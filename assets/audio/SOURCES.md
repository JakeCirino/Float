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
- **Changed:** from 192 kHz to 48 kHz, and one side kept, as both were the same. Cut, layered, pitched and mixed in REAPER

`scripts/fetch.py` gets more of them. [recordings.tsv](recordings.tsv) lists all 440 that aren't gunshots.

| File in `src/<Name>/Media` | Title in the library | Used in |
| --- | --- | --- |
| `rec_C_0.wav` | AK-47, pull slide no mag | AK47 BoltBack |
| `rec_C_1.wav` | AK-47, release slide no mag | AK47 BoltBack, BoltForward |
| `rec_C_10.wav` | AK-47, insert empty mag | AK47 MagIn |
| `rec_C_11.wav` | AK-47, detach empty mag | AK47 MagOut |
| `rec_C_12.wav` | AK-47, pull slide empty mag | AK47 BoltBack |
| `rec_C_13.wav` | AK-47, release slide empty mag | AK47 BoltBack, BoltForward |
| `rec_C_14.wav` | AK-47, full cycle empty mag | AK47 BoltForward |
| `rec_D_4.wav` | AR-15, insert loaded mag | AK47 MagIn |
| `rec_D_5.wav` | AR-15, detach loaded mag | AK47 MagOut |
| `rec_G_8.wav` | Carl Gustav M45, insert empty mag | AK47 MagIn |
| `rec_G_9.wav` | Carl Gustav M45, detach empty mag | AK47 MagOut |
| `rec_P_6.wav` | PPSh, insert empty mag | AK47 MagIn |
| `rec_U_2.wav` | Norinco SKS, drop bolt empty mag | AK47 BoltForward |
| `rec_U_3.wav` | Norinco SKS, pull back slide loaded mag | AK47 BoltBack |
