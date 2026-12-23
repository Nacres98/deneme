"""Boxhead Buddy's own cheer voice: a small additive formant synth (our own sound, no samples, no TTS).

Each word is a list of vowel segments; the synth returns the wave AND a mouth track (open, width) sampled at
CTRL Hz, so the drawn mouth opens exactly as loud and as wide as the vowel being sung ("ee" wide and thin,
"oo" small and round, "ah" tall). Harmonics stop below ~3.6 kHz, so the voice is warm with no sizzle.
"""
import numpy as np

from tools.shorts import audio

SR = audio.SR
CTRL = 200   # mouth/control rate (Hz)

# vowel: formants [(Hz, bandwidth, gain)], mouth (open 0..1, width factor)
VOW = {
    "a": ([(820, 110, 1.0), (1250, 130, 0.6), (2600, 200, 0.25)], (1.0, 0.85)),
    "e": ([(520, 90, 1.0), (1900, 150, 0.55), (2650, 200, 0.25)], (0.6, 1.05)),
    "i": ([(330, 70, 1.0), (2300, 160, 0.5), (3000, 220, 0.25)], (0.35, 1.2)),
    "o": ([(520, 90, 1.0), (900, 110, 0.6), (2450, 200, 0.2)], (0.75, 0.6)),
    "u": ([(340, 70, 1.0), (800, 100, 0.45), (2300, 200, 0.15)], (0.45, 0.42)),
    "h": (None, (0.4, 0.8)),   # breathy onset, shaped like the next vowel
    "_": (None, (0.0, 0.8)),   # short gap, mouth closes
}

# word: [(vowel, seconds, f0 start, f0 end, amp start, amp end)]  f0 in units of the speaker's base pitch
WORDS = {
    "yay":    [("i", .05, 1.0, 1.08, .3, .9), ("e", .30, 1.1, 1.32, 1, 1), ("i", .14, 1.3, 1.18, .9, 0)],
    "woohoo": [("u", .16, 1.0, 1.15, .4, 1), ("u", .05, 1.15, 1.1, 1, 0), ("h", .05, 1.2, 1.2, 0, 0),
               ("o", .06, 1.25, 1.4, .6, 1), ("u", .32, 1.45, 1.25, 1, 0)],
    "wheee":  [("u", .07, .95, 1.1, .3, 1), ("i", .75, 1.1, 1.65, 1, .85), ("i", .2, 1.65, 1.5, .85, 0)],
    "yippee": [("i", .1, 1.1, 1.2, .4, 1), ("_", .05, 1.2, 1.2, 0, 0), ("i", .3, 1.35, 1.55, 1, .9), ("i", .1, 1.55, 1.45, .9, 0)],
    "hehe":   [("h", .04, 1.2, 1.2, 0, 0), ("e", .08, 1.25, 1.2, 1, .3), ("_", .05, 1.2, 1.2, 0, 0),
               ("h", .04, 1.25, 1.25, 0, 0), ("e", .08, 1.3, 1.2, 1, .3), ("_", .05, 1.2, 1.2, 0, 0),
               ("h", .04, 1.3, 1.3, 0, 0), ("e", .12, 1.35, 1.15, 1, 0)],
    "ooh":    [("u", .08, 1.1, 1.2, .3, .9), ("o", .42, 1.25, 1.0, .9, 0)],
    "wow":    [("u", .07, 1.0, 1.15, .3, 1), ("a", .26, 1.2, 1.3, 1, .9), ("u", .14, 1.25, 1.05, .8, 0)],
    "yeah":   [("i", .05, 1.05, 1.1, .3, 1), ("e", .16, 1.15, 1.3, 1, 1), ("a", .22, 1.3, 1.05, 1, 0)],
    "oof":    [("o", .06, 1.0, .95, .5, 1), ("u", .12, .95, .8, 1, 0)],
    "hmm":    [("u", .45, .9, .88, .25, .2)],   # quiet closed-mouth hum (bored)
}
_CACHE = {}


def _formant_gain(f, fm):
    return sum(g / (1 + ((f - F) / B) ** 2) for F, B, g in fm)


