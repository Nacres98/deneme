"""Generate (and cache) voices and sound effects with the ElevenLabs sound-effects model.
Every clip is our own generation from a text prompt (no samples from other videos). Cached by prompt hash in <dir>/gen/."""
import hashlib, json, subprocess, sys, time, urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"


def gen(out_dir, key, text, dur=None, infl=0.55):
    d = Path(out_dir) / "gen"; d.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha1(f"{text}|{dur}|{infl}".encode()).hexdigest()[:10]
    mp3 = d / f"{key}_{h}.mp3"
    if not mp3.exists():
        body = {"text": text, "prompt_influence": infl}
        if dur:
            body["duration_seconds"] = dur
        req = urllib.request.Request(API, json.dumps(body).encode(), {"xi-api-key": "proxy", "Content-Type": "application/json"})
        for i in range(4):
            try:
                mp3.write_bytes(urllib.request.urlopen(req, timeout=120).read()); break
            except Exception as e:
                print("retry", key, e); time.sleep(3 * (i + 1))
    wav = d / f"{key}.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "48000", str(wav)], check=True)
    return wav


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    for k, v in spec.items():
        print(k, gen(sys.argv[2], k, v["text"], v.get("dur"), v.get("infl", 0.55)), flush=True)
