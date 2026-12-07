"""Track 01 "Afterglow Avenue": organic / afro-melodic house, 120 BPM, A minor.

Demo v4 (after user feedback: softer mix, natural, non-robotic voices).
Style reference (study only, nothing copied): the current melodic/afro house wave
(Keinemusik, Adam Port, Anyma): laid-back groove, organic percussion, round bass,
sparse half-spoken vocal hooks.

Vocals are Kokoro speech at its natural pitch and prosody, only time-fitted to the beat.
  0-7   intro   perc + pad, whisper tag
  8-15  verse   bass + marimba, spoken male verse
  16-23 hook    clap + marimba hook, female hook lines
  24-31 break   no kick, pad opens, whisper ad-libs, build
  32-39 drop    full groove, hook again with male answers
  40-43 outro   perc thins out
Run: python3 -m music.ep_neon_house.t01.song
"""
import json
from pathlib import Path

from pedalboard import Pedalboard, Reverb, Delay, Chorus, Compressor, HighpassFilter, LowpassFilter, PeakFilter

from tools.music import synth as S
from tools.music.mix import Song, master, export, report
from tools.music.spoken import phrase

OUT = Path(__file__).parent / "out"
NAME = "t01_demo_v4"
BPM = 120
BARS = 44

# 8-bar loop, 2 bars per chord
CHORDS = [
    ([57, 60, 64, 67, 71], 33),  # Am9
    ([53, 57, 60, 64], 29),      # Fmaj7
    ([55, 60, 62, 64], 36),      # Cadd9
    ([55, 59, 62, 64], 31),      # G6
]
MARIMBA = [(0, 69), (3, 72), (6, 76), (8, 74), (10, 72), (14, 69),
           (16, 67), (19, 69), (22, 72), (24, 76), (27, 74), (30, 79)]
BASS = [(0, 3, 0), (7, 2, 0), (10, 2, 7), (14, 2, 12)]

M, F, W = "am_michael", "af_heart", "af_nicole"   # male lead, female hook, whisper
VERSE = ["City lights are calling.", "Painting colors on the rain.",
         "Every heartbeat falling...", "into neon, once again."]
HOOK = ["Meet me on Afterglow Avenue.", "Where the neon never sleeps.",
        "Hold on. Don't let the night end.", "You're the light I want to keep."]


