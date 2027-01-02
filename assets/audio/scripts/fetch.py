"""Gets recordings of real guns being handled, from the Free Firearm Sound Library (CC0).

    python3 assets/audio/scripts/fetch.py find SKS            # what there is. Or a word, such as "mag"
    python3 assets/audio/scripts/fetch.py get AK47 C_10 C_11  # into src/AK47/Media/rec_C_10.wav

Everything in it is listed in assets/audio/recordings.tsv. Add what you use to assets/audio/SOURCES.md.
The originals are 192 kHz with the same sound on both sides: this keeps one side, at 48 kHz.
"""

import csv
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request

from synth import AUDIO, SRC

LIBRARY = "https://archive.org/download/the-free-firearm-sound-effects-library-by-still-north-media/Raw%20Master%20Tracks.zip/"


def main():
    with open(AUDIO / "recordings.tsv") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    command, *words = sys.argv[1:]
    if command == "find":
        for r in rows:
            if all(w.lower() in " ".join(r.values()).lower() for w in words):
                print(f"{r['file']:6} {r['gun']:26} {r['what']}")
        return
    name, *files = words
    for file in files:
        gun = next(r["gun"] for r in rows if r["file"] == file)
        out = SRC / name / "Media" / f"rec_{file}.wav"
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(suffix=".wav") as raw:
            with urllib.request.urlopen(LIBRARY + urllib.parse.quote(f"Master Tracks/{gun}/{file}.wav", safe="")) as page:
                raw.write(page.read())
            raw.flush()
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw.name, "-af", "pan=mono|c0=c0", "-ar", "48000", "-c:a", "pcm_s24le", out], check=True)
        print(f"Wrote {out}")


main()
