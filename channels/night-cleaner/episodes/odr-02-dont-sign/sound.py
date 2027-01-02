"""Stereo mix: dialogue with a small room, effects on story events, beds and quiet score ducked under speech. python3 sound.py <out.wav>"""
import json, subprocess, sys, numpy as np
from pathlib import Path
from scipy.signal import butter, sosfilt, fftconvolve
H = Path(__file__).resolve().parent; TL = json.loads((H / "tl.json").read_text()); ev = TL["ev"]; SR = 48000; N = int(TL["dur"] * SR); rng = np.random.RandomState(3)
S = {s["n"]: s for s in TL["scenes"]}; L = {(l["sc"], l["k"]): l for l in TL["lines"]}; bus = {k: np.zeros((N + SR * 3, 2)) for k in ("dlg", "fx", "amb", "mus")}
def load(p):
    if not p.exists(): p = H.parent / "odr-01-keep-the-change" / p.relative_to(H)
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def filt(a, lo, hi): return sosfilt(butter(2, hi, "low", fs=SR, output="sos"), sosfilt(butter(2, lo, "high", fs=SR, output="sos"), a, axis=0), axis=0)
def rms(a): m = np.abs(a).max(1); q = a[m > m.max() * .06]; return np.sqrt((q ** 2).mean()) + 1e-9
def fade(a, i, o): a = a.copy(); n = min(len(a), int(i * SR)); a[:n] *= np.linspace(0, 1, n)[:, None]; n = min(len(a), int(o * SR)); a[-n:] *= np.linspace(1, 0, n)[:, None]; return a
def add(b, a, t, pan=0): s = max(0, int(t * SR)); a = a[:len(bus[b]) - s] * np.array([1 - max(0, pan) * .5, 1 + min(0, pan) * .5]); bus[b][s:s + len(a)] += a
def room(x, sec, g): n = int(sec * SR); w = filt(rng.normal(0, 1, (n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None], 250, 4000); w /= np.sqrt((w ** 2).sum(0)); wet = fftconvolve(x, w, axes=0) * g; return np.vstack([x, np.zeros((len(wet) - len(x), 2))]) + wet
RM = dict(dock=(.3, .04), pier=(.3, .04), crowd=(.4, .08), hook=(.9, .12), deal=(.9, .12), store=(.5, .1), hall=(1.3, .2), street=(.3, .04), diner=(.6, .1), work=(1.2, .16), mom=(.4, .08), vera=(.5, .06)); PAN = dict(gail=-.18, hale=.16, eli=.05, chase=-.16, dev=-.14, grant=-.16, boss=-.16, ruth=-.14, tess=-.14, vera=.18)
sc_ = {}
for l in TL["lines"]: l["x"] = filt(load(H / "audio" / f"{l['k']}.wav"), 65, 19000); sc_.setdefault(l["sc"], []).append(20 * np.log10(rms(l["x"])))
for l in TL["lines"]:   # acted loudness is kept: a whisper stays softer, a shout stays louder; no squashing
    r = 20 * np.log10(rms(l["x"])); tgt = -21 + np.clip(.45 * (r - np.mean(sc_[l["sc"]])), -3.5, 3); x = fade(l["x"] * 10 ** ((tgt - r) / 20), .004, .02)
    sec, g = RM[l["sc"]]; add("dlg", room(x, sec, g * .45), l["a"], (-.05 if l["w"] == "eli" and l["sc"] == "street" else PAN[l["w"]]))
HI = dict(stamp=2500, page=3500, steps=3000, pop=4000, sit=3500, pen2=2800, boom=400, flick=2200, tick=3000, chime=4000, heels=3000, till=3500, coins=3800, bill=3000, whoosh=3000, cheer=4000, door=4500, beep=4000, gasp=4500, pen=3000)   # quiet recordings are raised a lot: cut their hiss
def fx(k, t, db, o=.15, hi=7000, a=0, b=None, pan=0, bs="fx"):
    x = filt(load(H / f"audio/gen/{k}.wav"), 45, min(hi, HI.get(k, 9999)))[int(a * SR):None if b is None else int(b * SR)]; x = x * 10 ** (db / 20) / rms(x); x = np.tanh(x / .2) * .2; add(bs, fade(x, .01, o), t, pan)
def lay(k, t0, t1, db, hi, bs, i=.5, o=.5, lo=70):
    a = filt(load(H / f"audio/gen/{k}.wav"), lo, hi); a = a[int(.1 * SR):-int(.15 * SR)]; n = int((t1 - t0) * SR); c = int(.5 * SR); x = a
    while len(x) < n: x = np.vstack([x[:-c], x[-c:] * np.linspace(1, 0, c)[:, None] + a[:c] * np.linspace(0, 1, c)[:, None], a[c:]])
    add(bs, fade(x[:n] * 10 ** (db / 20) / rms(x), i, o), t0)
A = lambda s, k: L[s, k]["a"]; B = lambda s, k: L[s, k]["b"]; s0 = lambda n: S[n]["a"]
fx("whoosh", s0("dock") - .1, -32); fx("gasp", A("dock", "a2") + .55, -31); fx("bill", A("dock", "a2") - .1, -27); fx("page", B("dock", "a2") + .1, -27, hi=5000); fx("boom", A("dock", "a3") + .1, -22, .5); fx("boom", A("dock", "a3") + 2.6, -24, .5)
fx("whoosh", s0("title") - .05, -23); fx("door", s0("title") + .2, -25); fx("chime", s0("title") + .3, -24, .8)
mb = A("pier", "b2") + (B("pier", "b2") - A("pier", "b2")) * .5; fx("pop", mb, -26); fx("tick", mb + .05, -27, .4, b=1.9); fx("whoosh", ev["bill"] - .05, -28); [fx("pop", ev["bill"] + .47 + i * .22, -28) for i in range(4)]; fx("stamp", ev["bill"] + 1.38, -21); fx("gasp", A("pier", "b4") - .1, -33)
fx("whoosh", ev["rule"] - .05, -28); fx("boom", ev["rule"] + .1, -24, .5); g6 = A("pier", "b6") + (B("pier", "b6") - A("pier", "b6")) * .48; fx("whoosh", g6 - .05, -28); fx("chime", g6 + .15, -28, .8)
fx("page", ev["letter"] - .05, -26, hi=5000); fx("stamp", ev["letter"] + .36, -23); fx("bill", ev["gift"] - .15, -27); fx("chime", ev["gift"] + .7, -30, .8)
fx("pound", s0("crowd") + .02, -22, .15, 5000, b=.75); fx("door", ev["door"] - .05, -28); fx("cheer", ev["door"] + .05, -31, .8, 3000); fx("steps", A("crowd", "g2") - .3, -30); fx("sit", B("crowd", "g4") - .1, -33)
[fx("stamp", ev["sold"] + i * .17 + .06, -23 + (i == 5) * 2, pan=(i - 2.5) * .12) for i in range(6)]; fx("heels", s0("street") + .95, -30, .3, 4000, b=.9, pan=.4)
fx("boom", A("street", "h3") + .1, -25, .5); fx("gasp", A("street", "h4") - .3, -36, b=.4); fx("boom", A("street", "h5") + (B("street", "h5") - A("street", "h5")) * .45, -22, .5); fx("boom", ev["card"], -19, .6); fx("till", ev["card"] + .8, -28, .4); fx("boom", ev["card"] + .9, -22, .6)
for s in ("dock", "pier"): lay("harbor", s0(s), S[s]["b"], -39, 3000, "amb")
lay("dinerb", s0("crowd"), S["crowd"]["b"], -44, 2000, "amb"); lay("city", s0("street"), TL["dur"], -43, 1200, "amb")
lay("m_play", 0, A("dock", "a3") - .05, -30, 6000, "mus", .1, .08); lay("m_play", s0("pier"), A("pier", "b2"), -30, 6000, "mus", .2, .4); lay("m_dark", A("pier", "b2"), ev["rule"], -35, 1300, "mus", .6, .5, 40); lay("m_warm", g6, S["mom"]["b"] + .2, -29, 6000, "mus", .6, .5)
lay("m_play", ev["door"], B("crowd", "g4") + .3, -29, 6000, "mus", .05, .2); lay("m_dark", s0("street") + .2, TL["dur"], -33, 1300, "mus", .6, .3, 40)
e = np.abs(bus["dlg"]).max(1); st = 480; e = e[:len(e) // st * st].reshape(-1, st).max(1); g = np.zeros(len(e)); v = 0
for i, x in enumerate(e): tg = 1.0 if x > .02 else 0.0; v += (tg - v) * (.35 if tg > v else .035); g[i] = v
d = np.interp(np.arange(N + SR * 3), np.arange(len(g)) * st, g)[:, None]; bus["mus"] *= 10 ** ((-1 - 5 * d) / 20); bus["amb"] *= 10 ** (-3 * d / 20); bus["fx"] *= 10 ** ((-2.5 - 3.5 * d) / 20)
for k, b in bus.items(): print(k, round(20 * np.log10(rms(b[:N])), 1), round(20 * np.log10(np.abs(b).max()), 1))
m = fade(sum(bus.values())[:N], .003, .12)   # only a gentle compressor and a fixed gain, so the acting keeps its dynamics
def out(g, p): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"acompressor=threshold=-16dB:ratio=1.6:attack=20:release=250,volume={g}dB,alimiter=limit=0.84:attack=5:release=80:level=false", p], input=m.tobytes(), check=True)
def lufs(p): r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(r.rsplit("I:", 1)[1].split()[0])
g = 0.0
for _ in range(3): out(g, sys.argv[1]); g += -14.5 - lufs(sys.argv[1])
print("gain", round(g, 1), "LUFS", lufs(sys.argv[1]))
