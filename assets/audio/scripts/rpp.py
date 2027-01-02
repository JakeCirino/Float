"""Writes a REAPER project: tracks, effects, sends, regions. REAPER then opens it, mixes and renders.

    p = Project("AK47")
    shot = p.track("Shot A", fx=[comp(-12, 4), limit(-1)])
    p.track("Crack", into=shot, db=-3, fx=[eq(("hp", 200), ("bell", 3000, 1, 4))]).play("crack", at=0)
    p.region("Fired_A", 0, 0.9)
    p.write()

The settings of each effect are written the way REAPER saves them, so they show up as normal
knobs. It replaces the whole project file, with any changes made by hand in REAPER.
"""

import base64
import struct
import uuid

import numpy as np

from synth import SRC, db, read_wav

KINDS = {"low": 0, "high": 1, "lp": 3, "hp": 4, "bell": 8}


def _vst(name, tag, body, magic=0xFEED5EEE, inputs=2):
    """A Cockos plugin, with its settings as REAPER saves them."""
    ident = struct.unpack("<I", tag[::-1].encode())[0]
    masks = b"".join(struct.pack("<II", 1 << i, 0) for i in range(inputs))
    outs = struct.pack("<I", 2) + b"".join(struct.pack("<II", 1 << i, 0) for i in range(2))
    head = struct.pack("<III", ident, magic, inputs) + masks + outs
    head += struct.pack("<III", len(body), int(magic == 0xFEED5EEE), 0x100000)
    text = lambda b: base64.b64encode(b).decode()
    full = (b"VST" + tag.encode() + name.lower().encode()[:9].ljust(9, b"\0")).hex().upper()
    lines = [text(head)] + [text(body[i : i + 96]) for i in range(0, len(body), 96)] + [text(b"\0Program 1\0\x10\0\0\0")]
    return [f'<VST "VST: {name} (Cockos)" {name.lower()}.vst.so 0 "" {ident}<{full}> ""', *["  " + x for x in lines], ">"]


def _js(path, *sliders):
    return [f'<JS {path} ""', "  " + " ".join([f"{s:g}" for s in sliders] + ["-"] * (64 - len(sliders))), ">"]


# ------------------------------------------------------------------ effects


def eq(*points, gain=0):
    """ReaEQ. Points: ("hp", Hz), ("lp", Hz), ("low", Hz, dB), ("high", Hz, dB) for shelves, and
    ("bell", Hz, octaves wide, dB)."""
    body = struct.pack("<ii", 33, len(points))
    for kind, f, *rest in points:
        width = {"low": 0.8, "high": 0.8}.get(kind, rest[0] if kind == "bell" else 2.0)
        boost = rest[-1] if kind in ("bell", "low", "high") else 0
        body += struct.pack("<iidddb", KINDS[kind], 1, f, db(boost), width, 1)
    return _vst("ReaEQ", "reeq", body + struct.pack("<iidiiihh", 1, 1, db(gain), 0, 0, 0, 2, 1))


def comp(threshold, ratio, attack=3, release=80, makeup=0, knee=3, rms=1):
    """ReaComp. Times in ms. A slow attack (5 to 15) lets the crack through and lifts what follows."""
    values = [
        db(threshold), (ratio - 1) / 99, attack / 500, release / 5000, 0, 0, 1, 0, 0, 0, 0, db(makeup),
        0, rms / 101, knee / 24, 0, 0, 0.25, 0, 0, 0,
    ]
    body = struct.pack("<II21f", 0xDEADBEEF, 0xDEADF00D, *values)
    return _vst("ReaComp", "recm", body, 0xFEED5EEF, inputs=4)


def limit(ceiling=-1, threshold=0):
    """ReaLimit. What is over the threshold is brought up to the ceiling: lower means louder."""
    body = struct.pack("<iiddiiiid", 3, 0, threshold, ceiling, 2, 512, 0, 0, db(-150))
    return _vst("ReaLimit", "rlmt", body)


def reverb(wet, size=40, damp=60, dry=None, delay=0, hp=0, lp=20000):
    """ReaVerbate. `size` from 30 to 98, `damp` from 0 to 100. Without `dry` only the reverb is heard, for a
    track that other tracks send to."""
    values = [db(wet), 0 if dry is None else db(dry), (size - 30) / 68, damp / 100, 1, delay / 500, lp / 20000, hp / 20000]
    return _vst("ReaVerbate", "rvb8", struct.pack("<II8f", 0xDEADBEEF, 0xDEADF00D, *values), 0xFEED5EEF)


