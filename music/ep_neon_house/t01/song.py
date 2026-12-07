"""Track 01 "Afterglow Avenue": melodic house, 122 BPM, A minor.

Demo v3: 40 bars (~79 s) with sung vocals (Kokoro TTS + WORLD, no singing model).
  0-7   intro            pad, keys, kick/hats come in
  8-15  verse            groove + verse vocal
  16-19 break            chorus first half, exposed, + build-up
  20-27 drop A           instrumental hook (pluck + lead)
  28-35 drop B / chorus  full chorus vocal + harmony over the groove
  36-39 outro            vocal tag, drums thin out
Run: python3 -m music.ep_neon_house.t01.song
"""
import json
from pathlib import Path

from pedalboard import (Pedalboard, Reverb, Delay, Chorus, Compressor, HighpassFilter, PeakFilter)

from tools.music import synth as S
from tools.music.mix import Song, master, export, report
from tools.music.vocal import sing_lines, harmonize

OUT = Path(__file__).parent / "out"
NAME = "t01_demo_v3"
BPM = 122
BARS = 40

CHORDS = [
    ([57, 60, 64, 67, 71], 33),  # Am9
    ([53, 57, 60, 64], 29),      # Fmaj7
    ([55, 60, 62, 64], 36),      # Cadd9
    ([55, 59, 62, 64], 31),      # G6
]

HOOK = [
    [(0, 76, 2), (3, 74, 1), (4, 72, 2), (6, 76, 2), (8, 81, 3), (11, 79, 1), (12, 76, 4)],
    [(0, 76, 2), (3, 72, 1), (4, 69, 2), (6, 72, 2), (8, 77, 3), (11, 76, 1), (12, 72, 4)],
    [(0, 79, 2), (3, 76, 1), (4, 74, 2), (6, 76, 2), (8, 79, 3), (11, 81, 1), (12, 79, 4)],
    [(0, 74, 2), (3, 71, 1), (4, 74, 2), (6, 76, 2), (8, 79, 2), (10, 76, 2), (12, 74, 2), (14, 71, 2)],
]
STAB = [(0, 3), (6, 2), (10, 2), (14, 2)]
BASS = [(2, 2, 0), (6, 2, 0), (10, 2, 12), (14, 2, 0)]

# ---------------------------------------------------------------- lyrics
# Each line spans 2 bars. Words: (word, [(step16 from line start, len16, midi), ...])
VERSE = [
    [("city", [(0, 2, 64), (2, 2, 64)]), ("lights", [(4, 4, 67)]), ("are", [(8, 2, 64)]),
     ("calling", [(10, 2, 62), (12, 6, 60)])],
    [("painting", [(0, 2, 60), (2, 2, 62)]), ("colors", [(4, 2, 64), (6, 2, 62)]), ("on", [(8, 2, 60)]),
     ("the", [(10, 2, 59)]), ("rain", [(14, 10, 62)])],
    [("every", [(0, 2, 64), (2, 2, 64)]), ("heartbeat", [(4, 4, 67), (8, 2, 69)]),
     ("falling", [(10, 2, 67), (12, 6, 64)])],
    [("into", [(0, 2, 64), (2, 2, 62)]), ("neon", [(4, 2, 64), (6, 2, 67)]), ("once", [(8, 2, 64)]),
     ("again", [(10, 2, 62), (14, 10, 59)])],
]
CHORUS = [
    [("meet", [(0, 2, 76)]), ("me", [(2, 2, 76)]), ("on", [(4, 2, 74)]),
     ("afterglow", [(6, 2, 72), (8, 2, 74), (10, 4, 76)]), ("avenue", [(16, 2, 72), (18, 2, 69), (20, 8, 72)])],
    [("where", [(0, 2, 76)]), ("the", [(2, 2, 76)]), ("neon", [(4, 2, 79), (6, 4, 76)]),
     ("never", [(10, 2, 74), (12, 2, 72)]), ("sleeps", [(16, 10, 74)])],
    [("hold", [(0, 4, 76)]), ("on", [(4, 4, 74)]), ("don't", [(8, 2, 72)]), ("let", [(10, 2, 72)]),
     ("the", [(12, 2, 69)]), ("night", [(14, 4, 72)]), ("end", [(18, 10, 77)])],
    [("you're", [(0, 2, 76)]), ("the", [(2, 2, 74)]), ("light", [(4, 4, 79)]), ("I", [(8, 2, 76)]),
     ("want", [(10, 2, 74)]), ("to", [(12, 2, 72)]), ("keep", [(16, 12, 71)])],
]
TAG = [[("hold", [(0, 4, 76)]), ("on", [(4, 8, 74)])]]


def place(lines, bar0):
    """Lines of 2 bars each starting at bar0 -> sing_lines format (bar, [(word, [(step, len, midi)])])."""
    out = []
    for i, ln in enumerate(lines):
        out.append((bar0 + 2 * i, ln))
    return out


