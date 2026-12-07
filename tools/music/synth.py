"""Original sound engine: every sound is synthesized from oscillators and noise.

No samples, loops or third-party presets are used, so the output is fully our own.
All functions return float64 arrays; stereo signals have shape (2, n).
"""
import numpy as np
from scipy import signal

SR = 44100


def midi_hz(n):
    return 440.0 * 2 ** ((np.asarray(n, dtype=float) - 69) / 12)


def secs(n):
    return np.arange(n) / SR


# ---------------------------------------------------------------- oscillators
def saw(freq, n, phase0=0.0):
    """Band-limited saw (polyBLEP). freq may be scalar or per-sample array."""
    dt = np.broadcast_to(np.asarray(freq, dtype=float) / SR, (n,)).copy()
    ph = (phase0 + np.cumsum(dt)) % 1.0
    y = 2 * ph - 1
    m = ph < dt
    t = ph[m] / dt[m]
    y[m] -= t + t - t * t - 1
    m = ph > 1 - dt
    t = (ph[m] - 1) / dt[m]
    y[m] -= t * t + t + t + 1
    return y


def sine(freq, n, phase0=0.0):
    dt = np.broadcast_to(np.asarray(freq, dtype=float) / SR, (n,))
    return np.sin(2 * np.pi * (phase0 + np.cumsum(dt)))


def supersaw(freq, n, voices=7, detune=0.18, width=1.0, rng=None):
    """Detuned saw stack spread across the stereo field."""
    rng = rng or np.random.default_rng()
    out = np.zeros((2, n))
    spread = np.linspace(-1, 1, voices)
    for i, s in enumerate(spread):
        f = freq * 2 ** (s * detune * 0.5 / 12)
        v = saw(f, n, rng.random())
        pan = 0.5 + 0.5 * s * width
        out[0] += v * np.sqrt(1 - pan)
        out[1] += v * np.sqrt(pan)
    return out / np.sqrt(voices)


def noise(n, rng=None):
    rng = rng or np.random.default_rng()
    return rng.uniform(-1, 1, n)


# ---------------------------------------------------------------- envelopes
def adsr(gate, a=0.005, d=0.1, s=0.7, r=0.2):
    """Envelope for a note held `gate` seconds; total length gate + r."""
    ng, nr = int(gate * SR), int(r * SR)
    na, nd = max(1, int(a * SR)), max(1, int(d * SR))
    env = np.full(ng, s)
    att = np.linspace(0, 1, na)
    dec = 1 - (1 - s) * (1 - np.exp(-5 * np.linspace(0, 1, nd)))
    seg = np.concatenate([att, dec])[:ng]
    env[: len(seg)] = seg
    last = env[-1] if ng else 0.0
    rel = last * np.exp(-6 * np.linspace(0, 1, max(1, nr)))
    return np.concatenate([env, rel])


def expdec(n, tau):
    return np.exp(-secs(n) / tau)


# ---------------------------------------------------------------- filters
def biquad(kind, f0, q=0.707, gain_db=0.0):
    """RBJ cookbook biquad as one SOS section."""
    f0 = min(max(f0, 10.0), SR * 0.45)
    w = 2 * np.pi * f0 / SR
    cw, sw = np.cos(w), np.sin(w)
    al = sw / (2 * q)
    A = 10 ** (gain_db / 40)
    if kind == "lp":
        b = [(1 - cw) / 2, 1 - cw, (1 - cw) / 2]
        a = [1 + al, -2 * cw, 1 - al]
    elif kind == "hp":
        b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]
        a = [1 + al, -2 * cw, 1 - al]
    elif kind == "bp":
        b = [al, 0, -al]
        a = [1 + al, -2 * cw, 1 - al]
    elif kind == "peak":
        b = [1 + al * A, -2 * cw, 1 - al * A]
        a = [1 + al / A, -2 * cw, 1 - al / A]
    else:
        raise ValueError(kind)
    return np.array([[b[0] / a[0], b[1] / a[0], b[2] / a[0], 1, a[1] / a[0], a[2] / a[0]]])


def filt(x, kind, f0, q=0.707, gain_db=0.0):
    return signal.sosfilt(biquad(kind, f0, q, gain_db), x, axis=-1)


