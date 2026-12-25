"""Lip sync: per-character times from ElevenLabs + loudness -> smooth (open, wide, round) curves at 120 Hz."""
import json, re, wave
from pathlib import Path
import numpy as np
R = 120; _C = {}
VIS = {**{c: (.72, 1.05, 0) for c in "a"}, "e": (.46, 1.15, 0), "i": (.42, 1.14, 0), "y": (.34, 1.12, 0), "o": (.66, .85, .75), "u": (.40, .72, 1.0), "w": (.22, .62, 1.0), "r": (.28, .84, .4), "l": (.36, 1.0, 0), "h": (.42, 1.0, 0),
       **{c: (.0, 1.0, .1) for c in "bmp"}, **{c: (.10, 1.02, 0) for c in "fv"}, **{c: (.20, 1.08, 0) for c in "tdnszcxjkgq"}}


def curve(root, key):
    k = f"{root}/{key}"
    if k in _C: return _C[k]
    w = wave.open(k + ".wav"); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0; n = int(len(x) / sr * R) + 40; O = np.zeros((n, 3)); O[:, 1] = 1
    rms = np.array([np.sqrt(np.mean(x[int(i / R * sr):int(i / R * sr) + sr // 40] ** 2) + 1e-12) if i / R * sr < len(x) else 0 for i in range(n)]); amp = np.clip(rms / (np.percentile(rms[rms > 0], 92) + 1e-9), 0, 1.3) ** .45
    a = json.loads(Path(k + ".align.json").read_text()); dep = 0
    for c, s, e in zip(a["c"], a["s"], a["e"]):
        if c == "[": dep = 1
        if c == "]": dep = 0; continue
        v = None if dep else VIS.get(c.lower())
        if v: i, j = int(s * R) - 3, max(int(e * R), int(s * R) + 5); O[max(i, 0):j] = v
    g = np.exp(-(np.arange(-10, 11) / 4.2) ** 2); g /= g.sum(); O[:, 0] *= np.clip(amp, 0, 1.2) * (rms > .012 * rms.max()); O = np.stack([np.convolve(O[:, q], g, "same") for q in range(3)], 1); O[:12, 1] = O[-12:, 1] = 1; _C[k] = O; return O


def mouth(root, events, who, t):
    """events: [(absolute start, key, who)]"""
    for t0, key, w in events:
        if w == who:
            O = curve(root, key); i = (t - t0) * R
            if 0 <= i < len(O) - 1: return tuple(O[int(i)] * (1 - i % 1) + O[int(i) + 1] * (i % 1))
    return (0.0, 1.0, 0.0)
