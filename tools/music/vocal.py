"""Sung vocals without a singing model: Kokoro TTS (Apache-2.0, local) + WORLD re-synthesis.

Each word is spoken by Kokoro, then WORLD re-synthesizes it with the melody's pitch
(F0 replaced by the note, plus glide and vibrato) and the note's timing (the vowel
is stretched, consonants keep their natural length, and the onset consonant lands
just before the beat like a real singer).
"""
import hashlib
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import pyworld as pw
import soundfile as sf
from scipy import signal

from .synth import SR, midi_hz

ROOT = Path(__file__).resolve().parents[2]
TTS_PY = ROOT / ".venv-tts" / "bin" / "python"
CACHE = ROOT / "music" / ".tts_cache"
FS = 24000          # Kokoro output rate
FP = 5.0            # WORLD frame period, ms

_SNIPPET = r"""
import sys, json, numpy as np, soundfile as sf, warnings
warnings.filterwarnings('ignore')
from kokoro import KPipeline
job = json.load(open(sys.argv[1]))
p = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
for it in job:
    parts = [a for _, _, a in p(it['text'], voice=it['voice'], speed=it['speed'])]
    sf.write(it['out'], np.concatenate(parts), 24000)
"""


def _key(text, voice, speed):
    return hashlib.md5(f"{text}|{voice}|{speed}".encode()).hexdigest()[:12]


def speak(words, voice="af_heart", speed=0.9):
    """Synthesize each unique word once (cached). Returns {word: np.array @24k}."""
    CACHE.mkdir(parents=True, exist_ok=True)
    job = []
    for w in set(words):
        out = CACHE / f"{_key(w, voice, speed)}.wav"
        if not out.exists():
            job.append({"text": w, "voice": voice, "speed": speed, "out": str(out)})
    if job:
        jp = CACHE / "_job.json"
        sp = CACHE / "_kokoro.py"
        jp.write_text(json.dumps(job))
        sp.write_text(_SNIPPET)
        env = {**os.environ, "HF_HUB_DISABLE_XET": "1"}
        subprocess.run([str(TTS_PY), "-I", str(sp), str(jp)], check=True, env=env)
    res = {}
    for w in set(words):
        x, _ = sf.read(CACHE / f"{_key(w, voice, speed)}.wav")
        idx = np.where(np.abs(x) > 0.01 * np.max(np.abs(x)))[0]
        res[w] = x[max(0, idx[0] - 120): idx[-1] + 240]
    return res


def sing_word(x, notes, step, transpose=0, vibrato=0.25, glide=0.045, breath=0.12):
    """Re-sing a spoken word on `notes` = [(len_in_steps, midi)], step = seconds per 16th.

    Returns (audio @44.1k, preroll_seconds): place the audio preroll seconds before the note.
    """
    x = x.astype(np.float64)
    f0, sp, ap = pw.wav2world(x, FS, frame_period=FP)
    voiced = np.where(f0 > 0)[0]
    nfr = len(f0)
    if len(voiced) == 0:
        voiced = np.arange(nfr)
    v0, v1 = voiced[0], voiced[-1] + 1
    onset, coda = v0, nfr - v1

    durs = np.array([ln * step for ln, _ in notes])
    total = durs.sum() * 0.94                       # small gap before next word
    fps = 1000 / FP
    coda_t = coda / fps
    body_frames = max(4, int((total - coda_t) * fps))

    # time map: onset as-is, voiced body stretched, coda as-is
    src = np.concatenate([
        np.arange(onset),
        np.linspace(v0, v1 - 1, body_frames),
        np.arange(v1, nfr),
    ])
    si = np.clip(np.round(src).astype(int), 0, nfr - 1)
    sp2, ap2 = sp[si], ap[si]
    voiced_mask = f0[si] > 0

    # pitch curve: notes spread over the body proportionally to their durations
    tgt = np.zeros(len(si))
    bounds = np.concatenate([[0], np.cumsum(durs) / durs.sum()]) * body_frames
    curve = np.zeros(body_frames)
    for i, (_, m) in enumerate(notes):
        curve[int(bounds[i]): int(bounds[i + 1])] = midi_hz(m + transpose)
    curve[curve == 0] = midi_hz(notes[-1][1] + transpose)
    g = max(1, int(glide * fps))
    lc = np.log(curve)
    lc = np.convolve(np.pad(lc, (g, g), mode="edge"), np.ones(g) / g, mode="same")[g:-g]
    t = np.arange(body_frames) / fps
    vib_amt = vibrato * np.clip((t - 0.22) / 0.25, 0, 1)            # vibrato only on held notes
    lc += np.log(2) * (vib_amt / 12) * np.sin(2 * np.pi * 5.4 * t)
    tgt[onset: onset + body_frames] = np.exp(lc)
    tgt[:onset] = curve[0]
    tgt[onset + body_frames:] = curve[-1]
    f0n = np.where(voiced_mask, tgt, 0.0)

    y = pw.synthesize(np.ascontiguousarray(f0n), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), FS, FP)
    # breath noise on top keeps it airy
    y = y + breath * signal.lfilter([1, -0.95], [1], np.random.default_rng(1).standard_normal(len(y))) * 0.002
    y = signal.resample_poly(y, 147, 80)            # 24k -> 44.1k
    fade = int(0.01 * SR)
    y[-fade:] *= np.linspace(1, 0, fade)
    y /= max(1e-9, np.sqrt(np.mean(y ** 2))) * 8    # equal loudness per word
    return y, onset / fps


def sing_lines(song, lines, voice="af_heart", transpose=0, speed=0.9):
    """lines: [(bar, [(word, [(step16, len16, midi), ...]), ...]), ...]
    Returns list of (seconds, audio) events."""
    words = [w for _, ws in lines for w, _ in ws]
    spoken = speak(words, voice, speed)
    step = song.beat / 4
    ev = []
    for bar, ws in lines:
        for w, notes in ws:
            y, pre = sing_word(spoken[w], [(ln, m) for _, ln, m in notes], step, transpose)
            ev.append((song.t(bar, notes[0][0]) - pre, y))
    return ev


SCALE_AM = [57, 59, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84]


def harmonize(lines, degrees=-2, scale=SCALE_AM):
    """Diatonic harmony: move every note by `degrees` scale steps."""
    out = []
    for bar, ws in lines:
        nws = []
        for w, notes in ws:
            nn = []
            for st, ln, m in notes:
                i = int(np.argmin([abs(s - m) for s in scale]))
                nn.append((st, ln, scale[max(0, min(len(scale) - 1, i + degrees))]))
            nws.append((w, nn))
        out.append((bar, nws))
    return out