def sweep(x, kind, f_start, f_end, q=0.9, block=256):
    """Time-varying filter: cutoff moves exponentially from f_start to f_end."""
    x = np.atleast_2d(x)
    n = x.shape[-1]
    out = np.zeros_like(x)
    zi = np.zeros((x.shape[0], 1, 2))
    nb = max(1, (n + block - 1) // block)
    for i in range(nb):
        f = f_start * (f_end / f_start) ** (i / max(1, nb - 1))
        sl = slice(i * block, min(n, (i + 1) * block))
        sos = biquad(kind, f, q)
        for c in range(x.shape[0]):
            out[c, sl], zi[c] = signal.sosfilt(sos, x[c, sl], zi=zi[c])
    return out


def pan(mono, p=0.0):
    """p in [-1, 1]; constant-power pan."""
    a = (p + 1) / 2
    return np.vstack([mono * np.sqrt(1 - a), mono * np.sqrt(a)])


# ---------------------------------------------------------------- drums
def kick(length=0.5, punch=1.0, pitch=48.0):
    n = int(length * SR)
    t = secs(n)
    f = pitch + 170 * np.exp(-t * 38) * punch
    body = np.sin(2 * np.pi * np.cumsum(f) / SR)
    amp = np.minimum(1, np.exp(-(t - 0.04) * 7.5))
    click = filt(noise(n) * expdec(n, 0.003), "hp", 2500)
    y = np.tanh(1.6 * body * amp) * 0.9 + click * 0.25
    return y * np.minimum(1, (n - np.arange(n)) / 200)


def clap(rng=None):
    n = int(0.35 * SR)
    t = secs(n)
    nz = noise(n, rng)
    env = np.zeros(n)
    for off in (0.0, 0.009, 0.019):
        k = t >= off
        env[k] += np.exp(-(t[k] - off) / 0.006) * 0.7
    k = t >= 0.027
    env[k] += np.exp(-(t[k] - 0.027) / 0.09)
    y = filt(nz * env, "bp", 1400, 0.9) + filt(nz * env, "hp", 3500) * 0.3
    return y * 1.6


def hat(open_=False, rng=None):
    n = int((0.35 if open_ else 0.06) * SR)
    nz = noise(n, rng)
    # metallic part: detuned square partials
    t = secs(n)
    metal = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (317, 421, 557, 773, 917, 1127))
    y = filt(nz * 0.7 + metal * 0.05, "hp", 7500, 0.8)
    return y * expdec(n, 0.11 if open_ else 0.014)


def shaker(rng=None):
    n = int(0.08 * SR)
    t = secs(n)
    env = np.minimum(t / 0.012, 1) * np.exp(-t / 0.025)
    return filt(noise(n, rng) * env, "bp", 6500, 1.2) * 0.8


def snare(rng=None):
    n = int(0.25 * SR)
    t = secs(n)
    tone = np.sin(2 * np.pi * (185 + 60 * np.exp(-t * 40)) * t) * expdec(n, 0.05)
    nz = filt(noise(n, rng), "hp", 1500) * expdec(n, 0.07)
    return tone * 0.5 + nz * 0.8


def riser(length, rng=None):
    n = int(length * SR)
    t = np.linspace(0, 1, n)
    nz = np.vstack([noise(n, rng), noise(n, rng)])
    y = sweep(nz, "bp", 400, 9000, q=2.0) * (t ** 2.2) * 2.5
    return y


def impact(rng=None):
    n = int(2.5 * SR)
    t = secs(n)
    boom = np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-t * 6)) / SR) * expdec(n, 0.6)
    nz = filt(noise(n, rng), "lp", 3000) * expdec(n, 0.35)
    return pan(np.tanh(boom * 1.4) * 0.8 + nz * 0.4)


# ---------------------------------------------------------------- instruments
def bass(note, gate, cutoff=520.0, rng=None):
    f = midi_hz(note)
    env = adsr(gate, 0.004, 0.12, 0.75, 0.05)
    n = len(env)
    body = saw(f, n, 0.0)
    body = filt(body, "lp", cutoff, 1.1)
    sub = sine(f / 2 if note > 40 else f, n)
    return np.tanh((body * 0.8 + sub * 0.5) * env * 1.3)