def echoes(*taps, wet=0, dry=None):
    """ReaDelay. Each tap is (ms, dB, highest Hz), and repeats once: sound coming back from walls."""
    body = struct.pack("<6i2f", 0, 0, len(taps), 44, 2, 0, db(wet), 0 if dry is None else db(dry))
    for ms, gain, lp in taps:
        body += struct.pack("<11f", 0, 1, ms / 10000, 0, 0, lp / 20000, 100 / 20000, 1, 1, db(gain), 0.5)
    return _vst("ReaDelay", "redl", body)


def shape(amount):
    """Waveshaping Distortion, 0 to 100. Makes everything dense and rough. It clips above 0 dB."""
    return _js("loser/waveShapingDstr", amount)


def warm(amount):
    """Saturation, 0 to 100: milder and rounder than `shape`."""
    return _js("loser/Saturation", amount)


def clip(threshold, ceiling=-0.1, soft=2):
    """Event Horizon Clipper. Cuts off peaks and brings the rest up."""
    return _js("sstillwell/eventhorizon", threshold, ceiling, soft)


def snap(attack, sustain=0, gain=0):
    """Transient Controller, -100 to 100: more or less attack, and more or less of what follows."""
    return _js("loser/TransientController", attack, sustain, gain)


# ------------------------------------------------------------------ cuts
#
# Rounds touching each other or a magazine, from recordings of magazines being loaded: (recording, second, its peak in dB).
# These have no pitch of their own. Most others do, which is heard as they aren't covered by anything.
ROUNDS = [
    ("U_0", 1.5980, -18.6), ("U_0", 5.5690, -9.3), ("U_0", 8.8920, -22.8), ("U_0", 9.0820, -25.8),
    ("M_1", 4.0460, -24.2), ("M_1", 6.1730, -14.8), ("M_1", 6.5190, -14.9), ("C_15", 1.0740, -26.8),
]


def belt(at, sec, touches, gain, seed, speed=0.75):
    """A belt of rounds on the move, as cuts for `handling`: `touches` of them over `sec` seconds from `at` on, never evenly,
    and none over `gain` dB. Needs the recordings in ROUNDS."""
    gen, cuts, last = np.random.default_rng(seed), [], None
    for i in range(touches):
        k = gen.choice([k for k in range(len(ROUNDS)) if k != last])
        recording, cut, peak = ROUNDS[k]
        when = at + sec * (i + gen.uniform(0, 0.9)) / touches
        cuts.append((recording, cut, 0.045, round(when, 4), round(gain - peak - gen.uniform(0, 9), 1), round(speed * gen.uniform(0.88, 1.12), 3)))
        last = k
    return cuts


# ------------------------------------------------------------------ project


def _guid():
    return "{" + str(uuid.uuid4()).upper() + "}"


class Track:
    def __init__(self, project, name, db, fx, into, mute):
        self.project, self.name, self.db, self.fx = project, name, db, fx
        self.into, self.mute = into, mute
        self.items, self.sends, self.children = [], [], []
        if into:
            into.children.append(self)

    def play(self, layer, at=0.0, db=0.0, start=0.0, sec=None, rate=1.0, out=0.005, fade=0.0):
        """Puts a layer from Media on the track. To use a part of it, give its `start` and how many
        `sec` to play. `rate` changes pitch and length together. `fade` in and `out` in seconds."""
        x, _ = read_wav(SRC / self.project.name / "Media" / f"{layer}.wav")
        longest = (len(x) / 48000 - start) / rate
        self.items.append((layer, at, db, start, min(sec or longest, longest), rate, out, fade))
        return self

    def send(self, to, db=0.0):
        self.sends.append((to, db))
        return self


