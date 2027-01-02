"""script.py + audio -> tl.js / tl.json: scene and line times, mouth envelope (30 fps), subtitle chunks, story events."""
import json, re, wave, numpy as np
from script import SCENES
SUB = {x[0]: re.sub(r"\[.*?\]\s*", "", x[2]) for _, _, ls, _ in SCENES for x in ls if x[2]}
CH = dict(a3=["Sign that,", "and you're nine hundred THOUSAND in debt."], b2=["Because in twenty-nine days,", "the old prices come back.", "And so does every bill."], b3=["One day in,", "and you already owe fifty-five thousand."])   # numbers are never split
GAPS = json.load(open("audio/gaps.json")); t = 0.0; sc = []; lines = []
for name, lead, ls, tail in SCENES:
    s0 = t; t += lead
    for k, w, _, gap in ls:
        t += max(gap, min(.4, GAPS.get(k, 0))); f = wave.open(f"audio/{k}.wav"); a = np.frombuffer(f.readframes(f.getnframes()), np.int16) / 32768; d = len(a) / 48000
        n = int(d * 30) + 1; e = np.array([np.sqrt((a[i * 1600:(i + 1) * 1600] ** 2).mean() + 1e-12) if len(a[i * 1600:(i + 1) * 1600]) else 0 for i in range(n)])
        v = e > max(.012, e.max() * .07); cum = np.cumsum(v) / max(1, v.sum()); o = np.clip((e / np.percentile(e[v], 88)) ** .8, 0, 1) * v
        txt = SUB[k]; ph = [p.strip() for p in re.split(r"(?<=[.!?:])\s+", txt)]; ch = []
        for p in ph:
            if ch and len(ch[-1]) + len(p) < 24: ch[-1] += " " + p; continue
            ws = p.split(); cur = ""; cap = max(20, len(p) / max(1, round(len(p) / 34)) + 4)
            for x in ws:
                if cur and len(cur) + len(x) > cap: ch.append(cur); cur = x
                else: cur = (cur + " " + x).strip()
            ch.append(cur)
        ch = CH.get(k, ch); N = sum(map(len, ch)); q = 0; subs = []
        for c in ch: subs.append([round(t + int(np.searchsorted(cum, q / N)) / 30 - .03, 3), c]); q += len(c)
        subs[0][0] = round(t, 3); lines.append(dict(k=k, w=w, sc=name, a=round(t, 3), b=round(t + d, 3), e=[round(float(x), 2) for x in o], subs=subs)); t += d
    t += tail; sc.append(dict(n=name, a=round(s0, 3), b=round(t, 3)))
def at(s, k, e="a"): return next(l[e] for l in lines if l["sc"] == s and l["k"] == k)
S = {s["n"]: s for s in sc}
def mid(s, k, x): return at(s, k) + (at(s, k, "b") - at(s, k)) * x
ev = dict(bill=mid("pier", "b3", .3), rule=at("pier", "b6") - .05, letter=at("mom", "m3") - .25, gift=at("mom", "m5", "b") + .05, door=at("crowd", "g1") - .3, sold=S["street"]["a"] + .15, card=S["street"]["b"] - 2.2)
T = dict(dur=round(t, 3), scenes=sc, lines=lines, ev={k: round(v, 3) for k, v in ev.items()})
open("tl.json", "w").write(json.dumps(T)); open("tl.js", "w").write("const TL=" + json.dumps(T, ensure_ascii=False))
print("total", T["dur"]); [print(s["n"], s["a"], round(s["b"] - s["a"], 1)) for s in sc]
