"""Compose the 3D render of #05: upscale frames to 1080x1920, add the title + activity captions, mix voices/SFX (no music).
Run: python3 compose.py   (after render_all.sh)"""
import subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3])); sys.path.insert(0, str(HERE))
from tools.shorts import audio  # noqa: E402
from tools.skit import draw  # noqa: E402
from tools.skit3d import lipsync  # noqa: E402
import timeline as TL  # noqa: E402

SR = audio.SR; GEN = HERE / "audio" / "gen"; B = HERE / "build"


def clip(key):
    x, sr = lipsync.load(GEN / f"{key}.wav")
    x = x.astype(np.float32)
    x = audio.highpass(x, 70)
    if key.startswith("s_robot"):
        x = audio.lowpass(audio.lowpass(x, 2500), 2500)   # the toy beeps were very bright: keep only the soft body
    X = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR); hf = X[fr > 4000].sum() / (X.sum() + 1e-12)
    cut, keep = (4500, 0.12) if hf > 0.15 else (5500, 0.22)   # bright/breathy clips get more top-end taming (no sizzle)
    lo = audio.lowpass(audio.lowpass(audio.lowpass(x, cut), cut), cut)
    x = lo + keep * (x - lo)
    pk = np.abs(x).max() + 1e-9
    x = x / pk * 0.9
    f = min(len(x) // 4, int(0.004 * SR)); x[:f] *= np.linspace(0, 1, f)
    f = min(len(x) // 3, int(0.03 * SR)); x[-f:] *= np.linspace(1, 0, f)
    return x


def mix():
    total = sum(s["dur"] for s in TL.SHOTS); out = np.zeros(int(total * SR) + SR, np.float32)
    t0 = 0.0
    def put(t, x, g):
        i = int(t * SR); j = min(len(out), i + len(x)); out[i:j] += x[:j - i] * 10 ** (g / 20)
    for k, s in enumerate(TL.SHOTS):
        if k and s["sub"] != TL.SHOTS[k - 1]["sub"]:
            put(t0 - 0.12, clip(TL.TRANS[0]), TL.TRANS[1])
        for t, key, g in s["sfx"]:
            x = clip(key)
            if key in ("s_wind", "s_room", "s_sled"):   # beds: cut to the shot with soft edges
                x = x[:int((s["dur"] - t) * SR)].copy(); f = int(0.08 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
                g -= 8 if key != "s_sled" else 0
            put(t0 + t, x, g)
        for t, key, who, g in s["ev"]:
            put(t0 + t, clip(key), g)
        t0 += s["dur"]
    return out[:int(total * SR)]


def main():
    total = sum(s["dur"] for s in TL.SHOTS)
    wav = B / "mix3d.wav"; print(f"[audio] gain {audio.write_wav_linear(wav, mix()):+.1f} dB")
    out = B / "short.mp4"
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-",
                           "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    for k, s in enumerate(TL.SHOTS):
        fs = sorted((B / "frames" / s["id"]).glob("f*.png")); n = int(round(s["dur"] * 30))
        assert len(fs) >= n, (s["id"], len(fs), n)
        for i, f in enumerate(fs[:n]):
            im = Image.open(f).convert("RGBA").resize((1080, 1920), Image.LANCZOS)
            draw.caption(im, TL.TITLE, y=245, size=62)
            if s["sub"]:
                pop = min(1.0, i / 4)
                draw.subcap(im, s["sub"], y=318, size=int(60 * (0.85 + 0.15 * pop)))
            if k == 5 and i == int(n * 0.72):
                im.convert("RGB").save(B / "cover.jpg", quality=92)
            ff.stdin.write(im.convert("RGB").tobytes())
        print("[compose]", s["id"], flush=True)
    ff.stdin.close(); ff.wait(); print("[done]", out, f"{total:.2f}s")


if __name__ == "__main__":
    main()
