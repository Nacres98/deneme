"""Natural spoken / half-spoken vocal phrases: Kokoro speech kept at its own pitch and
prosody, only time-stretched slightly (pitch-preserving) to sit on the beat."""
import numpy as np
from pedalboard import time_stretch
from scipy import signal

from .synth import SR
from .vocal import speak


def phrase(text, voice="am_michael", speed=1.0, beats=None, beat_s=0.5, max_ratio=1.18):
    """Return audio @44.1k. If beats is given, stretch toward that length (within max_ratio)."""
    x = speak([text], voice, speed)[text]
    y = signal.resample_poly(x, 147, 80).astype(np.float32)
    if beats:
        target = beats * beat_s
        ratio = len(y) / SR / target          # >1 means we need to speed up
        ratio = float(np.clip(ratio, 1 / max_ratio, max_ratio))
        if abs(ratio - 1) > 0.02:
            y = time_stretch(y[None, :], SR, stretch_factor=ratio)[0]
    fade = int(0.015 * SR)
    y[-fade:] *= np.linspace(1, 0, fade)
    return y / max(1e-9, np.sqrt(np.mean(y ** 2))) / 8
