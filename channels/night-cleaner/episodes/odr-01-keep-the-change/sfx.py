"""Sound effects and three short score beds (ElevenLabs sound model, own prompts). python3 sfx.py"""
import sys; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[3])); from tools.skit3d import sfxgen
C = ", clean, soft, round, no hiss, no voices, no music"
FX = dict(whoosh=("Short soft low airy whoosh, cinematic transition", 1), door=("Old wooden door unlatches and swings open with one short friendly creak", 1.3), chime=("Warm magical bell chime, single bright chord swell", 2),
  flick=("Fluorescent lamp flickers and buzzes, electric power dip, low hum", 1.3), tick=("Wall clock hands spinning fast, quick soft wooden ticking, ends with one deep bell toll", 2), pound=("Heavy fist pounding on a wooden apartment door, five knocks", 1.3),
  bill=("Paper banknotes handed over, short crisp paper rustle", .6), till=("Old cash register ka-ching, one soft bell", 1), beep=("Money counting machine whirrs, then one happy confirmation beep", 1.8), coins=("Three coins tossed and landing in a hand, light clink", 1),
  cheer=("Small diner crowd of ten people cheers and claps happily, warm room", 2.4), pen=("Marker pen crossing out a word on paper, one slow stroke", .8), rain=("Gentle rain on a window, indoors, low and soft", 5), boxd=("Cardboard box dropped into someone's hands, soft thud", .6), heels=("High heels walking slowly on wet pavement, five steps", 2), boom=("Deep soft cinematic low boom hit", 1.5), gasp=("Small group of people gasp in surprise together", .8))
SC = dict(m_play=("Playful light pizzicato strings and soft marimba underscore, comedic heist mood, steady medium tempo, instrumental loop, quiet", 16), m_warm=("Tender slow felt piano with soft warm strings, emotional family scene, instrumental, quiet", 16), m_dark=("Slow mysterious low strings and soft pulsing synth, suspense underscore, instrumental, quiet", 18))
J = [(k, t + (C if k in FX else ", no voices, no hiss"), d) for D in (FX, SC) for k, (t, d) in D.items()]
if sys.argv[1:]: J = [j for j in J if j[0] in sys.argv[1:]]
with ThreadPoolExecutor(2) as p: list(p.map(lambda j: sfxgen.gen(H / "audio", *j), J))
