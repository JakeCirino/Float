"""Turns REAPER's renders into the files to upload, and lists where each sound is in them.

    python3 assets/audio/scripts/pack.py AK47 MagOut MagIn BoltBack BoltForward

Renders named Fired or Fired_A become AK47_Fired.wav or AK47_Fired_A.wav. The sounds named on the
command line are joined in that order into AK47_Handling.wav, with silence between, keeping how
loud they are compared with each other. All peak at -1 dB. Without names, each render becomes a file
of its own, for effects. Writes AK47.json with the `from` and `to` of each, in seconds.

Weapons that share a project have renders named BeachBallLauncher_Fired, and so on. They keep that name as
files, with `Fired` in each, and are all listed in the project's json.

With `--version H2`, it joins H2_MagOut.wav and so on into AK47_Handling_H2.wav, to compare two takes.

Write a sound that repeats as Motor:loop. Its end is blended into its start, and the loop goes on for
a moment on both sides of `from` and `to`, so that a player that is slightly off finds no gap.
For an effect that repeats, name only the effect itself: `pack.py LagoonRush LagoonRush:loop` writes LagoonRush.wav.
"""

import argparse
import json

import numpy as np

from synth import AUDIO, SR, SRC, fade, level, read_wav, seamless, write_wav

PEAK = -1
SPACE = 0.2  # seconds of silence between sounds
SPARE = 0.05  # seconds that a loop goes on for


def load(path, loops=False):
    """The sound, and where it starts and ends in seconds."""
    x, (_, _, rate) = read_wav(path)
    assert rate == SR, f"{path} is at {rate} Hz"
    if not loops:
        return fade(x, 0.004), 0, len(x) / SR
    x, n = seamless(x), int(SPARE * SR)
    return np.concatenate([x[-n:], x, x[:n]]), SPARE, SPARE + len(x) / SR


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("name")
    args.add_argument("handling", nargs="*")
    args.add_argument("--version")
    args = args.parse_args()
    name, handling = args.name, args.handling
    prefix, suffix = (f"{args.version}_", f"_{args.version}") if args.version else ("", "")
    renders, listing = SRC / name / "renders", AUDIO / f"{name}.json"
    # Keep what was packed before, as long as the file is still there.
    sounds = json.loads(listing.read_text()) if listing.exists() else {}
    sounds = {k: v for k, v in sounds.items() if (AUDIO / k).exists()}

    names = [h.partition(":")[0] for h in handling]

    def write(file, asked, title=None):
        joined, parts = [], {}
        for item in asked:
            sound, _, kind = item.partition(":")
            x, start, end = load(renders / f"{prefix * (sound in names)}{sound}.wav", kind == "loop")
            now = sum(map(len, joined)) / SR
            parts[title or sound] = {"from": round(now + start, 6), "to": round(now + end, 6)} | ({"loops": True} if kind else {})
            joined += [x, np.zeros(int(SPACE * SR))]
        whole = level(np.concatenate(joined[:-1]), PEAK)
        write_wav(AUDIO / file, whole)
        sounds[file] = parts
        print(f"{file}: {len(whole) / SR:.2f} s, {', '.join(parts)}")

    for path in sorted(renders.glob("*.wav")):
        if path.stem.startswith("Fired"):
            write(f"{name}_{path.stem}.wav", [path.stem])
        elif path.stem.endswith("_Fired"):
            write(f"{path.stem}.wav", [path.stem], "Fired")
        elif not handling and not path.stem.startswith(("preview", "compare")):
            write(f"{path.stem}.wav", [path.stem])
    if handling:
        write(f"{name}.wav" if names == [name] else f"{name}_Handling{suffix}.wav", handling)
    listing.write_text(json.dumps(dict(sorted(sounds.items())), indent="\t") + "\n")


main()
