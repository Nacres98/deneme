"""Voices for the 3D mini series: ElevenLabs v3 (audio tags for the acting) with per-character timing for the lip sync.
python3 -m tools.film3d.vo <episode dir> [key ...]   reads VO = {key: (who, voice_id, text, stability)} from script.py; cached by hash."""
import base64, hashlib, importlib.util, json, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "https://api.elevenlabs.io/v1/text-to-speech/{}/with-timestamps?output_format=mp3_44100_128"


def load(proj, name):
    s = importlib.util.spec_from_file_location(name, Path(proj) / f"{name}.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def line(out, key, voice, text, stab, seed=7):
    h = hashlib.sha1(f"{voice}|{text}|{stab}|{seed}".encode()).hexdigest()[:10]; js = out / f"{key}_{h}.json"
    if not js.exists():
        body = {"text": text, "model_id": "eleven_v3", "seed": seed, "voice_settings": {"stability": stab, "similarity_boost": .8}}
        rq = urllib.request.Request(API.format(voice), json.dumps(body).encode(), {"xi-api-key": "proxy", "Content-Type": "application/json"})
        try: js.write_bytes(urllib.request.urlopen(rq, timeout=120).read())
        except urllib.error.HTTPError as e: print(key, e.code, e.read()[:300]); return
    d = json.loads(js.read_text()); mp3 = out / f"{key}.mp3"; mp3.write_bytes(base64.b64decode(d["audio_base64"]))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "48000", str(out / f"{key}.wav")], check=True)
    a = d.get("alignment") or {}; (out / f"{key}.align.json").write_text(json.dumps({"c": a.get("characters"), "s": a.get("character_start_times_seconds"), "e": a.get("character_end_times_seconds")}))
    print(key, "ok", flush=True)


if __name__ == "__main__":
    P = Path(sys.argv[1]); S = load(P, "script"); out = P / "audio" / "vo"; out.mkdir(parents=True, exist_ok=True); pick = sys.argv[2:]
    with ThreadPoolExecutor(3) as ex:
        for r in [ex.submit(line, out, k, v[1], v[2], v[3], *(v[4:])) for k, v in S.VO.items() if not pick or k in pick]: r.result()
