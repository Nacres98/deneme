#!/usr/bin/env python3
"""Wordless skit Shorts (Boxhead Buddy): skit.json -> build/short.mp4, cover.jpg.

    python3 -m tools.skit.render channels/boxhead-buddy/shorts/<id> [--still]

skit.json: {"title", "music": {"on" (default false), "db"}, "scenes": [{"dur": s, "set": "kitchen|room|outside", "table": y|null,
  "cam": [{"t": 0, "zoom": 1, "x": .5, "y": .5}, {"t": 1.2, "zoom": 1.2, ...}],
  "ticks": [["$1","$100","$1K","$1M"], 0] | "caption": "text",
  "actors": [{"kind": "buddy|frog", "x", "base", "s", <param>..., "keys": [{"t": s, "dur": s, <param>: v}]}],
  "items": [{"kind": "cone|scoop|splat|price|bag|chip", "x", "y", "s", ..., "attach": [actor_i, "hand_r"], "keys": [...] }],
  "emotes": [{"kind": "sweat|anger|sparkle|!|?", "x", "y", "t0", "t1"}],
  "sfx": [[t, "pop|whoosh|impact|coin|chime|plop|burp|ding", gain_db]],
  "say": [[t, "One dollar."]]}]}   announcer lines (channel.json "voice", ElevenLabs; cached per text in audio/say/)
Numeric params ease between keys; any other value (expr, hold) switches at the key's t. "on": actor attached to item."""
import argparse, json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from tools.shorts import audio  # noqa: E402
from tools.explainer import render as _r  # noqa: E402  (registers extra SFX: swish, coin, chime...)
from tools.explainer import music  # noqa: E402
from tools.skit import draw  # noqa: E402
from tools.skit import cheer  # noqa: E402

W, H = 1080, 1920


def _plop():
    t = np.linspace(0, 0.16, int(audio.SR * 0.16), False)
    f = 420 * np.exp(-t * 14)
    return (np.sin(2 * np.pi * np.cumsum(f) / audio.SR) * np.exp(-t * 22)).astype(np.float32) * 0.9


def _burp():
    n = int(audio.SR * 0.45); t = np.arange(n) / audio.SR
    f = 95 - 30 * t
    x = np.sin(2 * np.pi * np.cumsum(f) / audio.SR) * (1 + 0.6 * np.sin(2 * np.pi * 23 * t))
    x = np.tanh(x * 2.5) * np.minimum(1, t * 30) * np.exp(-t * 3)
    return (x * 0.7).astype(np.float32)


def _ding():
    t = np.linspace(0, 0.8, int(audio.SR * 0.8), False)
    return ((np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 5) * 0.5).astype(np.float32)


def _noise(n, seed=1):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _chomp():   # bite: click + short low noise thump
    n = int(audio.SR * 0.16); t = np.arange(n) / audio.SR
    x = _band(_noise(n, 2), 150, 1600) * np.exp(-t * 30) * 2.2 + np.sin(2 * np.pi * 140 * t) * np.exp(-t * 40)
    return (x * 0.8).astype(np.float32)


def _band(x, lo, hi, order=3):
    """Steeper band-limit (cascaded one-pole filters): keeps SFX clear but calm, no piercing highs."""
    for _ in range(order):
        x = audio.lowpass(audio.highpass(x, lo), hi)
    return x


def _crunch():  # soft crisp bite: warm band-limited crackle + low thump (no harsh highs)
    n = int(audio.SR * 0.28); t = np.arange(n) / audio.SR
    x = _band(_noise(n, 3), 250, 1600)
    gate = (np.random.default_rng(4).random(n) > 0.993).astype(np.float32)
    gate = np.clip(np.convolve(gate, np.hanning(int(audio.SR * 0.012)), "same"), 0, 1)
    thump = np.sin(2 * np.pi * 120 * t) * np.exp(-t * 35)
    return ((x * (0.25 + gate) * np.exp(-t * 9) + thump * 0.6) * 0.8).astype(np.float32)


