"""Arrangement timeline, buses, sidechain and mastering."""
import json
import subprocess
from pathlib import Path

import numpy as np
import pyloudnorm
import soundfile as sf
from pedalboard import Pedalboard, Compressor, Limiter, HighpassFilter, HighShelfFilter, LowShelfFilter

from .synth import SR


class Song:
    def __init__(self, bpm, bars, tail=4.0, seed=7):
        self.bpm = bpm
        self.beat = 60.0 / bpm
        self.bar = self.beat * 4
        self.n = int((bars * self.bar + tail) * SR)
        self.buses = {}
        self.kicks = []
        self.rng = np.random.default_rng(seed)

    def t(self, bar, step16=0.0):
        """Seconds at a bar (0-based) plus 16th steps."""
        return bar * self.bar + step16 * self.beat / 4

    def s16(self, steps):
        return steps * self.beat / 4

    def add(self, bus, sig, at, gain=1.0):
        sig = np.atleast_2d(sig)
        if sig.shape[0] == 1:
            sig = np.vstack([sig, sig])
        buf = self.buses.setdefault(bus, np.zeros((2, self.n)))
        i = int(at * SR)
        if i >= self.n:
            return
        m = min(sig.shape[1], self.n - i)
        buf[:, i : i + m] += sig[:, :m] * gain

    def sidechain(self, depth=0.6, release=None):
        """Gain curve that ducks on every registered kick hit."""
        release = release or self.beat * 0.85
        g = np.ones(self.n)
        nr = int(release * SR)
        x = np.linspace(0, 1, nr)
        curve = 1 - depth * (1 - x ** 1.6)
        for k in self.kicks:
            i = int(k * SR)
            m = min(nr, self.n - i)
            g[i : i + m] = np.minimum(g[i : i + m], curve[:m])
        return g

    def fx(self, bus, board):
        if bus in self.buses:
            self.buses[bus] = board(self.buses[bus].astype(np.float32), SR).astype(np.float64)

    def mixdown(self, levels, duck=(), depth=0.6):
        sc = self.sidechain(depth)
        out = np.zeros((2, self.n))
        for bus, buf in self.buses.items():
            g = 10 ** (levels.get(bus, 0.0) / 20)
            out += buf * g * (sc if bus in duck else 1.0)
        return out


def master(mix, target_lufs=-10.0, ceiling_db=-1.0):
    chain = Pedalboard([
        HighpassFilter(30),
        LowShelfFilter(cutoff_frequency_hz=70, gain_db=-2.5),
        HighShelfFilter(cutoff_frequency_hz=7000, gain_db=2.5),
        Compressor(threshold_db=-14, ratio=2.0, attack_ms=20, release_ms=180),
    ])
    y = chain(mix.astype(np.float32), SR).astype(np.float64)
    meter = pyloudnorm.Meter(SR)
    lim = Pedalboard([Limiter(threshold_db=ceiling_db, release_ms=120)])
    gain = 0.0
    for _ in range(6):
        z = lim((y * 10 ** (gain / 20)).astype(np.float32), SR).astype(np.float64)
        lufs = meter.integrated_loudness(z.T)
        if abs(lufs - target_lufs) < 0.3:
            break
        gain += target_lufs - lufs
    peak = np.max(np.abs(z))
    if peak > 10 ** (ceiling_db / 20):
        z *= 10 ** (ceiling_db / 20) / peak
    return z, meter.integrated_loudness(z.T)


def export(audio, out_dir, name):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    wav = out_dir / f"{name}.wav"
    mp3 = out_dir / f"{name}.mp3"
    sf.write(wav, audio.T, SR, subtype="PCM_24")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "320k", str(mp3)], check=True)
    return wav, mp3


def report(audio):
    meter = pyloudnorm.Meter(SR)
    spec = np.abs(np.fft.rfft(audio.mean(0)))
    freqs = np.fft.rfftfreq(audio.shape[1], 1 / SR)
    bands = {"sub<60": (20, 60), "bass60-250": (60, 250), "low-mid250-2k": (250, 2000),
             "hi-mid2k-6k": (2000, 6000), "air6k+": (6000, 20000)}
    e = {k: float(np.sum(spec[(freqs >= a) & (freqs < b)] ** 2)) for k, (a, b) in bands.items()}
    tot = sum(e.values())
    corr = float(np.corrcoef(audio[0], audio[1])[0, 1])
    return {
        "lufs": round(meter.integrated_loudness(audio.T), 2),
        "peak_db": round(20 * np.log10(np.max(np.abs(audio))), 2),
        "seconds": round(audio.shape[1] / SR, 1),
        "lr_correlation": round(corr, 3),
        "band_energy_%": {k: round(100 * v / tot, 1) for k, v in e.items()},
    }
