"""Transcribe the lines and show length, speech share and word times of pauses."""
import re, sys, wave, numpy as np
from faster_whisper import WhisperModel
from script import SCENES
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=4); tot = 0
for n, _, ls, _ in SCENES:
    for k, w, x, _ in ls:
        if not x or (sys.argv[1:] and n not in sys.argv[1:]): continue
        f = wave.open(f"audio/{k}.wav"); a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; d = len(a) / 48000; tot += d
        e = np.array([np.sqrt((a[i:i + 480] ** 2).mean()) for i in range(0, len(a) - 480, 480)]); q = (e < .004 + e.max() * .02).mean()
        s, _ = m.transcribe(np.interp(np.arange(0, len(a), 3), np.arange(len(a)), a).astype(np.float32), word_timestamps=True); ws = [x for z in s for x in z.words]
        print(k, w, f"{d:.2f}s quiet {q:.0%} peak {20*np.log10(np.abs(a).max()):.0f} |", " ".join(f"{z.word.strip()}@{z.start:.1f}" if i % 3 == 0 else z.word.strip() for i, z in enumerate(ws)), f"(ends {ws[-1].end:.1f})" if ws else "")
print("sum", round(tot, 1))