def _munch():   # three quick chews
    c = _chomp(); g = np.zeros(int(audio.SR * 0.2), np.float32)
    return np.concatenate([c, g[:len(g) // 2], c * 0.8, g[:len(g) // 2], c * 0.7])


def _slurp():
    n = int(audio.SR * 0.5); t = np.arange(n) / audio.SR
    x = audio.lowpass(_noise(n, 5), 2500) * (np.sin(2 * np.pi * (300 + 900 * t) * t) * 0.5 + 0.5)
    return (x * np.sin(np.pi * t / t[-1]) * 1.2).astype(np.float32)


def _gulp():
    n = int(audio.SR * 0.25); t = np.arange(n) / audio.SR; f = 260 - 600 * t
    return (np.sin(2 * np.pi * np.cumsum(f) / audio.SR) * np.exp(-t * 10) * 0.9).astype(np.float32)


def _clank():   # metal: inharmonic partials
    n = int(audio.SR * 0.9); t = np.arange(n) / audio.SR
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in [(523, 4), (1187, 6), (1931, 8), (2873, 11), (4101, 14)])
    return (x * 0.3 + _noise(n, 6) * np.exp(-t * 60) * 0.5).astype(np.float32)


def _brrr():    # teeth chatter / shiver
    n = int(audio.SR * 0.9); t = np.arange(n) / audio.SR
    x = audio.lowpass(_noise(n, 7), 1200) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 24 * t))) * np.sin(np.pi * t / t[-1])
    return (x * 1.3).astype(np.float32)


def _wahwah():  # sad trombone: four falling notes
    out = []
    for f, d in [(392, 0.32), (370, 0.32), (349, 0.32), (330, 0.9)]:
        n = int(audio.SR * d); t = np.arange(n) / audio.SR
        vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * t) if d > 0.5 else 0)
        ph = 2 * np.pi * np.cumsum(f * vib) / audio.SR
        x = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.minimum(1, t * 40) * np.minimum(1, (t[-1] - t) * 15 + 0.01)
        out.append(x)
    return (audio.lowpass(np.concatenate(out).astype(np.float32), 2200) * 0.45).astype(np.float32)


def _rip():     # bag tearing: crackly noise burst
    n = int(audio.SR * 0.35); t = np.arange(n) / audio.SR
    g = np.clip(np.convolve((np.random.default_rng(8).random(n) > 0.96).astype(np.float32), np.ones(60), "same"), 0, 1)
    g = np.convolve(g, np.hanning(400) / 200, "same")   # rounded grains: no clicks
    return (_band(_noise(n, 9), 400, 1800) * (0.3 + g) * np.minimum(1, t * 60) * np.exp(-t * 6)).astype(np.float32)


def _hiss():    # air escaping a bag
    n = int(audio.SR * 1.1); t = np.arange(n) / audio.SR
    x = _band(_noise(n, 10), 300, 1500) * np.minimum(1, t * 20) * np.exp(-t * 2.2)
    return (x * (1 + 0.3 * np.sin(2 * np.pi * 9 * t))).astype(np.float32)


def _rattle():  # shaking a bag: a few soft rustles
    out = np.zeros(int(audio.SR * 0.8), np.float32); c = _band(_noise(int(audio.SR * 0.07), 11), 300, 1500)
    c = c * np.exp(-np.arange(len(c)) / audio.SR * 40)
    for i in range(5):
        j = int(i * audio.SR * 0.15); out[j:j + len(c)] += c * (1 - i * 0.12)
    return out


def _step():    # soft footstep: low muffled tap
    n = int(audio.SR * 0.12); t = np.arange(n) / audio.SR
    return (_band(_noise(n, 12), 60, 700) * np.exp(-t * 45) * 1.5 + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 50) * 0.5).astype(np.float32)


def _clunk():   # can landing in the machine tray: soft low metallic thud
    n = int(audio.SR * 0.3); t = np.arange(n) / audio.SR
    x = np.sin(2 * np.pi * 150 * t) * np.exp(-t * 25) + 0.5 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 30)
    return (x + _band(_noise(n, 13), 200, 1500) * np.exp(-t * 40) * 0.8).astype(np.float32)


def _dig():     # toy shovel into sand: soft gritty scrape
    n = int(audio.SR * 0.3); t = np.arange(n) / audio.SR
    g = np.clip(np.convolve((np.random.default_rng(14).random(n) > 0.97).astype(np.float32), np.ones(40), "same"), 0, 1)
    g = np.convolve(g, np.hanning(400) / 200, "same")
    return (_band(_noise(n, 15), 200, 1300) * (0.4 + g) * np.minimum(1, t * 40) * np.exp(-t * 9)).astype(np.float32)


def _splash():  # water splash: band noise burst + low plop
    n = int(audio.SR * 0.7); t = np.arange(n) / audio.SR
    x = _band(_noise(n, 16), 150, 1600) * np.minimum(1, t * 40) * np.exp(-t * 6)
    return (x + np.sin(2 * np.pi * np.cumsum(180 * np.exp(-t * 6)) / audio.SR) * np.exp(-t * 14) * 0.7).astype(np.float32)


