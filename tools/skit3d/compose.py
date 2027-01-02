"""Compose a 3D skit project: upscale the frames to 1080x1920, draw the captions (timeline.overlay or TITLE + sub),
mix voices / SFX (no music, tamed top end, -16 LUFS or timeline.LUFS) and encode build/short.mp4.
Run with system python3:  python3 -m tools.skit3d.compose channels/<slug>/shorts/<id>"""
import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from tools.shorts import audio
from tools.skit import draw
from tools.skit3d import lipsync

SR = audio.SR
BEDS = ("s_wind", "s_room", "s_sled", "s_street", "s_park", "s_sea", "s_city", "s_forest", "s_rain", "s_storm", "s_night", "s_toycar", "s_ofc", "s_fan")


def load_tl(proj):
    spec = importlib.util.spec_from_file_location("timeline", proj / "timeline.py"); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m


def find(proj, key):
    for d in ("audio/gen", "audio/say", "../../family/audio/gen"):   # last one: voices shared by the day stories
        p = proj / d / f"{key}.wav"
        if p.exists():
            return p
    raise FileNotFoundError(key)


def clip(proj, key, lp=None):
    x, _ = lipsync.load(find(proj, key)); x = x.astype(np.float32)
    x = audio.highpass(x, 70)
    if lp:
        x = audio.lowpass(audio.lowpass(x, lp), lp)
    X = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR); hf = X[fr > 4000].sum() / (X.sum() + 1e-12)
    if not key.startswith("say_") and "audio/say" not in str(find(proj, key)):
        cut, keep = (4500, 0.12) if hf > 0.15 else (5500, 0.22)   # bright/breathy clips get more top-end taming (no sizzle)
        lo = audio.lowpass(audio.lowpass(audio.lowpass(x, cut), cut), cut)
        x = lo + keep * (x - lo)
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    f = min(len(x) // 4, int(0.004 * SR)); x[:f] *= np.linspace(0, 1, f)
    f = min(len(x) // 3, int(0.03 * SR)); x[-f:] *= np.linspace(1, 0, f)
    return x


def mix(proj, TL):
    total = sum(s["dur"] for s in TL.SHOTS); out = np.zeros(int(total * SR) + SR, np.float32); t0 = 0.0
    lps = getattr(TL, "LOWPASS", {})
    def put(t, x, g):
        i = max(0, int(t * SR)); j = min(len(out), i + len(x)); out[i:j] += x[:j - i] * 10 ** (g / 20)
    for k, s in enumerate(TL.SHOTS):
        tr = getattr(TL, "TRANS", None)
        if tr and k and s.get("sub") != TL.SHOTS[k - 1].get("sub") and s.get("trans", True):
            put(t0 - 0.12, clip(proj, tr[0]), tr[1])
        for t, key, g in s["sfx"]:
            x = clip(proj, key, lps.get(key))
            if key in BEDS:   # beds: cut to the shot with soft edges
                x = x[:int((s["dur"] - t) * SR)].copy(); f = min(len(x) // 3, int(0.08 * SR)); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
            put(t0 + t, x, g)
        for t, key, who, g in s["ev"]:
            x = clip(proj, key, lps.get(key))
            if getattr(TL, "CUT_VOICES", False):   # a reaction never runs into the next scene
                x = x[:max(1, int((s["dur"] - t + 0.06) * SR))].copy(); f = min(len(x) // 3, int(0.07 * SR)); x[-f:] *= np.linspace(1, 0, f)
            put(t0 + t, x, g)
        t0 += s["dur"]
    return limit(out[:int(total * SR)], getattr(TL, "CREST", 13.0))


def limit(x, crest_db=13.0):
    """Transparent peak limiter: caps short peaks at crest_db above the active RMS (5 ms attack, 80 ms release),
    so a single clunk does not hold the whole mix down."""
    act = x[np.abs(x) > 1e-4]; rms = np.sqrt(np.mean(act ** 2)) if len(act) else 1.0
    thr = rms * 10 ** (crest_db / 20); a = np.abs(x)
    from scipy.ndimage import maximum_filter1d
    env = maximum_filter1d(a, int(0.005 * SR))
    g = np.minimum(1.0, thr / (env + 1e-9))
    rel = np.exp(-1 / (0.08 * SR)); out = np.empty_like(g); cur = 1.0
    for i, v in enumerate(g):   # instant attack, smooth release
        cur = v if v < cur else cur * rel + v * (1 - rel); out[i] = cur
    k = np.hanning(int(0.004 * SR)); k /= k.sum(); out = np.minimum(out, np.convolve(out, k, "same"))
    return (x * out).astype(np.float32)


def main(proj):
    proj = Path(proj).resolve(); TL = load_tl(proj); B = proj / "build"
    total = sum(s["dur"] for s in TL.SHOTS)
    wav = B / "mix3d.wav"; print(f"[audio] gain {audio.write_wav_linear(wav, mix(proj, TL), target=getattr(TL, 'LUFS', -16.0)):+.1f} dB")
    out = B / "short.mp4"
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                           "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    cover = getattr(TL, "COVER", (0, 0.5))
    for k, s in enumerate(TL.SHOTS):
        fs = sorted((B / "frames" / s["id"]).glob("f*.png")); n = int(round(s["dur"] * 30))
        assert len(fs) >= n, (s["id"], len(fs), n)
        for i, f in enumerate(fs[:n]):
            im = Image.open(f).convert("RGBA").resize((1080, 1920), Image.LANCZOS)
            if hasattr(TL, "overlay"):
                TL.overlay(im, s, i, n, draw)
            else:
                draw.caption(im, TL.TITLE, y=245, size=62)
                if s.get("sub"):
                    draw.subcap(im, s["sub"], y=318, size=int(60 * (0.85 + 0.15 * min(1.0, i / 4))))
            if k == cover[0] and i == int(n * cover[1]):
                im.convert("RGB").save(B / "cover.jpg", quality=92)
            ff.stdin.write(im.convert("RGB").tobytes())
        print("[compose]", s["id"], flush=True)
    ff.stdin.close(); ff.wait(); print("[done]", out, f"{total:.2f}s")


if __name__ == "__main__":
    main(sys.argv[1])
