"""Check a film mix without ears: loudness, peak, level per half second (dialogue vs the rest) and what a speech recogniser hears."""
import subprocess, sys, numpy as np
from pathlib import Path
from tools.film3d.cut import wav, load
P = Path(sys.argv[1]); E = load(P, "edit") if not sys.path.insert(0, str(P)) else 0; w = P / "build/mix.wav"; x = wav(w); r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(w), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print([l.strip() for l in r.splitlines()[-14:] if "I:" in l or "Peak:" in l or "LRA:" in l])
X = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / 48000); print("share >4k %.1f%%  2-4k %.1f%%  <120 %.0f%%" % tuple(100 * X[m].sum() / X.sum() for m in (f > 4000, (f > 2000) & (f < 4000), f < 120)))
for s, d, *_ in E.SHOTS: a = int(E.START[s] * 48000); y = x[a:a + int(d * 48000)]; print(s, "%.1fs" % E.START[s], "%.0f dB" % (20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)), end=" | ")
from tools.shorts.voice import whisper_words
print("\nHEARD:", " ".join(q["w"] for q in whisper_words(w)))
