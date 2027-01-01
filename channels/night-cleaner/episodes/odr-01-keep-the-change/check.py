"""Transcribe every line and compare with the script."""
import re, wave, sys, numpy as np
from faster_whisper import WhisperModel
from script import SCENES
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=4); tot = 0
for _, _, ls, _ in SCENES:
    for k, w, x, _ in ls:
        if not x or (sys.argv[1:] and k not in sys.argv[1:]): continue
        f = wave.open(f"audio/{k}.wav"); a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; d = len(a) / 48000; tot += d
        s, _ = m.transcribe(np.interp(np.arange(0, len(a), 3), np.arange(len(a)), a).astype(np.float32)); print(k, w, f"{d:.2f}s", "|", re.sub(r"\[.*?\]\s*", "", x), "|", " ".join(q.text.strip() for q in s))
print("sum", tot)
