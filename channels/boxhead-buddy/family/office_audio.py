"""#18 office thermostat: spoken lines (ElevenLabs v3, three takes each) and soft effects. python3 office_audio.py"""
import json, subprocess, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from tools.skit3d import sfxgen
L, G, R = "FGY2WhTYpPnrIDTdsKH5", "iP95p4xoKVk53GoZ742B", "CwhRBWXzGAHq8TQ4Fs17"
SAY = dict(l_cold=(L, "[shivering, annoyed] It's freezing!"), g_hot=(G, "[hot, irritated] It's boiling!"), l_cold2=(L, "[shouting, annoyed] Freezing!"), g_hot2=(G, "[shouting, annoyed] Boiling!"),
           l_maint=(L, "[shouting] Maintenance!"), g_maint=(G, "[shouting] Maintenance!"), l_better=(L, "[blissful relieved sigh] Ohhh... so much better."), l_hot=(L, "[overheated, puffing] Whew! Is it hot in here?"),
           g_fin=(G, "[relieved, happy] Ahh... finally!"), g_brr=(G, "[shivering, delighted] Brrr! Love it."), r_how=(R, "[impressed, curious] Zero complaints. How did you do it?"),
           r_one=(R, "[quiet, a little embarrassed] Can I... have one?"), r_perf=(R, "[deeply satisfied sigh] Mmm. Perfect."), r_still=(R, "[calm, deadpan, quiet] Still better."))
C = ", isolated dry studio recording, soft and round, no hiss, no music, no voices"
SFX = dict(s_tbeep=("One short soft electronic button beep, low pitched, friendly", .5), s_drill=("Small cordless screwdriver, two short soft bursts, close", 1.2), s_phone=("Old office wall telephone ringing once, muffled, warm bell", 1.6), s_ofc=("Quiet office room tone, faint low air conditioning hum", 6),
           s_fan=("Small desk fan humming softly, low steady", 4), s_tapeoff=("Sticky tape slowly peeling off a wall, very soft", 1.0), s_plastic=("Small plastic box drops on a carpet floor, one soft clack", .8), s_press=("Plastic box pressed firmly onto a wall, soft thud, then two gentle pats", 1.0), s_boxdown=("Cardboard box put down on a wooden table, soft thump", .8), s_sipc=("One small sip of hot coffee", 1.0), s_cloth=("Soft blanket sliding off, gentle cloth rustle", .9), s_tick=("Mechanical counter flips one number, one soft click", .5))


def tts(a):
    k, i, (v, x) = a; d = HERE / "audio" / "gen"; m = d / f"{k}_{i}.mp3"
    if not m.exists():
        b = {"text": x, "model_id": "eleven_v3", "voice_settings": {"stability": 0.5 if i else 0.0}, "seed": 40 + i}
        q = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128", json.dumps(b).encode(), {"xi-api-key": "proxy", "Content-Type": "application/json"})
        for n in range(8):   # the plan allows few requests at the same time: wait and try again on 429
            try: m.write_bytes(urllib.request.urlopen(q, timeout=120).read()); break
            except urllib.error.HTTPError as e:
                if e.code != 429 or n == 7: raise
                time.sleep(3 + 2 * n)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(m), "-ac", "1", "-ar", "48000", str(m.with_suffix(".wav"))], check=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as p:
        list(p.map(tts, [(k, i, v) for k, v in SAY.items() for i in range(3)])); list(p.map(lambda a: sfxgen.gen(HERE / "audio", a[0], a[1][0] + C, a[1][1]), SFX.items()))