def build():
    s = Song(BPM, bars=BARS, tail=4.0)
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

    def section(bar):
        for name, end in (("intro", 8), ("verse", 16), ("break", 20), ("dropA", 28), ("dropB", 36)):
            if bar < end:
                return name
        return "outro"

    for bar in range(BARS):
        notes, root = CHORDS[bar % 4]
        sec = section(bar)
        cutoff = {"intro": 1200 + bar * 250, "verse": 2800, "break": 4000,
                  "dropA": 4500, "dropB": 3800, "outro": 3000 - (bar - 36) * 400}[sec]
        s.add("pad", S.pad(notes, s.bar, cutoff, r), s.t(bar), 0.4 if sec == "dropA" else 0.55)

        if sec == "intro" and bar >= 4:
            drums(bar, clap=False, hats=bar >= 6)
        if sec in ("verse", "dropA", "dropB"):
            drums(bar, open_hats=sec != "verse", shaker=True)
        if sec == "outro":
            drums(bar, clap=bar < 38, hats=True)

        if sec in ("verse", "dropA", "dropB") or (sec == "intro" and bar >= 2):
            for st, ln in STAB:
                vel = 0.8 + 0.2 * r.random()
                for nt in notes[1:]:
                    s.add("keys", S.epiano(nt, s.s16(ln), vel, r), s.t(bar, st), 0.35)

        if sec in ("verse", "dropA", "dropB"):
            for st, ln, octv in BASS:
                s.add("bass", S.bass(root + 12 + octv, s.s16(ln) * 0.9, 900 if sec != "verse" else 700, r),
                      s.t(bar, st))

        if sec in ("break", "dropA"):
            for st, nt, ln in HOOK[bar % 4]:
                s.add("pluck", S.pluck(nt, s.s16(ln), 2500 if sec == "break" else 5200, r), s.t(bar, st),
                      0.6 if sec == "break" else 1.0)
                if sec == "dropA" and bar >= 24:
                    s.add("lead", S.lead(nt + 12, s.s16(ln) * 0.95, r), s.t(bar, st), 0.18)
        if sec == "dropB":
            # hook answers the vocal one octave down, quietly, only in the gaps (last beat of each 2-bar line)
            if bar % 2 == 1:
                for st, nt, ln in HOOK[bar % 4]:
                    if st >= 8:
                        s.add("pluck", S.pluck(nt - 12, s.s16(ln), 3000, r), s.t(bar, st), 0.5)

    # build-up into drop A
    s.add("fx", S.riser(s.bar * 2, r), s.t(18), 0.6)
    for i in range(32):
        s.add("perc", S.pan(S.snare(r)), s.t(18, i), 0.08 + 0.3 * i / 32)
    s.add("fx", S.impact(r), s.t(20), 0.8)
    s.add("hats", S.pan(S.hat(True, r)), s.t(20), 1.2)
    s.add("fx", S.riser(s.bar, r), s.t(27), 0.35)
    s.add("fx", S.impact(r), s.t(28), 0.5)

    # ---------------------------------------------------------------- vocals
    lead_lines = place(VERSE, 8) + place(CHORUS[:2], 16) + place(CHORUS, 28) + place(TAG, 36) + place(TAG, 38)
    for t, y in sing_lines(s, lead_lines, voice="af_heart"):
        s.add("vox", S.pan(y, 0.0), t)
    # double on the chorus with a second voice for thickness, plus a diatonic third below
    chorus_b = place(CHORUS, 28)
    for t, y in sing_lines(s, chorus_b, voice="af_bella"):
        s.add("vox_dbl", S.pan(y, -0.35), t + 0.012)
    for t, y in sing_lines(s, harmonize(chorus_b, -2), voice="af_bella"):
        s.add("vox_harm", S.pan(y, 0.4), t)

    # ---------------------------------------------------------------- bus fx
    dotted8 = s.beat * 0.75
    vox_chain = [HighpassFilter(140), PeakFilter(cutoff_frequency_hz=3200, gain_db=3, q=0.8),
                 PeakFilter(cutoff_frequency_hz=350, gain_db=-2.5, q=1.0),
                 Compressor(threshold_db=-20, ratio=4, attack_ms=5, release_ms=80)]
    s.fx("vox", Pedalboard(vox_chain + [Delay(delay_seconds=dotted8, feedback=0.3, mix=0.14),
                                        Reverb(room_size=0.6, wet_level=0.22, dry_level=0.85)]))
    s.fx("vox_dbl", Pedalboard(vox_chain + [Reverb(room_size=0.6, wet_level=0.25)]))
    s.fx("vox_harm", Pedalboard(vox_chain + [Chorus(rate_hz=0.6, depth=0.2, mix=0.4), Reverb(room_size=0.7, wet_level=0.3)]))
    s.fx("pad", Pedalboard([Chorus(rate_hz=0.3, depth=0.2, mix=0.3), Reverb(room_size=0.85, wet_level=0.35, dry_level=0.7)]))
    s.fx("keys", Pedalboard([HighpassFilter(200), Chorus(rate_hz=0.8, depth=0.25, mix=0.4), Reverb(room_size=0.5, wet_level=0.2)]))
    s.fx("pluck", Pedalboard([Delay(delay_seconds=dotted8, feedback=0.35, mix=0.25), Reverb(room_size=0.7, wet_level=0.28)]))
    s.fx("lead", Pedalboard([HighpassFilter(300), Delay(delay_seconds=dotted8, feedback=0.3, mix=0.2), Reverb(room_size=0.8, wet_level=0.35)]))
    s.fx("clap", Pedalboard([Reverb(room_size=0.35, wet_level=0.18, dry_level=0.9)]))
    s.fx("perc", Pedalboard([Reverb(room_size=0.4, wet_level=0.15)]))

    levels = {"kick": -5, "clap": -8, "hats": -10, "perc": -11, "bass": -7, "pad": -10,
              "keys": -9, "pluck": -7, "lead": -8, "fx": -12,
              "vox": -3, "vox_dbl": -11, "vox_harm": -11}
    return s.mixdown(levels, duck=("bass", "pad", "keys", "pluck", "lead"), depth=0.6)


if __name__ == "__main__":
    mix = build()
    audio, lufs = master(mix, target_lufs=-10.0)
    wav, mp3 = export(audio, OUT, NAME)
    rep = report(audio)
    (OUT / f"{NAME}.json").write_text(json.dumps(rep, indent=1))
    print(mp3)
    print(json.dumps(rep, indent=1))
