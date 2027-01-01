"""Stereo mix: dialogue with a small room, effects on story events, beds and quiet score ducked under speech. python3 sound.py <out.wav>"""
import json, subprocess, sys, numpy as np
from pathlib import Path
from scipy.signal import butter, sosfilt, fftconvolve
H = Path(__file__).resolve().parent; TL = json.loads((H / "tl.json").read_text()); ev = TL["ev"]; SR = 48000; N = int(TL["dur"] * SR); rng = np.random.RandomState(3)
S = {s["n"]: s for s in TL["scenes"]}; L = {(l["sc"], l["k"]): l for l in TL["lines"]}; bus = {k: np.zeros((N + SR * 3, 2)) for k in ("dlg", "fx", "amb", "mus")}
def load(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def filt(a, lo, hi): return sosfilt(butter(2, hi, "low", fs=SR, output="sos"), sosfilt(butter(2, lo, "high", fs=SR, output="sos"), a, axis=0), axis=0)
def rms(a): m = np.abs(a).max(1); q = a[m > m.max() * .06]; return np.sqrt((q ** 2).mean()) + 1e-9
def fade(a, i, o): a = a.copy(); n = min(len(a), int(i * SR)); a[:n] *= np.linspace(0, 1, n)[:, None]; n = min(len(a), int(o * SR)); a[-n:] *= np.linspace(1, 0, n)[:, None]; return a
def add(b, a, t, pan=0): s = max(0, int(t * SR)); a = a[:len(bus[b]) - s] * np.array([1 - max(0, pan) * .5, 1 + min(0, pan) * .5]); bus[b][s:s + len(a)] += a
def room(x, sec, g): n = int(sec * SR); w = filt(rng.normal(0, 1, (n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None], 250, 4000); w /= np.sqrt((w ** 2).sum(0)); wet = fftconvolve(x, w, axes=0) * g; return np.vstack([x, np.zeros((len(wet) - len(x), 2))]) + wet
RM = dict(hook=(.9, .12), deal=(.9, .12), store=(.5, .1), hall=(1.3, .2), street=(.3, .04), diner=(.6, .1), work=(1.2, .16), mom=(.4, .08), vera=(.5, .06)); PAN = dict(eli=.16, chase=-.16, dev=-.14, grant=-.16, boss=-.16, ruth=-.14, tess=-.14, vera=.18)
sc_ = {}
for l in TL["lines"]: l["x"] = filt(load(H / "audio" / f"{l['k']}.wav"), 65, 19000); sc_.setdefault(l["sc"], []).append(20 * np.log10(rms(l["x"])))
for l in TL["lines"]:   # acted loudness is kept: a whisper stays softer, a shout stays louder; no squashing
    r = 20 * np.log10(rms(l["x"])); tgt = -21 + np.clip(.45 * (r - np.mean(sc_[l["sc"]])), -3.5, 3); x = fade(l["x"] * 10 ** ((tgt - r) / 20), .004, .02)
    sec, g = RM[l["sc"]]; add("dlg", room(x, sec, g * .45), l["a"], (-.05 if l["w"] == "eli" and l["sc"] == "vera" else PAN[l["w"]]))
HI = dict(steps=3000, pop=4000, sit=3500, pen2=2800, boom=400, flick=2200, tick=3000, chime=4000, heels=3000, till=3500, coins=3800, bill=3000, whoosh=3000, cheer=4000, door=4500, beep=4000, gasp=4500, pen=3000)   # quiet recordings are raised a lot: cut their hiss
def fx(k, t, db, o=.15, hi=7000, a=0, b=None, pan=0, bs="fx"):
    x = filt(load(H / f"audio/gen/{k}.wav"), 45, min(hi, HI.get(k, 9999)))[int(a * SR):None if b is None else int(b * SR)]; x = x * 10 ** (db / 20) / rms(x); x = np.tanh(x / .2) * .2; add(bs, fade(x, .01, o), t, pan)
def lay(k, t0, t1, db, hi, bs, i=.5, o=.5, lo=70):
    a = filt(load(H / f"audio/gen/{k}.wav"), lo, hi); a = a[int(.1 * SR):-int(.15 * SR)]; n = int((t1 - t0) * SR); c = int(.5 * SR); x = a
    while len(x) < n: x = np.vstack([x[:-c], x[-c:] * np.linspace(1, 0, c)[:, None] + a[:c] * np.linspace(0, 1, c)[:, None], a[c:]])
    add(bs, fade(x[:n] * 10 ** (db / 20) / rms(x), i, o), t0)
A = lambda s, k: L[s, k]["a"]; B = lambda s, k: L[s, k]["b"]; s0 = lambda n: S[n]["a"]
fx("bill", A("hook", "h2") - .1, -25); fx("gasp", B("hook", "h2") + .02, -27); fx("boom", B("hook", "h2") + .02, -21, .5)
fx("whoosh", s0("title") - .05, -22); fx("door", s0("title") + .5, -24); fx("chime", s0("title") + .6, -23, .8)
fx("whoosh", s0("store") - .1, -29); fx("flick", ev["flip"], -24); fx("tick", ev["flip"] + .05, -25, .4); fx("boom", ev["flip"] + .95, -21, .5); fx("gasp", A("store", "s6") - .25, -36, b=.5); fx("bill", A("store", "s5") + 1.0, -28); fx("bill", ev["pay1"], -28); fx("till", ev["pay1"] + .2, -25, .4)
fx("pound", s0("hall") + .05, -21, .2, 5000, pan=.2); fx("door", ev["door"] - .1, -28, pan=.3); fx("bill", ev["pay2"] - .6, -27); fx("till", ev["pay2"] + .1, -25, .4)
fx("whoosh", s0("street") - .1, -30); fx("boom", A("street", "t1") - .1, -24, .5); fx("coins", ev["pay3"] - .4, -25); fx("till", ev["pay3"] + .1, -26, .4); fx("cheer", ev["pay3"], -25, .6)
fx("boxd", B("work", "w4") - .85, -22); fx("pen", s0("mom") + .08, -26, .1, 5000)
fx("bill", A("deal", "h2") - .1, -25); fx("beep", ev["fake"], -24, .1); fx("till", ev["pay4"] + .15, -26, .4); fx("gasp", A("deal", "c4") - .3, -28); fx("coins", B("deal", "c6") + .35, -28)
fx("heels", s0("vera") - .05, -27, .4, 5000, b=1.6, pan=.4); fx("boom", A("vera", "v2") - .5, -22, .5); fx("boom", B("vera", "v5") - 1.3, -23, .5); fx("boom", ev["card"], -19, .6); fx("till", ev["card"] + .8, -28, .4); fx("boom", ev["card"] + .9, -22, .6)
fx("steps", s0("street") - .05, -27); fx("pop", ev["flip"] + .9, -24); fx("pop", ev["flip"] + 1.0, -27, pan=-.3); fx("sit", A("hall", "g7") - .55, -27); fx("pop", B("street", "t1") + .33, -28); fx("gasp", A("diner", "d2") - .25, -31); fx("steps", B("work", "w4") + .05, -28, pan=.3)
fx("steps", s0("deal") + .05, -28, pan=.3); fx("pen2", s0("vera") + .1, -34); fx("whoosh", s0("diner") - .12, -31); fx("whoosh", s0("work") - .12, -31); fx("whoosh", s0("deal") - .12, -30); fx("boxd", B("store", "s3") + .1, -27, hi=2500); fx("pop", A("deal", "c5") - .3, -28)
lay("hum", s0("store"), S["store"]["b"], -43, 1500, "amb"); lay("city", s0("street"), S["street"]["b"], -38, 5000, "amb"); lay("dinerb", s0("diner"), S["diner"]["b"], -37, 4000, "amb"); lay("hmm", s0("work"), S["work"]["b"], -41, 1800, "amb"); lay("city", s0("vera"), TL["dur"], -43, 1200, "amb")
for s, d in (("diner", -43), ("work", -41), ("mom", -39)): lay("rain", s0(s) - .2, S[s]["b"] + .2, d, 1800, "amb")
lay("m_play", s0("store") + .3, ev["flip"], -30, 6000, "mus", o=.15); lay("m_play", A("store", "s5"), S["hall"]["b"], -30, 6000, "mus"); lay("m_play", s0("street"), S["work"]["b"] - .1, -29, 6000, "mus")
lay("m_warm", s0("mom"), S["mom"]["b"] + .3, -28, 6000, "mus", .8, .8); lay("m_play", s0("deal") + .2, A("deal", "c3"), -30, 6000, "mus", o=.3); lay("m_play", A("deal", "c5") - .2, s0("vera") + .2, -29, 6000, "mus", .2, .6); lay("m_dark", s0("vera") + .3, TL["dur"], -33, 1300, "mus", 1, .3, 40)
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
