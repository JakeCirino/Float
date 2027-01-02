"""Measures sounds, as a stand-in for ears.

    python3 assets/audio/scripts/check.py assets/audio/AK47_Fired_A.wav --gap 0.12 --pictures DIR

Give it any WAV files. Those packed by pack.py are measured one sound at a time. With `--pictures`,
draws each file's wave and spectrogram to a PNG in that folder. What the columns say:

    peak, loud    highest point, and loudness as heard (K-weighted) over the gap, in dB
    start         ms until the first hit: under 5. Counted at a tenth of the sound's peak
    -10, -20      ms until it has faded by that much
    center        brightness: the middle of its energy, in Hz
    low mid high  % of energy below 250 Hz, up to 2 kHz, and above
    in gap        % of energy before the next shot cuts it off
    end           level of the last ms: a click if it's above -60
    1 note        % of what follows the loudest hit that is at a single pitch. In recordings of guns being
                  handled it's mostly 8 to 23. Above 25 it starts to sound like a xylophone

With `--contacts`, it lists instead when parts touch in a recording, to find what to cut:

    python3 assets/audio/scripts/check.py assets/audio/src/RPK/Media/rec_C_1*.wav --contacts

It marks what breaks a rule in .kiro/specs/custom-sounds/design.md. It can't tell if it sounds good.
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

from synth import SR, filt, read_wav

to_db = lambda x: 20 * np.log10(max(x, 1e-9))


def envelope(x, ms=2):
    n = int(SR * ms / 1000)
    x = np.pad(x, (0, -len(x) % n))
    return np.sqrt((x.reshape(-1, n) ** 2).mean(axis=1))


def one_note(x):
    """How much of the sound is at its strongest pitch (5% up or down), in %: the average of 80 ms
    windows from 15 ms after the loudest hit, for as long as it's within 40 dB of it."""
    x = np.pad(x, (0, SR // 20))
    env, size = envelope(x, 5), int(0.08 * SR)
    shares = []
    for at in range(env.argmax() * SR // 200 + int(0.015 * SR), len(x) - size + 1, SR // 200):
        part = x[at : at + size]
        if np.sqrt((part**2).mean()) < env.max() / 100:
            continue
        power = np.abs(np.fft.rfft(part * np.hanning(size), SR // 4)) ** 2
        hz = np.arange(len(power)) * 4
        total = np.cumsum(np.where(hz < 60, 0, power))
        near = total[np.minimum(hz * 21 // 20 // 4, len(hz) - 1)] - total[hz * 20 // 21 // 4]
        shares.append(100 * near.max() / total[-1])
    return np.mean(shares) if shares else 0


def measure(x, gap):
    peak = np.abs(x).max()
    start = np.argmax(np.abs(x) > peak * 0.1) / SR * 1000
    env = envelope(x)
    top = env.argmax()

    def until(drop):  # the last moment it is still that loud
        return (np.nonzero(env > env[top] * 10 ** (-drop / 20))[0][-1] + 1) * 2

    power = np.abs(np.fft.rfft(x, max(len(x), SR))) ** 2
    hz = np.fft.rfftfreq(max(len(x), SR), 1 / SR)
    share = lambda a, b: 100 * power[(hz >= a) & (hz < b)].sum() / power.sum()
    heard = filt(x, ("high", 1682, 0.707, 4), ("hp", 38, 0.5))[: int(gap * SR)]
    return {
        "peak": to_db(peak), "loud": to_db(np.sqrt((heard**2).mean())), "start": start,
        "-10": until(10), "-20": until(20), "sec": len(x) / SR, "center": (hz * power).sum() / power.sum(),
        "low": share(0, 250), "mid": share(250, 2000), "high": share(2000, SR),
        "in gap": 100 * (x[: int(gap * SR)] ** 2).sum() / (x**2).sum(), "end": to_db(np.abs(x[-SR // 1000:]).max()),
        "1 note": one_note(x),
    }


def contacts(path):
    """Every moment a recording gets louder at once, if it's within 26 dB of the loudest."""
    x, _ = read_wav(path)
    env = envelope(x, 1)
    print(f"{path.stem}, {len(x) / SR:.2f} s\n  second    peak  ms to -20  center  % below 800, 2000  1 note")
    i = 0
    while i < len(env):
        if env[i] > env.max() / 20 and env[i] > 2.5 * np.mean(env[max(i - 6, 0) : i] if i else 0):
            top = i + env[i : i + 6].argmax()
            gone = top
            while env[gone : gone + 5].max(initial=0) > env[top] / 10:
                gone += 1
            part = x[i * 48 : max(gone, i + 30) * 48]
            power, hz = np.abs(np.fft.rfft(part, SR)) ** 2, np.arange(SR // 2 + 1)
            below = lambda f: 100 * power[:f].sum() / power.sum()
            print(f"{i / 1000:8.3f}{to_db(np.abs(part[:384]).max()):8.1f}{gone - i:11}{(hz * power).sum() / power.sum():8.0f}"
                  f"{below(800):13.0f}{below(2000):6.0f}{one_note(x[i * 48 : (i + 130) * 48]):8.0f}")
            i = top + 5
        i += 1


def problems(m, packed, loop):
    if loop is not None:
        if loop > 3:
            yield f"clicks where it repeats ({loop:.0f} times its usual step)"
    elif m["start"] > 5:
        yield f"starts late ({m['start']:.1f} ms)"
    if loop is None and m["end"] > -60:
        yield "clicks at the end"
    if packed and loop is None and m["1 note"] > 25:
        yield f"rings at one pitch ({m['1 note']:.0f}%)"
    if not packed and abs(m["peak"] + 1) > 0.1:
        yield "peak isn't -1 dB"


def picture(path, folder):
    """The wave on top, and below it pitch against time, from black through blue and
    red to white. The lines are at 100 Hz, 1 kHz and 10 kHz, and every 0.1 s."""
    x, _ = read_wav(path)
    wide, high, tall = 1100, 420, 180
    hop, size = len(x) / wide, 1024
    where = (np.arange(wide) * hop).astype(int)
    # A short window for high pitches, to see when things happen, and a long one for low pitches.
    hz = np.geomspace(30, 20000, high)[::-1]
    shown = np.zeros((high, wide))
    for size, rows in ((512, hz >= 800), (2048, hz < 800)):
        padded = np.pad(x, size)
        frames = padded[where[:, None] + size // 2 + np.arange(size)] * np.hanning(size) * 4 / size
        loud = 20 * np.log10(np.abs(np.fft.rfft(frames, 4096)) + 1e-9)
        shown[rows] = loud[:, np.round(hz[rows] * 4096 / SR).astype(int)].T
    heat = np.clip((shown + 90) / 80, 0, 1)
    steps = [0, 0.3, 0.6, 0.85, 1]  # black, blue, red, orange, white
    image = np.stack([np.interp(heat, steps, c) for c in ([0, 0.1, 0.8, 1, 1], [0, 0.15, 0.1, 0.65, 1], [0, 0.55, 0.3, 0.1, 0.9])], 2)
    for line in (100, 1000, 10000):
        image[np.abs(hz - line).argmin()] += 0.25
    image[:, (np.arange(0.1, len(x) / SR - 0.01, 0.1) * SR / hop).astype(int)] += 0.15

    wave = np.zeros((tall, wide, 3))
    for i, at in enumerate(where):
        part = x[at : at + int(np.ceil(hop)) + 1]
        top, bottom = ((1 - v) * (tall - 1) / 2 for v in (part.max(), part.min()))
        wave[int(top) : int(bottom) + 1, i] = (0.4, 0.8, 1)
    image = (np.clip(np.concatenate([wave, image]), 0, 1) * 255).astype(np.uint8)
    out = Path(folder) / f"{path.stem}.png"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{wide}x{tall + high}", "-i", "-", "-frames:v", "1", out],
        input=image.tobytes(), check=True)
    print(f"Drew {out}")


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("files", nargs="+", type=Path)
    args.add_argument("--gap", type=float, default=0.12, help="seconds between shots")
    args.add_argument("--pictures", help="folder for PNGs")
    args.add_argument("--contacts", action="store_true", help="list the contacts in recordings")
    args = args.parse_args()
    if args.contacts:
        for path in args.files:
            contacts(path)
        return

    rows, notes = [], []
    for path in args.files:
        x, form = read_wav(path)
        if form != (1, 24, SR):
            notes.append(f"{path.name}: {form[0]} channels, {form[1]} bits, {form[2]} Hz")
        listed = [p for p in path.parent.glob("*.json") if path.name in json.loads(p.read_text())]
        parts = json.loads(listed[0].read_text())[path.name] if listed else {path.stem: {"from": 0, "to": len(x) / SR}}
        for name, part in parts.items():
            name = path.stem if len(parts) == 1 else name
            sound = x[round(part["from"] * SR) : round(part["to"] * SR)]
            m = measure(sound, args.gap)
            rows.append((name, m))
            loop = abs(sound[0] - sound[-1]) / np.abs(np.diff(sound)).std() if part.get("loops") else None
            notes += [f"{name}: {p}" for p in problems(m, len(parts) > 1, loop)]
        if args.pictures:
            picture(path, args.pictures)

    print(" " * 18 + "".join(f"{k:>8}" for k in rows[0][1]))
    for name, m in rows:
        print(f"{name:18}" + "".join(f"{v:8.2f}" if k == "sec" else f"{v:8.1f}" if k in ("peak", "loud", "start", "end") else f"{v:8.0f}" for k, v in m.items()))
    print("\n".join(["", "Problems:", *notes]) if notes else "\nNo rule broken.")


main()
