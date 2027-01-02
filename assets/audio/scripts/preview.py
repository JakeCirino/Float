"""Joins a gun's sounds the way the game plays them, for a quick listen.

    python3 assets/audio/scripts/preview.py AK47 --gap 0.12 --reload MagOut=0.26 MagIn=1.34

Writes src/AK47/renders/preview.wav: each handling sound twice and slowly, one shot, a burst where each
shot cuts off the one before, and the reload in its real timing at a third of the shot's level.
Times for `--reload` are the markers in GunClips.luau. It says when each part starts.
For a gun that is worked by hand after each shot, give those times as `--worked BoltBack=0.56 BoltForward=0.76`. They are played
over the shots, as loud as they should be in the game.

For a gun with a motor, give how loud it plays, times the shot's volume, and its clips in GunLook.luau: speed at the start and at
the end, and seconds. It's heard alone, for longer than its loop, and then with the shots, which go on for as long as Fire:

    --motor 1 SpinUp=0.3:0.85:0.5 Fire=0.85:0.85:2 SpinDown=0.85:0.3:0.6

With `--compare AK47`, one or more other guns, it writes compare_handling.wav instead: each handling sound of those
guns and then this one, equally loud, and at the end all sounds of each gun in a row.

`--all` writes src/renders/all_handling.wav: every weapon as loud as in the game, one shot and then its reload. It lists the volumes
that takes, as in the table in .kiro/specs/custom-sounds/tasks.md. The ball launchers share their handling sounds, so for a preview
of those, say whose shot to play: `preview.py BallLauncher --shot DodgeballLauncher`.
"""

import argparse
import json
import re

import numpy as np

from synth import AUDIO, SR, SRC, filt, level, mix, read_wav, write_wav

HANDLING = 1 / 3  # how loud next to a shot
CLOSE = 0.8  # how loud when played alone, to hear the details
CLICK = 0.25  # volume of the Click
FADE = 0.15  # seconds a motor takes to stop, which the game doesn't do yet: see "To put them in the game" in tasks.md

# For --all, in the order of the table in design.md: what is worked after the shot, and the reload of an empty gun, from the
# markers in GunClips.luau. Those loaded one at a time are filled up.
PISTOL, CANISTERS = "MagOut=0.14 MagIn=0.9 SlideForward=1.25", "MagOut=0.52 MagIn=1.86"
ROUNDS = lambda first, every, count: " ".join(f"ShellIn={first + every * i:.2f}" for i in range(count))
WEAPONS = {
    "M1911": ("", PISTOL),
    "Glock": ("", PISTOL),
    "Kar98": ("BoltBack=0.56 BoltForward=0.76", f"BoltBack=0.46 {ROUNDS(1.17, 0.6, 5)} BoltForward=4.17"),
    "M4A4": ("", "MagOut=0.24 MagIn=1.12 BoltBack=1.62 BoltForward=1.72"),
    "PumpShotgun": ("PumpBack=0.32 PumpForward=0.52", f"{ROUNDS(0.71, 0.55, 6)} PumpBack=4.08 PumpForward=4.28"),
    "SemiShotgun": ("", f"{ROUNDS(0.71, 0.55, 7)} BoltForward=4.59"),
    "SKS": ("", "ClipIn=0.76 RoundsIn=1.1 ClipOut=1.56 BoltBack=1.72 BoltForward=1.84"),
    "AK47": ("", "MagOut=0.26 MagIn=1.34 BoltBack=1.86 BoltForward=1.98"),
    "RPK": ("", "MagOut=0.31 MagIn=1.61 BoltBack=2.13 BoltForward=2.25"),
    "Barrett50": ("", "MagOut=0.35 MagIn=1.81 BoltBack=2.33 BoltForward=2.45"),
    "M240": ("", "CoverOpen=0.58 MagOut=1.24 MagIn=2.12 CoverClosed=2.98 BoltBack=3.28 BoltForward=3.4"),
    "Minigun": ("", "MagOut=0.6 MagIn=2.8 BarrelsTurned=3.2"),
    "BeachBallLauncher": ("", CANISTERS),
    "DodgeballLauncher": ("", ""),  # the same canisters, as loud
    "BowlingBallLauncher": ("", ""),
    "HarpoonGun": ("", "HarpoonIn=1.05 HarpoonHome=2"),
}

