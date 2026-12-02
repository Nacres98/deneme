"""Calm, original background bed for explainers: soft electric-piano chords + light pulse. No samples."""
import numpy as np

from tools.shorts.audio import SR, lowpass

CHORDS = [  # Cmaj9, Am9, Fmaj7, G6 (Hz)
    [130.8, 196.0, 246.9, 293.7, 329.6],
    [110.0, 164.8, 196.0, 261.6, 246.9],
    [87.3, 174.6, 220.0, 261.6, 329.6],
    [98.0, 196.0, 246.9, 293.7, 329.6],
]


def calm_bed(duration, bpm=84, seed=5):
    r = np.random.default_rng(seed)
    n = int(duration * SR); out = np.zeros(n, np.float32)
    beat = 60 / bpm; bar = beat * 4

    def add(sig, at):
        i = int(at * SR)
        if i >= n:
            return
        j = min(n, i + len(sig)); out[i:j] += sig[:j - i]

    bars = int(duration / bar) + 2
    for b in range(bars):
        t0 = b * bar; ch = CHORDS[b % 4]
        L = int(bar * 1.15 * SR); tt = np.arange(L) / SR
        env = np.minimum(1, tt / 0.04) * np.exp(-tt * 0.9)
        pad = sum(np.sin(2 * np.pi * f * tt) * (0.6 if k == 0 else 0.35) + 0.08 * np.sin(4 * np.pi * f * tt)
                  for k, f in enumerate(ch))
        add((0.11 * pad * env).astype(np.float32), t0)
        for s in range(8):  # soft 8th-note pluck arpeggio
            f = ch[1 + (s * 3 + b) % 4] * 2
            Lp = int(0.5 * SR); tp = np.arange(Lp) / SR
            pl = np.sin(2 * np.pi * f * tp) * np.exp(-tp * 7) * (0.05 if s % 2 else 0.07)
            add(pl.astype(np.float32), t0 + s * beat / 2)
        for k in (0, 2):  # muted kick-ish pulse
            Lk = int(0.3 * SR); tk = np.arange(Lk) / SR
            add((0.18 * np.sin(2 * np.pi * (50 + 60 * np.exp(-tk * 25)) * tk) * np.exp(-tk * 9)).astype(np.float32), t0 + k * beat)
        for h in range(8):
            Lh = int(0.03 * SR); th = np.arange(Lh) / SR
            add((0.012 * r.standard_normal(Lh) * np.exp(-th * 150)).astype(np.float32), t0 + (h + 0.5) * beat / 2)
    out = lowpass(out, 5000)
    fade = int(2.0 * SR); out[:fade] *= np.linspace(0, 1, fade)
    return out / (np.abs(out).max() + 1e-9) * 0.8