def pluck(note, gate, bright=4200.0, rng=None):
    f = midi_hz(note)
    n = int((gate + 0.35) * SR)
    raw = supersaw(f, n, voices=3, detune=0.12, width=0.6, rng=rng)
    dark = filt(raw, "lp", 700)
    brt = filt(raw, "lp", bright, 1.2)
    fe = expdec(n, 0.09)
    amp = adsr(gate, 0.002, 0.25, 0.25, 0.3)[:n]
    amp = np.pad(amp, (0, n - len(amp)))
    return (dark + (brt - dark) * fe) * amp


def epiano(note, gate, vel=1.0, rng=None):
    """Two-operator FM electric piano."""
    f = float(midi_hz(note))
    n = int((gate + 0.6) * SR)
    t = secs(n)
    idx = (2.2 * np.exp(-t * 3.5) + 0.25) * vel
    mod = np.sin(2 * np.pi * f * t)
    car = np.sin(2 * np.pi * f * t + idx * mod)
    tine = np.sin(2 * np.pi * f * 14 * t) * np.exp(-t * 40) * 0.12 * vel
    rel = np.ones(n)
    g = int(gate * SR)
    rel[g:] = np.exp(-np.arange(n - g) / (0.12 * SR))
    y = (car + tine) * np.exp(-t * 1.1) * rel * vel
    det = np.sin(2 * np.pi * (f * 1.002) * t + idx * mod) * np.exp(-t * 1.1) * rel * vel
    return np.vstack([y * 0.6 + det * 0.4, y * 0.4 + det * 0.6])


def pad(notes, gate, cutoff=2400.0, rng=None):
    env = adsr(gate, 0.6, 0.5, 0.85, 1.2)
    n = len(env)
    out = np.zeros((2, n))
    for nt in notes:
        out += supersaw(midi_hz(nt), n, voices=5, detune=0.22, rng=rng)
    out = filt(out, "lp", cutoff, 0.8)
    return out * env / np.sqrt(len(notes))


def lead(note, gate, rng=None):
    f = midi_hz(note)
    env = adsr(gate, 0.01, 0.2, 0.6, 0.25)
    n = len(env)
    out = supersaw(f, n, voices=7, detune=0.2, rng=rng) + pan(saw(f * 2, n) * 0.25)
    return filt(out, "lp", 5000, 0.9) * env


# ---------------------------------------------------------------- organic / afro-house kit
def conga(pitch=220.0, slap=False, rng=None):
    n = int(0.4 * SR)
    t = secs(n)
    f = pitch * (1 + 0.25 * np.exp(-t * 60))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * expdec(n, 0.12 if not slap else 0.05)
    skin = filt(noise(n, rng), "bp", 1800 if slap else 900, 1.5) * expdec(n, 0.012 if not slap else 0.02)
    return np.tanh(body * 1.2 + skin * (0.9 if slap else 0.4))


def rim(rng=None):
    n = int(0.08 * SR)
    t = secs(n)
    tone = np.sin(2 * np.pi * 1700 * t) * expdec(n, 0.008) + np.sin(2 * np.pi * 820 * t) * expdec(n, 0.012)
    return (tone + filt(noise(n, rng), "bp", 3000, 2) * expdec(n, 0.006) * 0.6) * 0.8


def soft_kick():
    return kick(length=0.4, punch=0.7, pitch=50.0) * 0.95


def round_bass(note, gate, rng=None):
    f = midi_hz(note)
    env = adsr(gate, 0.008, 0.2, 0.8, 0.08)
    n = len(env)
    y = sine(f, n) + 0.25 * sine(2 * f, n) + 0.08 * filt(saw(f, n), "lp", 400)
    return np.tanh(y * env * 1.4) * 0.8


def marimba(note, gate=0.3, vel=1.0, rng=None):
    """FM mallet: modulator at 4x carrier, fast decaying index."""
    f = float(midi_hz(note))
    n = int((gate + 0.8) * SR)
    t = secs(n)
    idx = 3.0 * np.exp(-t * 30) * vel
    y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * 4 * f * t))
    y += 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)
    return y * np.exp(-t * 4.5) * vel
