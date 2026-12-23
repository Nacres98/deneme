"""Mouth shapes from a voice clip: open = loudness, width = brightness (spectral centroid). 100 Hz tracks."""
import wave

import numpy as np

RATE = 100
_C = {}


def load(path):
    w = wave.open(str(path)); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
    sr = w.getframerate()
    on = int(np.argmax(np.abs(x) > 0.02 * np.abs(x).max()))   # trim leading silence (the clip starts where the voice starts)
    return x[on:], sr


def track(path):
    if path in _C:
        return _C[path]
    x, sr = load(path); hop = sr // RATE; win = hop * 2
    n = max(1, (len(x) - win) // hop)
    rms = np.array([np.sqrt(np.mean(x[i * hop:i * hop + win] ** 2)) for i in range(n)])
    cen = []
    f = np.fft.rfftfreq(win, 1 / sr)
    for i in range(n):
        X = np.abs(np.fft.rfft(x[i * hop:i * hop + win] * np.hanning(win)))
        cen.append((X[(f > 80) & (f < 5000)] * f[(f > 80) & (f < 5000)]).sum() / (X[(f > 80) & (f < 5000)].sum() + 1e-9))
    cen = np.array(cen)
    op = np.clip((rms / (rms.max() + 1e-9)) ** 0.7 * 1.05, 0, 1)
    k = np.hanning(5); k /= k.sum(); op = np.convolve(op, k, "same")
    wid = np.clip(0.45 + (cen - 700) / 1600, 0.45, 1.2); wid = np.convolve(wid, k, "same")
    _C[path] = (op, wid)
    return _C[path]


def mouth(events, who, t, root):
    """events: [(t0, clip_key, who, gain_db)]; returns (open, width) or None."""
    for t0, key, w, *_ in events:
        if w != who or t < t0:
            continue
        op, wid = track(f"{root}/{key}.wav")
        j = int((t - t0) * RATE)
        if j < len(op):
            return (float(op[j]), float(wid[j])) if op[j] > 0.06 else (0.0, 0.8)
    return None