def cheer(word, pitch=330.0, fshift=1.12, seed=0):
    """-> (wave float32 at SR, mouth dict {'open': arr, 'wid': arr} at CTRL Hz). Cached."""
    key = (word, round(pitch), round(fshift, 3), seed)
    if key in _CACHE:
        return _CACHE[key]
    segs = WORDS[word]
    # control tracks
    f0, amp, noise, op, wd, fms = [], [], [], [], [], []
    for i, (v, dur, fa, fb, aa, ab) in enumerate(segs):
        m = max(1, int(dur * CTRL)); u = np.linspace(0, 1, m, endpoint=False)
        nxt = v
        if v in ("h", "_"):   # take formants of the next voiced vowel
            nxt = next((s[0] for s in segs[i + 1:] if s[0] not in "h_"), "a")
        fm = VOW[nxt][0]; mo = VOW[v][1] if v != "h" else (0.35, VOW[nxt][1][1])
        f0 += list(pitch * (fa + (fb - fa) * u))
        voiced = v not in ("h", "_")
        amp += list((aa + (ab - aa) * u) if voiced else np.zeros(m))
        noise += list(np.sin(np.pi * u) * 0.5 if v == "h" else np.zeros(m))
        op += list(np.full(m, mo[0])); wd += list(np.full(m, mo[1])); fms += [fm] * m
    f0, amp, noise, op, wd = (np.array(a, np.float64) for a in (f0, amp, noise, op, wd))
    k = np.hanning(9); k /= k.sum()   # ~40 ms smoothing so vowels glide into each other
    sm = lambda a: np.convolve(np.pad(a, 4, mode="edge"), k, "valid")
    amp, op, wd = sm(amp), sm(op), sm(wd)
    n = len(f0); tc = np.arange(n) / CTRL
    f0 = f0 * (1 + 0.018 * np.sin(2 * np.pi * 6.0 * tc) * np.clip(tc / 0.15, 0, 1))   # light vibrato
    # audio rate
    ns = int(n * SR / CTRL); ts = np.arange(ns) / SR
    up = lambda a: np.interp(ts, tc, a)
    f0s, amps = up(f0), up(amp)
    phase = 2 * np.pi * np.cumsum(f0s) / SR
    out = np.zeros(ns)
    kmax = int(3600 / (pitch * 0.9)) + 1
    for h in range(1, kmax + 1):   # each harmonic weighted by the (gliding) vowel formants
        g = np.zeros(n)
        for j in range(n):
            fh = h * f0[j]
            if fh < 3600:
                g[j] = _formant_gain(fh * 1.0, [(F * fshift, B * fshift, gg) for F, B, gg in fms[j]]) * min(1, (3600 - fh) / 500)
        g = sm(g) / h ** 0.7
        out += up(g) * np.sin(h * phase)
    out *= amps
    rng = np.random.default_rng(seed)
    br = audio.lowpass(audio.highpass(rng.standard_normal(ns), 700), 2200)
    out += br / (np.abs(br).max() + 1e-9) * up(noise) * np.abs(out).max() * 0.35
    out = out / (np.abs(out).max() + 1e-9) * 0.9
    tail = int(0.04 * SR); out = np.concatenate([out, np.zeros(tail)])
    fi = int(0.004 * SR); out[:fi] *= np.linspace(0, 1, fi)
    mouth = {"open": np.clip(op * amp / max(amp.max(), 1e-6) + 0.12 * (noise > 0.05), 0, 1), "wid": wd}
    _CACHE[key] = (out.astype(np.float32), mouth)
    return _CACHE[key]


def mouth_at(cheers, ai, t):
    """cheers: [[t0, word, actor, gain_db, pitch, fshift]] of a scene -> (open, width) of actor ai at time t, or None."""
    for c in cheers:
        if c[2] != ai or t < c[0]:
            continue
        _, m = cheer(c[1], *(c[4:6] if len(c) > 4 else ()))
        j = int((t - c[0]) * CTRL)
        if j < len(m["open"]):
            return float(m["open"][j]), float(m["wid"][j])
    return None