args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
args.add_argument("name", nargs="?")
args.add_argument("--all", action="store_true", help="every weapon, for the review")
args.add_argument("--shot", metavar="GUN", help="whose shot to play, if not its own")
args.add_argument("--gap", type=float, default=0.12, help="seconds between shots")
args.add_argument("--shots", type=int, default=6, help="in the burst, 0 for none")
args.add_argument("--reload", nargs="*", default=[], metavar="SOUND=SECONDS")
args.add_argument("--worked", nargs="*", default=[], metavar="SOUND=SECONDS", help="after each shot")
args.add_argument("--motor", nargs="+", default=[], metavar="VOLUME CLIP=FROM:TO:SECONDS")
args.add_argument("--compare", nargs="+", metavar="GUN")
args = args.parse_args()

moments = lambda given: [(sound, float(at)) for sound, at in (item.split("=") for item in given)]
reload, worked = moments(args.reload), moments(args.worked)
parts, now = [], 0.0


def add(x, gain=1.0, pause=0.6, what=None):
    """Puts a sound at the end, then a pause."""
    global now
    if what:
        print(f"  {now:5.1f} s  {what}")
    parts.append((now, x, gain))
    now += len(x) / SR + pause


def handling(gun, loops=False):
    """Every handling sound of a gun, by name. Or what it repeats: its motor."""
    file = f"{gun}_Handling.wav"
    x, _ = read_wav(AUDIO / file)
    listed = json.loads((AUDIO / f"{gun}.json").read_text())[file]
    return {k: x[round(p["from"] * SR) : round(p["to"] * SR)] for k, p in listed.items() if p.get("loops", False) == loops}


