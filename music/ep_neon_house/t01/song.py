"""Track 01 (working title "Afterglow Avenue"): melodic house, 122 BPM, A minor.

Demo v1: 32 bars (~63 s): intro, groove, break with build, drop.
Run: python3 -m music.ep_neon_house.t01.song
"""
import json
from pathlib import Path

import numpy as np
from pedalboard import Pedalboard, Reverb, Delay, Chorus, Compressor, HighpassFilter

from tools.music import synth as S
from tools.music.mix import Song, master, export, report

OUT = Path(__file__).parent / "out"
BPM = 122

# i - VI - III - VII in A minor, voiced for warmth
CHORDS = [
    ([57, 60, 64, 67, 71], 33),  # Am9
    ([53, 57, 60, 64], 29),      # Fmaj7
    ([55, 60, 62, 64], 36),      # Cadd9
    ([55, 59, 62, 64], 31),      # G6
]

# 4-bar hook: (16th step, midi note, length in 16ths)
HOOK = [
    [(0, 76, 2), (3, 74, 1), (4, 72, 2), (6, 76, 2), (8, 81, 3), (11, 79, 1), (12, 76, 4)],
    [(0, 76, 2), (3, 72, 1), (4, 69, 2), (6, 72, 2), (8, 77, 3), (11, 76, 1), (12, 72, 4)],
    [(0, 79, 2), (3, 76, 1), (4, 74, 2), (6, 76, 2), (8, 79, 3), (11, 81, 1), (12, 79, 4)],
    [(0, 74, 2), (3, 71, 1), (4, 74, 2), (6, 76, 2), (8, 79, 2), (10, 76, 2), (12, 74, 2), (14, 71, 2)],
]

STAB = [(0, 3), (6, 2), (10, 2), (14, 2)]          # e-piano rhythm
BASS = [(2, 2, 0), (6, 2, 0), (10, 2, 12), (14, 2, 0)]  # offbeat bass, (step, len, octave)


def build():
    s = Song(BPM, bars=32, tail=4.0)
    r = s.rng
    K = S.kick()
    CL = S.clap(r)

    def drums(bar, clap=True, hats=True, open_hats=False, shaker=False):
        for b in range(4):
            at = s.t(bar, b * 4)
            s.add("kick", K, at)
            s.kicks.append(at)
            if clap and b in (1, 3):
                s.add("clap", CL, at)
            if hats:
                s.add("hats", S.hat(False, r), s.t(bar, b * 4 + 2), 0.9 + 0.1 * r.random())
                if open_hats:
                    s.add("hats", S.hat(True, r), s.t(bar, b * 4 + 2), 0.5)
            if shaker:
                for st in (1, 3):
                    s.add("perc", S.pan(S.shaker(r), 0.35), s.t(bar, b * 4 + st), 0.5 + 0.2 * r.random())

    for bar in range(32):
        notes, root = CHORDS[bar % 4]
        sec = "intro" if bar < 8 else "groove" if bar < 16 else "break" if bar < 20 else "drop"

        # pad: always present, opens up over the intro and break
        cutoff = {"intro": 1200 + bar * 250, "groove": 2800, "break": 4000, "drop": 4500}[sec]
        s.add("pad", S.pad(notes, s.bar, cutoff, r), s.t(bar), 0.55 if sec != "drop" else 0.4)

        if sec == "intro" and bar >= 4:
            drums(bar, clap=False, hats=bar >= 6)
        if sec in ("groove", "drop"):
            drums(bar, open_hats=sec == "drop", shaker=True)

        if sec in ("groove", "drop") or (sec == "intro" and bar >= 2):
            for st, ln in STAB:
                vel = 0.8 + 0.2 * r.random()
                for nt in notes[1:]:
                    s.add("keys", S.epiano(nt, s.s16(ln), vel, r), s.t(bar, st), 0.35)

        if sec in ("groove", "drop"):
            for st, ln, octv in BASS:
                s.add("bass", S.bass(root + 12 + octv, s.s16(ln) * 0.9, 900 if sec == "drop" else 700, r),
                      s.t(bar, st))

        if sec in ("break", "drop"):
            for st, nt, ln in HOOK[bar % 4]:
                s.add("pluck", S.pluck(nt, s.s16(ln), 2500 if sec == "break" else 5200, r), s.t(bar, st))
                if sec == "drop" and bar >= 24:
                    s.add("lead", S.lead(nt + 12, s.s16(ln) * 0.95, r), s.t(bar, st), 0.18)

    # build-up in bars 18-19: riser + accelerating snare roll, then impact on the drop
    s.add("fx", S.riser(s.bar * 2, r), s.t(18), 0.6)
    for i in range(32):
        s.add("perc", S.pan(S.snare(r)), s.t(18, i), 0.08 + 0.3 * i / 32)
    s.add("fx", S.impact(r), s.t(20), 0.8)
    s.add("hats", S.pan(S.hat(True, r)), s.t(20), 1.2)

    # bus effects
    dotted8 = s.beat * 0.75
    s.fx("pad", Pedalboard([Chorus(rate_hz=0.3, depth=0.2, mix=0.3), Reverb(room_size=0.85, wet_level=0.35, dry_level=0.7)]))
    s.fx("keys", Pedalboard([HighpassFilter(200), Chorus(rate_hz=0.8, depth=0.25, mix=0.4), Reverb(room_size=0.5, wet_level=0.2)]))
    s.fx("pluck", Pedalboard([Delay(delay_seconds=dotted8, feedback=0.35, mix=0.25), Reverb(room_size=0.7, wet_level=0.28)]))
    s.fx("lead", Pedalboard([HighpassFilter(300), Delay(delay_seconds=dotted8, feedback=0.3, mix=0.2), Reverb(room_size=0.8, wet_level=0.35)]))
    s.fx("clap", Pedalboard([Reverb(room_size=0.35, wet_level=0.18, dry_level=0.9)]))
    s.fx("perc", Pedalboard([Reverb(room_size=0.4, wet_level=0.15)]))
    s.fx("drums_bus", Pedalboard([Compressor(threshold_db=-12, ratio=3)]))

    levels = {"kick": -5, "clap": -8, "hats": -10, "perc": -11, "bass": -7, "pad": -10,
              "keys": -9, "pluck": -7, "lead": -8, "fx": -12}
    mix = s.mixdown(levels, duck=("bass", "pad", "keys", "pluck", "lead"), depth=0.6)
    return mix


if __name__ == "__main__":
    mix = build()
    audio, lufs = master(mix, target_lufs=-10.0)
    wav, mp3 = export(audio, OUT, "t01_demo_v2")
    rep = report(audio)
    (OUT / "t01_demo_v2.json").write_text(json.dumps(rep, indent=1))
    print(mp3)
    print(json.dumps(rep, indent=1))