def build():
    s = Song(BPM, bars=BARS, tail=4.0)
    r = s.rng
    K = S.soft_kick()
    CL = S.clap(r)

    def section(bar):
        for name, end in (("intro", 8), ("verse", 16), ("hook", 24), ("break", 32), ("drop", 40)):
            if bar < end:
                return name
        return "outro"

    for bar in range(BARS):
        sec = section(bar)
        notes, root = CHORDS[(bar // 2) % 4]
        full = sec in ("hook", "drop")

        if bar % 2 == 0:
            cut = {"intro": 1000 + bar * 150, "verse": 1800, "hook": 2200, "break": 3200,
                   "drop": 2400, "outro": 1500}[sec]
            s.add("pad", S.pad(notes, s.bar * 2, cut, r), s.t(bar), 0.5)

        # percussion: 3-3-2 rim, congas, shaker
        if sec != "break" or bar >= 28:
            for st in range(16):
                s.add("perc", S.pan(S.shaker(r), 0.3), s.t(bar, st), (0.5 if st % 4 == 2 else 0.25) + 0.1 * r.random())
            for st in (3, 6, 11, 14):
                s.add("rim", S.pan(S.rim(r), -0.25), s.t(bar, st), 0.5 + 0.2 * r.random())
            for st, p, slap in ((3, 196, False), (7, 262, True), (10, 196, False), (13, 294, False), (14, 262, False)):
                if sec != "intro" or bar >= 2:
                    s.add("conga", S.pan(S.conga(p, slap, r), 0.35 if p > 200 else -0.1), s.t(bar, st), 0.55 + 0.2 * r.random())

        kick_on = (sec == "intro" and bar >= 4) or sec in ("verse", "hook", "drop") or (sec == "outro" and bar < 42)
        if kick_on:
            for b in range(4):
                at = s.t(bar, b * 4)
                s.add("kick", K, at)
                s.kicks.append(at)
                s.add("hats", S.hat(sec != "verse", r), s.t(bar, b * 4 + 2), 0.35 if sec != "verse" else 0.7)
                if full and b in (1, 3):
                    s.add("clap", CL, at, 0.8)

        if sec in ("verse", "hook", "drop"):
            for st, ln, iv in BASS:
                s.add("bass", S.round_bass(root + 12 + iv, s.s16(ln) * 0.9, r), s.t(bar, st))
        if sec in ("verse", "hook", "drop") and bar % 2 == 0:
            for nt in notes[1:]:
                s.add("keys", S.epiano(nt, s.bar * 1.5, 0.6, r), s.t(bar, 0), 0.3)

        if sec in ("hook", "drop", "break") or (sec == "verse" and bar >= 12):
            if bar % 2 == 0:
                for st, nt in MARIMBA:
                    if sec == "verse" and st % 8 != 0:
                        continue
                    s.add("marimba", S.pan(S.marimba(nt, 0.2, 0.8 + 0.2 * r.random(), r), 0.2 if st % 3 else -0.2),
                          s.t(bar, st), 0.7 if sec != "break" else 0.5)

    # build-up into the drop and a soft impact
    s.add("fx", S.riser(s.bar * 2, r), s.t(30), 0.4)
    s.add("fx", S.impact(r), s.t(32), 0.45)

    # ---------------------------------------------------------------- vocals (natural speech)
    b = s.beat
    def say(bus, text, voice, bar, step=0, beats=None, speed=0.95, gain=1.0, p=0.0):
        s.add(bus, S.pan(phrase(text, voice, speed, beats, b), p), s.t(bar, step), gain)

    say("whisper", "afterglow...", W, 6, 8, speed=0.85, p=0.3)
    for i, line in enumerate(VERSE):
        say("vox", line, M, 8 + 2 * i, 2, beats=5, speed=0.92)
    for i, line in enumerate(HOOK):
        say("vox_f", line, F, 16 + 2 * i, 0, beats=5, speed=0.95)
    say("whisper", "don't let go...", W, 25, 0, speed=0.85, p=-0.3)
    say("whisper", "afterglow...", W, 27, 8, speed=0.85, p=0.3)
    say("vox", "Hold on.", M, 30, 8, speed=0.9)
    for i, line in enumerate(HOOK):
        say("vox_f", line, F, 32 + 2 * i, 0, beats=5, speed=0.95)
        say("vox", ["Afterglow.", "Never sleeps.", "Hold on.", "Keep it."][i], M, 33 + 2 * i, 8, speed=0.9, gain=0.5, p=-0.2)
    say("whisper", "afterglow...", W, 41, 0, speed=0.85)

    # ---------------------------------------------------------------- bus fx
    dotted8 = s.beat * 0.75
    vchain = [HighpassFilter(110), PeakFilter(cutoff_frequency_hz=300, gain_db=-2, q=1.0),
              PeakFilter(cutoff_frequency_hz=4000, gain_db=2, q=0.7),
              Compressor(threshold_db=-22, ratio=3, attack_ms=8, release_ms=120)]
    s.fx("vox", Pedalboard(vchain + [Delay(delay_seconds=dotted8, feedback=0.25, mix=0.12),
                                     Reverb(room_size=0.55, wet_level=0.2, dry_level=0.85)]))
    s.fx("vox_f", Pedalboard(vchain + [PeakFilter(cutoff_frequency_hz=2500, gain_db=2.5, q=0.8), Delay(delay_seconds=dotted8, feedback=0.3, mix=0.15),
                                       Reverb(room_size=0.65, wet_level=0.25, dry_level=0.85)]))
    s.fx("whisper", Pedalboard([HighpassFilter(250), Delay(delay_seconds=s.beat, feedback=0.4, mix=0.3),
                                Reverb(room_size=0.9, wet_level=0.45, dry_level=0.6)]))
    s.fx("pad", Pedalboard([PeakFilter(cutoff_frequency_hz=400, gain_db=-3, q=0.8), Chorus(rate_hz=0.25, depth=0.2, mix=0.3), Reverb(room_size=0.85, wet_level=0.35, dry_level=0.7)]))
    s.fx("keys", Pedalboard([HighpassFilter(250), LowpassFilter(4500), Chorus(rate_hz=0.6, depth=0.25, mix=0.4),
                             Reverb(room_size=0.6, wet_level=0.25)]))
    s.fx("marimba", Pedalboard([Delay(delay_seconds=dotted8, feedback=0.3, mix=0.22), Reverb(room_size=0.6, wet_level=0.25)]))
    s.fx("conga", Pedalboard([Reverb(room_size=0.35, wet_level=0.15)]))
    s.fx("rim", Pedalboard([Delay(delay_seconds=dotted8, feedback=0.2, mix=0.15), Reverb(room_size=0.4, wet_level=0.15)]))
    s.fx("clap", Pedalboard([Reverb(room_size=0.4, wet_level=0.22, dry_level=0.85)]))

    levels = {"kick": -6, "clap": -11, "hats": -11, "perc": -12, "rim": -14, "conga": -12, "bass": -11,
              "pad": -14, "keys": -15, "marimba": -10, "fx": -15,
              "vox": -7, "vox_f": -5, "whisper": -12}
    return s.mixdown(levels, duck=("bass", "pad", "keys", "marimba"), depth=0.4)


if __name__ == "__main__":
    mix = build()
    audio, lufs = master(mix, target_lufs=-12.0)
    wav, mp3 = export(audio, OUT, NAME)
    rep = report(audio)
    (OUT / f"{NAME}.json").write_text(json.dumps(rep, indent=1))
    print(mp3)
    print(json.dumps(rep, indent=1))