def loudest(x):
    """The loudest 0.1 s, as ears hear it."""
    power = filt(np.pad(x, (0, SR // 10)), ("high", 1682, 0.707, 4), ("hp", 38, 0.5)) ** 2
    return np.sqrt(np.convolve(power, np.ones(SR // 10) / (SR // 10), "valid").max())


def reloading(sounds, reload):
    return mix(max(at + max(0.6, len(sounds[sound]) / SR) for sound, at in reload), *[(at, sounds[sound], 1) for sound, at in reload])


def running(loop, clips):
    """A motor through clips of (name, speed at the start, at the end, seconds). It starts at once and fades out at the end."""
    speed = np.concatenate([np.linspace(a, b, round(sec * SR)) for _, a, b, sec in [*clips, ("", clips[-1][2], clips[-1][2], FADE)]])
    at = np.cumsum(speed) % len(loop)
    i, left = at.astype(int), np.minimum(np.arange(len(at), 0, -1) / (FADE * SR), 1)
    return left * (loop[i] * (1 - at + i) + loop[(i + 1) % len(loop)] * (at - i))


def working(shot, sounds, worked, times):
    """A shot, and the gun worked by hand after it."""
    return mix(len(shot) / SR, (0, shot, 1), *[(at, sounds[sound], times) for sound, at in worked])


def firing(shot, gap, loop, volume, clips):
    """Shots for as long as the clip Fire lasts, over the motor."""
    fire = next(i for i, clip in enumerate(clips) if clip[0] == "Fire")
    begin, count = sum(clip[3] for clip in clips[:fire]), max(round(clips[fire][3] / gap), 1)
    shots = [(begin + i * gap, shot if i == count - 1 else shot[: int(gap * SR)], 1) for i in range(count)]
    motor = running(loop, clips)
    return mix(max(len(motor) / SR, shots[-1][0] + len(shot) / SR), (0, motor, volume), *shots)


def third(shot, sounds):
    """What to play handling sounds at, times the shot's volume, for the loudest of them to be a third as loud as it."""
    return HANDLING * loudest(shot) / max(map(loudest, sounds.values()))


def everything():
    """All weapons at their volumes in the game. Nothing is made louder or quieter for the preview, but for the whole file."""
    look = (AUDIO.parent / "guns/animations/GunLook.luau").read_text()
    volumes = {gun: float(volume) for gun, volume in re.findall(r"(\w+) = \{\s*sound = \d+, volume = ([\d.]+)", look)}
    shots = {gun: read_wav(AUDIO / f"{gun}_Fired.wav")[0] for gun in WEAPONS}
    for gun, (worked, reload) in WEAPONS.items():
        shared = gun.endswith("Launcher")
        file, like = ("BallLauncher", "DodgeballLauncher") if shared else (gun, gun)
        sounds, shot, volume = handling(file), shots[gun], volumes[gun]
        at = third(shots[like], sounds) * volumes[like]  # the same canisters are as loud in each launcher: as for the middle one
        print(f"  {now:5.1f} s  {gun:20} handling at {at / volume:.2f} x {volume:.2f} = {at:.2f}")
        if gun == "Minigun":
            loop = handling(gun, loops=True)["Motor"]
            add(firing(shot, 0.05, loop, 0.28, [("SpinUp", 0.3, 0.85, 0.5), ("Fire", 0.85, 0.85, 1), ("SpinDown", 0.85, 0.3, 0.6)]), volume, 0.3)
        elif gun == "HarpoonGun":
            loop = handling(gun, loops=True)["Motor"]
            add(firing(shot, 0.5, loop, 1, [("Fire", 1.3, 0.9, 0.35)]), volume, 0.3)
            add(running(loop, [("Pull", 0.5, 0.8, 1)]), volume, 0.3)
        else:
            add(working(shot, sounds, moments(worked.split()), at / volume), volume, 0.3 if reload else 0.7)
        if reload:
            add(reloading(sounds, moments(reload.split())), at, 0.5)
    for i in range(3):
        add(read_wav(AUDIO / "Click.wav")[0], CLICK, 0.4, None if i else f"Click, three times, at {CLICK}")


def finish(name):
    out = SRC / (args.name or "") / "renders" / f"{name}.wav"
    whole = mix(now, *parts)
    write_wav(out, level(whole, -1) if args.all else whole)
    print(f"Wrote {out}: {now:.1f} s")


if args.all:
    everything()
    finish("all_handling")
elif args.compare:
    guns = {gun: handling(gun) for gun in [*args.compare, args.name]}
    # As loud as each other over all sounds, measured the way ears do.
    heard = {g: np.sqrt(np.mean(np.concatenate([filt(x, ("high", 1682, 0.707, 4), ("hp", 38, 0.5)) for x in s.values()]) ** 2)) for g, s in guns.items()}
    gains = {g: CLOSE * min(heard.values()) / h for g, h in heard.items()}
    for sound in guns[args.name]:
        for g, sounds in guns.items():
            if sound in sounds:
                add(sounds[sound], gains[g], 0.45, f"{sound}, {g}, twice")
                add(sounds[sound], gains[g], 0.9)
    for g, sounds in guns.items():
        print(f"  {now:5.1f} s  all of the {g}")
        for x in sounds.values():
            add(x, gains[g], 0.35)
        now += 0.6
    finish("compare_handling")
else:
    shot, _ = read_wav(AUDIO / f"{args.shot or args.name}_Fired.wav")
    sounds = handling(args.name) if reload or worked else {}
    times = third(shot, sounds) if sounds else 0
    for sound, x in sounds.items():
        add(x, CLOSE, 0.5, f"{sound}, twice")
        add(x, CLOSE, 0.9)
    if worked:
        shot = working(shot, sounds, worked, times)
    add(shot, what="one shot")
    cut = shot[: int(args.gap * SR)]
    for i in range(args.shots):
        last = i == args.shots - 1
        add(shot if last else cut, pause=0.6 * last, what=None if i else "burst")
    if reload:
        add(reloading(sounds, reload), HANDLING, what="reload")
        print(f"For the loudest one to be a third as loud as the shot, play them at {times:.2f} times its volume")
    if args.motor:
        volume, loop = float(args.motor[0]), next(iter(handling(args.name, loops=True).values()))
        clips = [(name, *map(float, how.split(":"))) for name, how in (item.split("=") for item in args.motor[1:])]
        add(running(loop, [(n, a, b, 1.5 * len(loop) / SR / a if a == b else sec) for n, a, b, sec in clips]), volume, what="motor")
        both = firing(shot, args.gap, loop, volume, clips)
        add(both, min(1, 0.89 / np.abs(both).max()), what="motor and shots")
    finish("preview")

    # How even the burst is, and what each new shot cuts off: a click if it's much louder than -20 dB,
    # though the crack of the new shot covers a lot.
    env = np.sqrt((np.tile(cut, 2)[: 2 * len(cut) // 240 * 240].reshape(-1, 240) ** 2).mean(axis=1))
    print(f"In the burst, the quietest 5 ms is {20 * np.log10(env.max() / env.min()):.0f} dB below the loudest, "
        f"and shots are cut off at {20 * np.log10(np.abs(cut[-SR // 500:]).max()):.0f} dB")
