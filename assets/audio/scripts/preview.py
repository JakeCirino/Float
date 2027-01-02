"""Joins a gun's sounds the way the game plays them, for a quick listen.

    python3 assets/audio/scripts/preview.py AK47 --gap 0.12 --reload MagOut=0.26 MagIn=1.34

Writes src/AK47/renders/preview.wav: each handling sound twice and slowly, one shot, a burst where each
shot cuts off the one before, and the reload in its real timing at a third of the shot's level.
Times for `--reload` are the markers in GunClips.luau. It says when each part starts.

`--version H1` uses AK47_Handling_H1.wav and writes preview_H1.wav. `--compare H1 H2` writes
compare_H.wav instead, with each sound of both after each other, equally loud.
"""

import argparse
import json
import os

import numpy as np

from synth import AUDIO, SR, SRC, filt, mix, read_wav, write_wav

HANDLING = 1 / 3  # how loud next to a shot
CLOSE = 0.8  # how loud when played alone, to hear the details

args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
args.add_argument("name")
args.add_argument("--gap", type=float, required=True, help="seconds between shots")
args.add_argument("--shots", type=int, default=6, help="in the burst, 0 for none")
args.add_argument("--reload", nargs="*", default=[], metavar="SOUND=SECONDS")
args.add_argument("--version")
args.add_argument("--compare", nargs=2, metavar="VERSION")
args = args.parse_args()

reload = [(sound, float(at)) for sound, at in (item.split("=") for item in args.reload)]
parts, now = [], 0.0


def add(x, gain=1.0, pause=0.6, what=None):
    """Puts a sound at the end, then a pause."""
    global now
    if what:
        print(f"  {now:5.1f} s  {what}")
    parts.append((now, x, gain))
    now += len(x) / SR + pause


def handling(version):
    """Every handling sound of a version, by name."""
    file = f"{args.name}_Handling{'_' + version if version else ''}.wav"
    x, _ = read_wav(AUDIO / file)
    listed = json.loads((AUDIO / f"{args.name}.json").read_text())[file]
    return {k: x[round(p["from"] * SR) : round(p["to"] * SR)] for k, p in listed.items()}


def reloading(sounds):
    return mix(max(at for _, at in reload) + 0.6, *[(at, sounds[sound], 1) for sound, at in reload])


def finish(name):
    out = SRC / args.name / "renders" / f"{name}.wav"
    write_wav(out, mix(now, *parts))
    print(f"Wrote {out}: {now:.1f} s")


shot, _ = read_wav(AUDIO / f"{args.name}_Fired.wav")

if args.compare:
    takes = {v: handling(v) for v in args.compare}
    # As loud as each other over all sounds, measured the way ears do.
    heard = {v: np.sqrt(np.mean(np.concatenate([filt(x, ("high", 1682, 0.707, 4), ("hp", 38, 0.5)) for x in s.values()]) ** 2)) for v, s in takes.items()}
    gains = {v: CLOSE * min(heard.values()) / h for v, h in heard.items()}
    for sound in takes[args.compare[0]]:
        for v, sounds in takes.items():
            add(sounds[sound], gains[v], 0.45, f"{sound}, {v}")
            add(sounds[sound], gains[v], 0.9)
    for v, sounds in takes.items():
        add(shot, pause=0.3, what=f"one shot, and the reload with {v}")
        add(reloading(sounds), gains[v] / CLOSE * HANDLING)
    finish(f"compare_{os.path.commonprefix(args.compare)}")
else:
    sounds = handling(args.version) if reload else {}
    for sound, x in sounds.items():
        add(x, CLOSE, 0.5, f"{sound}, twice")
        add(x, CLOSE, 0.9)
    add(shot, what="one shot")
    cut = shot[: int(args.gap * SR)]
    for i in range(args.shots):
        last = i == args.shots - 1
        add(shot if last else cut, pause=0.6 * last, what=None if i else "burst")
    if reload:
        add(reloading(sounds), HANDLING, what="reload")
    finish(f"preview_{args.version}" if args.version else "preview")

    # How even the burst is, and what each new shot cuts off: a click if it's much louder than -20 dB,
    # though the crack of the new shot covers a lot.
    env = np.sqrt((np.tile(cut, 2)[: 2 * len(cut) // 240 * 240].reshape(-1, 240) ** 2).mean(axis=1))
    print(f"In the burst, the quietest 5 ms is {20 * np.log10(env.max() / env.min()):.0f} dB below the loudest, "
        f"and shots are cut off at {20 * np.log10(np.abs(cut[-SR // 500:]).max()):.0f} dB")
