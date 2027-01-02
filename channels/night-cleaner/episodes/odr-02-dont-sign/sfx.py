"""New effects of episode 2; everything else is reused from episode 1 (sound.py looks there second). python3 sfx.py"""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3])); from tools.skit3d import sfxgen
C = ", clean, soft, round, no hiss, no voices, no music"
for k, t, d in (("harbor", "Calm sunny marina ambience, gentle water lapping against a wooden pier, one distant seagull, soft", 6),
                ("stamp", "Heavy rubber stamp hitting paper on a wooden desk, one deep short thump", .6), ("page", "Single sheet of paper unfolded, short soft rustle", .8)): sfxgen.gen(H / "audio", k, t + C, d)
