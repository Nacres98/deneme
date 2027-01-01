"""python3 voice.py [key ...]: one ElevenLabs v3 take per line (named keys are redone with the next seed)."""
import json, re, subprocess, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from script import SCENES, V
H = Path(__file__).resolve().parent / "audio"; redo = sys.argv[1:]
def one(a):
    k, w, x = a; m = H / f"{k}.mp3"; sf = H / f"{k}.seed"; seed = int(sf.read_text()) if sf.exists() else 7
    if m.exists() and k not in redo: return
    if k in redo: seed += 1
    q = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V[w]}?output_format=mp3_44100_128", json.dumps({"text": x, "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}, "seed": seed}).encode(), {"xi-api-key": "proxy", "Content-Type": "application/json"})
    for n in range(8):
        try: m.write_bytes(urllib.request.urlopen(q, timeout=120).read()); sf.write_text(str(seed)); break
        except urllib.error.HTTPError as e:
            if e.code != 429 or n == 7: raise
            time.sleep(3 + 2 * n)
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(m), "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ac", "1", "-ar", "48000", str(H / f"{k}.wav")], check=True)
L = [(k, w, x) for _, _, ls, _ in SCENES for k, w, x, _ in ls if x]
print(sum(len(x) for _, _, x in L), "characters")
with ThreadPoolExecutor(2) as p: list(p.map(one, L))
