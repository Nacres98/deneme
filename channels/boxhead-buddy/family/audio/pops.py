"""Balloon pops for #17: one clean generated pop -> s_balpop, and s_balchain = soft pitch-varied copies whose density follows
the picture (0.72 s chain in bl_sky). Run in family/: python3 audio/pops.py"""
import wave

import numpy as np

SR = 48000
w = wave.open("audio/gen/s_poppack.wav"); x = np.frombuffer(w.readframes(-1), "<i2") / 32768.0; e = np.abs(x); i = max(0, int(np.argmax(e > .2 * e.max())) - 60); p = x[i:i + int(.13 * SR)].copy(); p[-2400:] *= np.linspace(1, 0, 2400)


def low(y, fc):
    Y = np.fft.rfft(y, len(y) * 2); f = np.fft.rfftfreq(len(y) * 2, 1 / SR); return np.fft.irfft(Y / (1 + (f / fc) ** 4))[:len(y)]


def save(k, y):
    y = y / np.abs(y).max() * .9; o = wave.open(f"audio/gen/{k}.wav", "wb"); o.setparams((1, 2, SR, 0, "NONE", "")); o.writeframes((y * 32767).astype("<i2").tobytes()); o.close()


save("s_balpop", low(p, 3800)); R = np.random.default_rng(4); out = np.zeros(int(1.0 * SR))
for t in np.sort(.72 * R.beta(1.9, 1.5, 46)):
    s = R.uniform(.72, 1.35); n = int(len(p) / s); q = low(np.interp(np.arange(n) * s, np.arange(len(p)), p), R.uniform(2200, 3600)) * R.uniform(.25, .8); a = int(t * SR); out[a:a + n] += q[:len(out) - a]
save("s_balchain", np.tanh(out * 1.1))