def _waves():   # sea swell bed
    n = int(audio.SR * 2.2); t = np.arange(n) / audio.SR
    return (_band(_noise(n, 17), 80, 900) * (0.5 + 0.5 * np.sin(np.pi * t / t[-1])) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.9 * t))).astype(np.float32)


def _engine():  # sports car pulling up: rising low saw, band-limited
    n = int(audio.SR * 2.0); t = np.arange(n) / audio.SR; f = 70 + 60 * t / t[-1] + 6 * np.sin(2 * np.pi * 7 * t)
    ph = np.cumsum(f) / audio.SR; x = 2 * (ph % 1) - 1
    return (_band(x + 0.3 * _noise(n, 18), 50, 1400) * np.minimum(1, t * 6) * np.minimum(1, (t[-1] - t) * 8 + 0.05)).astype(np.float32)


def _toyvroom():  # kid's mouth "vroom" on a toy car: soft wobbling hum
    n = int(audio.SR * 1.2); t = np.arange(n) / audio.SR; f = 150 + 40 * np.sin(2 * np.pi * 1.2 * t)
    ph = 2 * np.pi * np.cumsum(f) / audio.SR
    x = (np.sin(ph) + 0.4 * np.sin(2 * ph)) * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 18 * t))) * np.sin(np.pi * t / t[-1])
    return audio.lowpass(x.astype(np.float32), 1500)


def _siren():   # distant two-tone siren, soft
    n = int(audio.SR * 2.0); t = np.arange(n) / audio.SR; f = np.where((t % 0.5) < 0.25, 640, 820)
    x = np.sin(2 * np.pi * np.cumsum(f) / audio.SR) * np.minimum(1, t * 4)
    return _band(x.astype(np.float32), 300, 1800)


def _roar():    # T-rex roar: low growl, no harsh top
    n = int(audio.SR * 1.4); t = np.arange(n) / audio.SR
    f = 75 + 25 * np.sin(np.pi * t / t[-1]); ph = np.cumsum(f) / audio.SR; saw = 2 * (ph % 1) - 1
    x = (saw * 0.8 + _band(_noise(n, 19), 120, 1200) * 1.4) * (1 + 0.5 * np.sin(2 * np.pi * 28 * t))
    return (_band(x, 40, 1600) * np.minimum(1, t * 10) * np.exp(-t * 1.2)).astype(np.float32)


def _thud():    # giant footstep
    n = int(audio.SR * 0.5); t = np.arange(n) / audio.SR
    return (np.sin(2 * np.pi * 48 * t) * np.exp(-t * 9) + audio.lowpass(_noise(n, 20), 300) * np.exp(-t * 20) * 0.8).astype(np.float32)


def _poof():    # snowball hit: soft low "pff" of packed snow
    n = int(audio.SR * 0.35); t = np.arange(n) / audio.SR
    return (_band(_noise(n, 21), 150, 1100) * np.minimum(1, t * 120) * np.exp(-t * 16) + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 30) * 0.5).astype(np.float32)


def _slide():   # sled runners on snow: soft low hiss that swells and fades
    n = int(audio.SR * 1.6); t = np.arange(n) / audio.SR
    return (_band(_noise(n, 22), 120, 900) * np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** 0.6 * (0.8 + 0.2 * np.sin(2 * np.pi * 3 * t))).astype(np.float32)


def _pack():    # hands packing snow: two muffled squeezes
    n = int(audio.SR * 0.4); t = np.arange(n) / audio.SR
    e = np.exp(-((t - 0.06) / 0.035) ** 2) + np.exp(-((t - 0.24) / 0.035) ** 2)
    return (_band(_noise(n, 23), 200, 1000) * e).astype(np.float32)


def _tap():     # finger tap on a phone screen
    n = int(audio.SR * 0.06); t = np.arange(n) / audio.SR
    return (np.sin(2 * np.pi * 900 * t) * np.exp(-t * 120) + _band(_noise(n, 24), 400, 1500) * np.exp(-t * 150) * 0.4).astype(np.float32)


