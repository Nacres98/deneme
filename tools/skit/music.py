"""Original music beds for skits (synthesised in code, no samples).

boombap(): calm, bass-heavy lo-fi hip-hop at ~103 BPM: warm kick, soft snare, quiet swung hats, sine bass and
Rhodes-like jazzy chords. Calm-sound rule: everything band-limited, nothing piercing above ~5 kHz."""
import numpy as np
from tools.shorts import audio

SR = audio.SR


def _band(x, lo, hi, order=2):
    for _ in range(order):
        x = audio.lowpass(audio.highpass(x, lo), hi)
    return x


def boombap(duration, bpm=103, seed=11):
    rng = np.random.default_rng(seed); n = int((duration + 1) * SR); out = np.zeros(n, np.float32)
    beat = 60 / bpm; step = beat / 4; swing = 0.14 * step

    def add(sig, at, g=1.0):
        i = int(at * SR)
        if 0 <= i < n:
            j = min(n, i + len(sig)); out[i:j] += (sig[:j - i] * g).astype(np.float32)

    def kick():
        L = int(0.45 * SR); t = np.arange(L) / SR; f = 48 + 90 * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)

    def snare():
        L = int(0.25 * SR); t = np.arange(L) / SR
        nz = _band(rng.standard_normal(L).astype(np.float32), 300, 3500) * np.exp(-t * 18)
        return nz * 0.8 + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30) * 0.5

    def hat():
        L = int(0.05 * SR); t = np.arange(L) / SR
        return _band(rng.standard_normal(L).astype(np.float32), 3000, 6000, 1) * np.exp(-t * 70)

    def rhodes(freqs, dur):
        L = int(dur * SR); t = np.arange(L) / SR; x = np.zeros(L)
        for f in freqs:
            x += np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6)) / len(freqs)
        return x * np.minimum(1, t * 120) * np.exp(-t * 1.6) * (1 + 0.15 * np.sin(2 * np.pi * 4.5 * t))

    def bass(f, dur):
        L = int(dur * SR); t = np.arange(L) / SR
        return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t * 200) * np.exp(-t * 1.5)

    # Dm9 - G13 - Cmaj9 - Am9 (jazzy, warm)
    prog = [(73.4, [293.7, 349.2, 440.0, 523.3, 659.3]), (98.0, [349.2, 440.0, 493.9, 659.3]),
            (65.4, [329.6, 392.0, 493.9, 587.3]), (55.0, [261.6, 329.6, 392.0, 493.9])]
    bars = int(duration / (4 * beat)) + 2
    for b in range(bars):
        t0 = b * 4 * beat; root, ch = prog[b % 4]
        for k, g in ((0, 1.0), (7, 0.6), (10, 0.85)) if b % 2 == 0 else ((0, 1.0), (10, 0.8), (14, 0.5)):
            add(kick(), t0 + k * step, 0.5 * g)
        for k in (4, 12):
            add(snare(), t0 + k * step, 0.5)
        for h in range(8):
            add(hat(), t0 + h * 2 * step + (swing if h % 2 else 0), 0.10 if h % 2 else 0.16)
        add(rhodes(ch, 4 * beat * 0.95), t0, 0.75)
        add(rhodes(ch[1:], 1.2 * beat), t0 + 6 * step + swing, 0.4)
        add(bass(root, 2.6 * beat), t0, 0.32); add(bass(root * 1.5, 1.2 * beat), t0 + 10 * step, 0.22)
    out = audio.lowpass(out, 5000)
    return (out[:int(duration * SR)] / (np.abs(out).max() + 1e-9) * 0.85).astype(np.float32)


STYLES = {"boombap": boombap}
