"""python3 voice.py [scene ...]: every scene is acted in ONE dialogue request, then split into lines; the actors' own pauses are kept in gaps.json."""
import base64, json, subprocess, sys, time, urllib.error, urllib.request, wave, numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from script import SCENES, V
H = Path(__file__).resolve().parent / "audio"; (H / "dlg").mkdir(exist_ok=True, parents=True); redo = sys.argv[1:]; SD = H / "dlg/seeds.json"; seeds = json.loads(SD.read_text()) if SD.exists() else {}
def act(sc):
    n, _, ls, _ = sc; ls = [l for l in ls if l[2]]; m = H / f"dlg/{n}.mp3"
    if not ls or (m.exists() and n not in redo): return
    seeds[n] = seeds.get(n, 10) + 1
    b = {"inputs": [{"text": x, "voice_id": V[w]} for _, w, x, _ in ls], "model_id": "eleven_v3", "settings": {"stability": 0.0}, "seed": seeds[n]}
    q = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128", json.dumps(b).encode(), {"xi-api-key": "proxy", "Content-Type": "application/json"})
    for i in range(8):
        try: r = json.loads(urllib.request.urlopen(q, timeout=170).read()); break
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == 7: print(n, e.code, e.read()[:300]); raise
            time.sleep(3 + 2 * i)
    m.write_bytes(base64.b64decode(r["audio_base64"])); (H / f"dlg/{n}.json").write_text(json.dumps(r["voice_segments"]))
with ThreadPoolExecutor(2) as p: list(p.map(act, SCENES))
SD.write_text(json.dumps(seeds)); gaps = {}; SR = 48000
for n, _, ls, _ in SCENES:
    ls = [l for l in ls if l[2]]
    if not ls: continue
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(H / f"dlg/{n}.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    hop = 480; e = np.array([np.sqrt((a[i:i + hop] ** 2).mean() + 1e-12) for i in range(0, len(a) - hop, hop)]); seg = json.loads((H / f"dlg/{n}.json").read_text())
    cut = [0]
    for i in range(1, len(ls)):   # boundary: the quietest 50 ms near the reported change of speaker
        t = min(s["start_time_seconds"] for s in seg if s["dialogue_input_index"] == i); k = int(t * 100); lo, hi = max(cut[-1] + 10, k - 25), min(len(e) - 6, k + 25); cut.append(lo + int(np.argmin([e[j:j + 5].mean() for j in range(lo, hi)])) + 2)
    cut.append(len(e)); th = max(.0025, np.percentile(e, 90) * .035); prev = None
    for i, (k, *_r) in enumerate(ls):
        v = np.where(e[cut[i]:cut[i + 1]] > th)[0]; s, t = cut[i] + max(0, v[0] - 2), cut[i] + min(v[-1] + 6, cut[i + 1] - cut[i]); x = a[s * hop:t * hop].copy()
        # silence inside a line is shortened (0.26 s in the slow scenes, 0.17 s elsewhere), so the story keeps moving
        ee = e[s:t] > th; keep = np.ones(len(ee), bool); run = 0
        for j, on in enumerate(ee): run = 0 if on else run + 1; keep[j] = run <= (26 if n in ("mom", "vera") else 17)
        x = np.concatenate([x[j * hop:(j + 1) * hop] for j in range(len(ee)) if keep[j]]); f = 240; x[:f] *= np.linspace(0, 1, f); x[-960:] *= np.linspace(1, 0, 960)
        w = wave.open(str(H / f"{k}.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
        gaps[k] = round(0.0 if prev is None else float(s - prev) / 100, 2); prev = t
(H / "gaps.json").write_text(json.dumps(gaps)); print(gaps)
