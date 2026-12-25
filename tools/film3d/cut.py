"""Edit room for the 3D mini series: grade, titles and film mix.   python3 -m tools.film3d.cut <episode> [--frames anim --step 3] [--audio]
Dialogue leads; score and effects duck under it; one fixed gain to -14 LUFS with peaks under -1 dB."""
import subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from tools.film3d.vo import load
from tools.shorts import audio
from tools.skit3d.compose import limit
SR = audio.SR; FPS = 24; W, H = 1080, 1920; F = str(Path(__file__).resolve().parents[2] / "assets/fonts/BigShoulders-Bold.ttf")


def wav(p):
    w = wave.open(str(p)); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def fade(x, a, b):
    x = x.copy(); a, b = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(b * SR)); x[:a] *= np.linspace(0, 1, a) ** 1.5; x[len(x) - b:] *= np.linspace(1, 0, b) ** 1.5; return x


def tame(x):   # clean effects: no rumble mud, no sizzle
    x = audio.highpass(x, 36); x = x - .5 * audio.lowpass(x, 85); lo = audio.lowpass(audio.lowpass(x, 5200), 5200); return lo + .30 * (x - lo)


def lift(x, spec):
    """Lift voice from the panel speaker: band-limited copy plus a short metallic room."""
    b = audio.lowpass(audio.highpass(x, 240), 4200); d = np.zeros(len(x) + SR, np.float32); d[:len(b)] += b + .45 * x
    for t, g in ((.021, .30), (.037, .22), (.061, .16), (.113, .10), (.19, .06)): i = int(t * SR); d[i:i + len(b)] += g * b
    return d


def rms(x): a = x[np.abs(x) > .01 * np.abs(x).max()]; return np.sqrt(np.mean(a ** 2)) + 1e-9


def mix(P, E):
    n = int(E.TOTAL * SR); vo, fx, bed = (np.zeros(n + 4 * SR, np.float32) for _ in range(3)); T = E.START; D = {s[0]: s[1] for s in E.SHOTS}
    def put(b, t, x, g): i = int(t * SR); x = x[-i:] if i < 0 else x; i = max(i, 0); j = min(len(b), i + len(x)); b[i:j] += x[:j - i] * 10 ** (g / 20)
    for sid, _, vs, fs in E.SHOTS:
        for t, k, g in vs:
            x = audio.highpass(wav(P / f"audio/vo/{k}.wav"), 75); x = fade(x, .005, .04); x = x / rms(x) * .11; x = lift(x, 0) if E.VO[k][0] == "ele" else x; put(vo, T[sid] + t, x, g)
        for t, k, g in fs:
            if k in E.BEDS: continue
            x = tame(wav(P / f"audio/gen/{k}.wav")); lim = E.FXLEN.get((sid, k)) or E.FXLEN.get(k); x = x[:int(lim * SR)] if lim else x; x = fade(x, .004, .25 if lim else .05); put(fx, T[sid] + t, x / (np.abs(x).max() + 1e-9) * .8, g)
    for k, a, b, fi, fo, g in E.SCORE:   # (clip, start, end, fade in, fade out, dB): loops with a crossfade when the cue is longer than the clip
        x = tame(wav(P / f"audio/gen/{k}.wav")); x = x / rms(x) * .10; L = int((b - a) * SR); c = int(1.2 * SR); y = x
        while len(y) < L: z = np.zeros(len(y) + len(x) - c, np.float32); z[:len(y)] = y; z[len(y) - c:len(y)] *= np.linspace(1, 0, c); q = x.copy(); q[:c] *= np.linspace(0, 1, c); z[len(y) - c:] += q; y = z
        put(bed, a, fade(y[:L], fi, fo), g)
    env = np.convolve(np.abs(vo), np.ones(int(.08 * SR)) / int(.08 * SR), "same"); env = np.clip(env / .05, 0, 1); k = np.exp(-np.arange(int(.35 * SR)) / (.12 * SR)); env = np.clip(np.convolve(env[::48], k[::48] / k[::48].sum(), "same"), 0, 1).repeat(48)[:len(vo)]; env = np.pad(env, (0, len(vo) - len(env)))
    for a, b in E.MUTE: i, j, q = int(a * SR), int(b * SR), int(.04 * SR); m = np.ones(len(bed), np.float32); m[i:j] = 0; m[i - q:i] = np.linspace(1, 0, q); m[j:j + q * 6] = np.linspace(0, 1, q * 6); bed *= m
    return (vo + fx * (1 - .45 * env) + bed * (1 - .50 * env))[:n], vo[:n]


def text(im, s, y, size, col=(255, 255, 255), a=1.0, track=0, glow=None):
    f = ImageFont.truetype(F, size); w = [f.getlength(c) + track for c in s]; x = (W - sum(w) + track) / 2; L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    for c, q in zip(s, w): d.text((x, y), c, font=f, fill=(*col, int(255 * a)), anchor="ls"); x += q
    if glow: g = L.filter(ImageFilter.GaussianBlur(26)); im.alpha_composite(g); im.alpha_composite(g)
    im.alpha_composite(L)


def grade():
    y, x = np.mgrid[0:H, 0:W]; r = np.hypot((x - W / 2) / (W * .82), (y - H / 2) / (H * .72)); return (1 - .30 * np.clip(r - .45, 0, 1) ** 1.6)[..., None].astype(np.float32)


def main():
    P = Path(sys.argv[1]).resolve(); A = sys.argv; opt = lambda n, d: A[A.index(n) + 1] if n in A else d; sys.path.insert(0, str(P)); E = load(P, "edit"); B = P / "build"; fr = opt("--frames", "frames"); st = int(opt("--step", 1)); x, vo = mix(P, E); x = limit(x, 11.0); np.save(B / "vo.npy", vo[::48])
    audio.write_wav_linear(B / "pre.wav", x, target=-18.0, peak_db=-1.0); y = wav(B / "pre.wav"); g = 10 ** ((-14.2 - audio.loudness(y)) / 20)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(B / "pre.wav"), "-af", f"volume={g:.4f},alimiter=limit=0.84:attack=4:release=120:level=false", "-ar", "48000", str(B / "mix.wav")], check=True)
    if "--audio" in A: return
    out = B / ("animatic.mp4" if st > 1 else "short.mp4"); ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(B / "mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "224k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    V = grade(); rn = np.random.RandomState(1); G = [rn.normal(0, 1, (H // 2, W // 2)).astype(np.float32).repeat(2, 0).repeat(2, 1)[..., None] for _ in range(8)]; k = 0
    for sid, d, *_ in E.SHOTS:
        for i in range(round(d * FPS)):
            if sid == "end": im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            else:
                im = Image.open(B / fr / sid / f"f{i // st * st:04d}.png").convert("RGB").resize((W, H), Image.LANCZOS)
                if st == 1: im = im.filter(ImageFilter.UnsharpMask(1.6, 55, 2))
                a = np.asarray(im, np.float32); a = a * V + (G[k % 8] * 1.6); a = np.clip(a, 0, 255); im = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
            E.titles(im, sid, i / FPS, text); ff.stdin.write(im.convert("RGB").tobytes()); k += 1
            if (sid, i) == E.COVER: im.convert("RGB").save(B / "cover.jpg", quality=93)
    ff.stdin.close(); ff.wait(); print("done", out, k / FPS)


if __name__ == "__main__": main()