class Project:
    def __init__(self, name):
        self.name, self.tracks, self.regions, self.master = name, [], [], []

    def track(self, name, db=0.0, fx=(), into=None, mute=False):
        """`into` makes it part of another track, which then mixes it. Add those right after it."""
        t = Track(self, name, db, list(fx), into, mute)
        self.tracks.append(t)
        return t

    def region(self, name, start, end):
        self.regions.append((name, start, end))

    def handling(self, start, sounds, tone=(("bell", 300, 1.5, 3), ("high", 7000, -4))):
        """A folder with a gun's handling sounds, one second apart from `start` on, and a region for each. `sounds` has
        for each name how many seconds it lasts, the dB of its heft, and its cuts from recordings:

            "BoltBack": (0.16, 0, [("C_0", 0.4545, 0.10, 0.002, -3, 0.9), ...])

        This plays rec_C_0 from 0.4545 s on for 0.10 s, 2 ms into the sound, at -3 dB and 0.9 times its speed: below 1 it's
        deeper and longer, for a heavier gun than was recorded. The layer BoltBack_heft plays underneath, unless its dB
        is None. `tone` is what the EQ of all of them does. Returns the folder, for what else belongs in it."""
        # Close to dry: these are heard at a third of the shot's level, so the quiet parts are brought up.
        folder = self.track("HANDLING", fx=[eq(("hp", 90), *tone), comp(-20, 3, attack=1.5, release=50, makeup=6), warm(20), clip(-3, -1), limit(-1)])
        tracks = [self.track(f"Recording {i + 1}", db=-3, into=folder) for i in range(max(len(cuts) for _, _, cuts in sounds.values()))]
        weight = self.track("Heft", db=-12, into=folder)
        for i, (name, (sec, heft_db, cuts)) in enumerate(sounds.items()):
            at = start + i
            for track, (recording, cut, length, later, gain, speed) in zip(tracks, cuts):
                track.play(f"rec_{recording}", at + later, gain, start=cut, sec=length, rate=speed, fade=0.0005, out=min(0.03, length / 4))
            if heft_db is not None:
                weight.play(f"{name}_heft", at, heft_db)
            self.region(name, at, at + sec)
        return folder

    def _depth(self, i):
        """How REAPER marks folders: 1 opens one, and minus how many close after this track."""
        t = self.tracks[i]
        if t.children:
            return 1
        closed, parent = 0, t.into
        last = t
        while parent and parent.children[-1] is last:
            closed, last, parent = closed + 1, parent, parent.into
        return -closed

    def write(self):
        lines = [
            '<REAPER_PROJECT 0.1 "7.86/linux-x86_64" 1767250000',
            "  PANLAW 1", "  SAMPLERATE 48000 1 0", "  RENDER_FMT 0 1 48000", "  TEMPO 120 4 4",
            '  RECORD_PATH "Media" ""',
            "  <RENDER_CFG", "    " + base64.b64encode(b"evaw\x18\0\0").decode(), "  >",  # 24-bit WAV
        ]
        for i, (name, start, end) in enumerate(self.regions, 1):
            lines += [f'  MARKER {i} {start:.6f} "{name}" 1 0 1 R {_guid()} 0', f'  MARKER {i} {end:.6f} "" 1']
        if self.master:
            lines += ["  <MASTERFXLIST", *self._effects(self.master), "  >"]
        for i, t in enumerate(self.tracks):
            depth = self._depth(i)
            lines += [
                f"  <TRACK {_guid()}", f'    NAME "{t.name}"', f"    VOLPAN {db(t.db):.6f} 0 -1 -1 1",
                f"    MUTESOLO {int(t.mute)} 0 0",
                f"    ISBUS {1 if depth == 1 else 2 if depth < 0 else 0} {depth}", "    NCHAN 2", "    FX 1",
            ]
            for j, other in enumerate(self.tracks):
                lines += [f"    AUXRECV {j} 0 {db(gain):.6f} 0 0 0 0 0 0 -1:U 0 -1 ''" for to, gain in other.sends if to is t]
            if t.fx:
                lines += ["    <FXCHAIN", *self._effects(t.fx), "    >"]
            for layer, at, gain, start, sec, rate, out, fade in t.items:
                lines += [
                    "    <ITEM", f"      POSITION {at:.6f}", f"      LENGTH {sec:.6f}", "      LOOP 0",
                    f"      FADEIN 1 {fade:.6f} 0 1 0 0 0", f"      FADEOUT 1 {out:.6f} 0 1 0 0 0",
                    f'      NAME "{layer}"', f"      VOLPAN {db(gain):.6f} 0 1 -1", f"      SOFFS {start:.6f}",
                    f"      PLAYRATE {rate:.6f} 0 0 -1 0 0.0025",
                    "      <SOURCE WAVE", f'        FILE "Media/{layer}.wav"', "      >", "    >",
                ]
            lines.append("  >")
        path = SRC / self.name / f"{self.name}.rpp"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines + [">"]) + "\n")
        print(f"Wrote {path}: {len(self.tracks)} tracks, {len(self.regions)} regions")

    def _effects(self, chain):
        for fx in chain:
            yield "      BYPASS 0 0 0"
            yield from ("      " + line for line in fx)
            yield f"      FXID {_guid()}"