def _fade(x, a=0.004, b=0.03):
    """Short fade-in / fade-out on every SFX so no sound starts or stops with a click."""
    x = np.array(x, np.float32); na, nb = min(len(x) // 4, int(a * audio.SR)), min(len(x) // 3, int(b * audio.SR))
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x


def _norm(f):
    return lambda: (lambda x: _fade(x / (np.abs(x).max() + 1e-9) * 0.9))(f())


for _f in ("_chomp", "_crunch", "_slurp", "_clank", "_brrr", "_rip", "_hiss", "_rattle", "_step", "_clunk",
           "_dig", "_splash", "_waves", "_engine", "_toyvroom", "_siren", "_roar", "_thud", "_poof", "_slide", "_pack", "_tap"):
    globals()[_f] = _norm(globals()[_f])
_munch = _norm(_munch)
_soft = lambda name: (lambda: _norm(lambda: _band(audio.SFX[name](), 100, 1700))())
audio.SFX.update({"soft_whoosh": _soft("whoosh"), "soft_swish": _soft("swish")})
audio.SFX.update({"plop": _plop, "burp": _burp, "ding": _ding, "chomp": _chomp, "crunch": _crunch, "munch": _munch,
                  "slurp": _slurp, "gulp": _gulp, "rip": _rip, "hiss": _hiss, "rattle": _rattle, "step": _step, "clunk": _clunk, "clank": _clank, "brrr": _brrr, "wahwah": _wahwah,
                  "dig": _dig, "splash": _splash, "waves": _waves, "engine": _engine, "toyvroom": _toyvroom, "siren": _siren, "roar": _roar, "thud": _thud,
                  "poof": _poof, "slide": _slide, "pack": _pack, "tap": _tap})
for _k in ("pop", "impact", "plop", "burp", "ding", "gulp", "wahwah"):   # same click-free edges for the rest
    audio.SFX[_k] = (lambda f: (lambda: _fade(f())))(audio.SFX[_k])


def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def state(base, keys, t):
    """Apply keyframes up to time t: numbers ease over 'dur' from their previous value, others switch."""
    st = dict(base)
    for k in sorted(keys or [], key=lambda k: k["t"]):
        if t < k["t"]:
            break
        u = ((min(1, max(0, (t - k["t"]) / k["dur"])) if k.get("lin") else ease((t - k["t"]) / k["dur"])) if k.get("dur") else 1.0)
        for p, v in k.items():
            if p in ("t", "dur", "lin"):
                continue
            if isinstance(v, (int, float)) and isinstance(st.get(p), (int, float)) and not isinstance(v, bool):
                st[p] = st[p] + (v - st[p]) * u
            elif isinstance(v, list) and isinstance(st.get(p), list) and all(isinstance(a, (int, float)) for a in v + st[p]):
                st[p] = [a + (b - a) * u for a, b in zip(st[p], v)]
            else:
                st[p] = v
    return st


def cam_at(cam, t):
    if not cam:
        return 1.0, 0.5, 0.5
    st = state({"zoom": cam[0].get("zoom", 1), "x": cam[0].get("x", .5), "y": cam[0].get("y", .5)},
               [dict(k, dur=k.get("dur", 0.4)) for k in cam[1:]], t)
    return st["zoom"], st["x"], st["y"]


def says(scenes):
    t0 = 0.0
    for sc in scenes:
        for t, txt in sc.get("say", []):
            yield t0 + t, txt
        t0 += sc["dur"]


def announce(proj, lines, total):
    """ElevenLabs announcer lines, cached by text + voice in <proj>/audio/say/; returns the voice track."""
    import hashlib
    from tools.shorts.voice import tts_elevenlabs
    vc = json.loads((proj.parents[1] / "channel.json").read_text())["voice"]
    d = proj / "audio" / "say"; d.mkdir(parents=True, exist_ok=True)
    vo = np.zeros(int(total * audio.SR), np.float32)
    for t, txt in lines:
        key = hashlib.sha1(f"{txt}|{vc['voice_id']}|{vc['settings']}|{vc.get('speed', 1)}".encode()).hexdigest()[:12]
        wav = d / f"{key}.wav"
        if not wav.exists():
            tts_elevenlabs([(key, txt)], vc["voice_id"], d, vc["model"], vc["settings"], vc.get("speed", 1.0))
        w = audio.load_wav(wav); i = int(t * audio.SR); j = min(len(vo), i + len(w))
        vo[i:j] += w[:j - i]
    return vo


def frame(sc, t, cache):
    key = (id(sc), "bg")
    if key not in cache:
        bg = Image.new("RGBA", (W, H)); draw.set_room(bg, sc.get("set", "kitchen")); cache[key] = bg
    img = cache[key].copy()
    items = [state(dict(it), it.get("keys"), t) for it in sc.get("items", [])]
    behind = [it for it in items if it.get("layer") == "back"]
    pts = {}
    skip = ("kind", "x", "y", "s", "keys", "layer", "show", "attach")

    def put(it):   # "attach": [actor_index, "hand_r"|"hand_l"|"head"] makes x, y offsets from that point
        x, y = it["x"], it["y"]
        tr = it.get("traj")   # ballistic flight: {"t0","t1","x0","y0","vx","vy","g","r0","w"} (px, px/s, px/s^2, deg, deg/s)
        if tr and t >= tr["t0"]:
            u = min(t, tr.get("t1", 99)) - tr["t0"]
            x, y = tr["x0"] + tr["vx"] * u, tr["y0"] + tr["vy"] * u + 0.5 * tr["g"] * u * u
            kw = {k: v for k, v in it.items() if k not in skip + ("traj",)}
            if "w" in tr:
                kw["rot"] = tr.get("r0", 0) + tr["w"] * u + (it.get("rot", 0) if t > tr.get("t1", 99) else 0)
            draw.item(img, it["kind"], x, y, it.get("s", 1), **kw)
            return
        if it.get("attach"):
            p = pts.get(it["attach"][0], {}).get(it["attach"][1])
            if p is None:
                return
            x, y = p[0] + x, p[1] + y
        draw.item(img, it["kind"], x, y, it.get("s", 1), **{k: v for k, v in it.items() if k not in skip + ("traj",)})
    for it in behind:
        if it.get("show", 1):
            put(it)
    for ai, a in enumerate(sc.get("actors", [])):
        st = state(a, a.get("keys"), t)
        if not st.get("show", 1):
            continue
        blink = (t % 2.7) < 0.09 and st.get("expr") not in ("shock",)
        if st["kind"] == "buddy":
            hold = st.get("hold")
            jx = st.get("jitter", 0) * math.sin(t * 70)
            if st.get("run"):   # running: bounce on every step
                st["hop"] = st.get("hop", 0) + abs(math.sin(2 * math.pi * st["run"] * t)) * 26 * st.get("s", 1)
            pts[ai] = draw.buddy(img, st["x"] + jx, st["base"] + 6 * math.sin(t * 3.1) * st.get("idle", 1), st.get("s", 1), st.get("expr", "happy"), st.get("al", 0), st.get("ar", 0),
                       tuple(st.get("look", (0, 0))), blink, st.get("hop", 0), st.get("legs", True), (hold[0], hold[1]) if hold else None, t,
                       st.get("hdx", 0), st.get("hdy", 0), tuple(int(v) for v in st["tint"]) if st.get("tint") else None, st.get("hold_back", False),
                       st.get("bl", 0), st.get("br", 0), st.get("hood"), st.get("pants"), st.get("hair"),
                       math.sin(2 * math.pi * st["run"] * t) if st.get("run") else st.get("step", 0),
                       cheer.mouth_at(sc.get("cheer", []), ai, t) or (tuple(st["mouth"]) if st.get("mouth") else None))
        else:
            draw.frog(img, st["x"], st["base"], st.get("s", 1), st.get("expr", "grump"), tuple(st.get("look", (0, 0))), st.get("hop", 0), st.get("mouth", 0))
    if sc.get("table") is not None:
        draw.table(img, sc["table"])
    for it in items:
        if it.get("layer") != "back" and it.get("show", 1):
            put(it)
    for e in sc.get("emotes", []):
        if e.get("t0", 0) <= t <= e.get("t1", 99):
            a = ease((t - e.get("t0", 0)) / 0.15)
            draw.emote(img, e["kind"], e["x"], e["y"] - 10 * math.sin(t * 6), e.get("s", 1) * (0.6 + 0.4 * a), a)
    for w in sc.get("words", []):
        if w.get("t0", 0) <= t <= w.get("t1", 99):
            draw.sfx_word(img, w["text"], w["x"], w["y"], w.get("s", 1), ease((t - w.get("t0", 0)) / 0.12), w.get("rot", -8),
                          tuple(w.get("col", (255, 214, 64))))
    z, cx, cy = cam_at(sc.get("cam"), t)
    if z != 1.0:
        w, h = W / z, H / z; x0 = min(max(0, cx * W - w / 2), W - w); y0 = min(max(0, cy * H - h / 2), H - h)
        img = img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
    if sc.get("ticks"):
        draw.caption_ticks(img, sc["ticks"][0], sc["ticks"][1], on_col=sc.get("tick_col", (90, 230, 100)))
    if sc.get("caption"):
        draw.caption(img, sc["caption"], y=sc.get("caption_y", 380), size=sc.get("caption_size", 78))
    if sc.get("sub"):   # activity line under the title, pops in
        draw.subcap(img, sc["sub"], y=sc.get("caption_y", 380) + sc.get("caption_size", 78) * 1.05, size=sc.get("sub_size", 64) * (0.85 + 0.15 * ease(t / 0.12)))
    return img


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--still", action="store_true")
    a = ap.parse_args(); proj = Path(a.project).resolve(); spec = json.loads((proj / "skit.json").read_text())
    (proj / "build").mkdir(exist_ok=True); fps = spec.get("fps", 30); cache = {}
    scenes = spec["scenes"]; total = sum(s["dur"] for s in scenes)
    for sc in scenes:   # spec-level "caption" (+ caption_y/size) applies to every scene unless the scene sets its own
        for k_ in ("caption", "caption_y", "caption_size", "sub_size"):
            if k_ in spec and k_ not in sc:
                sc[k_] = spec[k_]
    print(f"[skit] {len(scenes)} scenes, {total:.1f}s")
    if a.still:
        sd = proj / "build" / "stills"; sd.mkdir(exist_ok=True)
        for i, sc in enumerate(scenes):
            for j, u in enumerate((0.15, 0.55, 0.95)):
                frame(sc, sc["dur"] * u, cache).convert("RGB").save(sd / f"s{i + 1:02d}_{j}.jpg", quality=85)
        print("[still]", sd); return
    sfx, t0 = [], 0.0
    for i, sc in enumerate(scenes):
        if i:   # scene transition sounds; skit.json "transition": [[name, gain_db, offset_s], ...]
            for e in sc.get("tr", spec.get("transition", [["swish", -14]])):   # per-scene "tr": [] = plain hard cut
                sfx.append((t0 + (e[2] if len(e) > 2 else 0.01), e[0], e[1]))
        sfx += [(t0 + e[0], e[1], e[2] if len(e) > 2 else -8) for e in sc.get("sfx", [])]
        for c in sc.get("cheer", []):   # [t, word, actor, gain_db, pitch, fshift]: Buddy's own voice + lip sync
            nm = f"cheer:{c[1]}:{c[4:6]}"
            audio.SFX[nm] = (lambda c_: (lambda: cheer.cheer(c_[1], *c_[4:6])[0]))(c)
            sfx.append((t0 + c[0], nm, c[3] if len(c) > 3 else -4))
        t0 += sc["dur"]
    vo = np.zeros(int(total * audio.SR), np.float32)
    lines = [(t_, txt) for t_, txt in says(scenes)]
    if lines:
        vo = announce(proj, lines, total)
        lo = audio.lowpass(audio.lowpass(vo, 4500), 4500)   # de-ess: voice above ~4.5 kHz down ~9 dB (no sizzly "s")
        vo = (lo + 0.35 * (vo - lo)).astype(np.float32)
    m = spec.get("music", {})
    if not m.get("on", False):   # skits: no background music by default (user rule 2026-12-17)
        bed = None
    elif m.get("style"):
        from tools.skit import music as skit_music
        bed = skit_music.STYLES[m["style"]](total, bpm=m.get("bpm", 103), seed=m.get("seed", 11))
    else:
        bed = audio.music_bed(total, bpm=m.get("bpm", 120), seed=m.get("seed", 7))
    mixed = audio.mix(total, vo, sfx, bed, music_db=m.get("db", -20), sfx_db=-6, duck_db=-8 if lines else 0)
    wav = proj / "build" / "mix.wav"; print(f"[audio] fixed gain {audio.write_wav_linear(wav, mixed):+.1f} dB")
    out = proj / "build" / "short.mp4"
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    cover_at = spec.get("cover_at", [len(scenes) - 1, 0.6])
    for i, sc in enumerate(scenes):
        for f in range(int(round(sc["dur"] * fps))):
            img = frame(sc, f / fps, cache)
            if i == cover_at[0] and f == int(sc["dur"] * cover_at[1] * fps):
                img.convert("RGB").save(proj / "build" / "cover.jpg", quality=92)
            ff.stdin.write(img.convert("RGB").tobytes())
        print(f"[render] scene {i + 1} {sc['dur']:.1f}s", flush=True)
    ff.stdin.close(); ff.wait(); print("[done]", out)


if __name__ == "__main__":
    main()
