#!/usr/bin/env python3
"""Runway Logic 06: How Planes Land When Pilots Can't See. Writes edit.json (narration + illo visuals with Juno).
Facts: ../../facts.md section "Landing in fog (video 06)". All drawings are generic and not to scale.
Run: python3 channels/runway-logic/videos/06-fog-landing/make.py"""
import json
from pathlib import Path

HERE = Path(__file__).parent
J = "juno"
GREY, GREEN, RED_, BLUE_, GOLD = [196, 196, 204], [100, 190, 110], [230, 80, 80], [70, 120, 200], [240, 180, 60]


def guy(x, look, pose="idle", expr="happy", h=0.5, base=0.97, **kw):
    return dict(x=x, look=look, pose=pose, expr=expr, h=h, base=base, **kw)


def lab(text, x, y, style="tag", size=40, at=None, **kw):
    return dict(text=text, x=x, y=y, style=style, size=size, at=at, **kw)


def wb(board, pose="point", expr="happy", labels=None, **kw):
    v = dict(type="illo", set="whiteboard", people=[guy(0.14, J, pose, expr, 0.6, 0.98)], board=board, **kw)
    if labels:
        v["labels"] = labels
    return v


def side(u, labels, pose="point", expr="talk", juno=True, **kw):
    """Side view of the approach; the jet sits at fraction u of the glide path (0 = far, 1 = runway)."""
    x, y = 0.69 * u, 0.2 + 0.64 * u
    people = [guy(0.1, J, pose, expr, 0.42, 0.99)] if juno else []
    return dict(type="illo", set="fogside", people=people, props=[dict(kind="jet", x=x, y=y + 0.012, s=0.55)], labels=labels, **kw)


def top(dy, labels, **kw):
    """Top-down: localizer beam fan; dy = how far the plane is off the centerline."""
    return dict(type="illo", set="fogtop", people=[], props=[dict(kind="planetop", x=0.22, y=0.5 + dy, s=1.0)], labels=labels, cam={"zoom": 1.03}, **kw)


def cock(labels, lights=None, alpha=170, **kw):
    """Cockpit view; lights: None = hidden, "on" = visible from frame 1, or an anchor index for when they appear."""
    props = []
    if lights is not None:
        pr = dict(kind="rwylights", x=0.5, y=0.38, s=1.0, alpha=alpha)
        if lights != "on":
            pr["at"] = lights
        props.append(pr)
    return dict(type="illo", set="cockpit", people=[], props=props, labels=labels, cam={"zoom": 1.03}, **kw)


def gate(labels, pose="shrug", expr="worried", **kw):
    return dict(type="illo", set="gate", people=[guy(0.85, J, pose, expr, 0.4, 0.99), guy(0.3, "fan3", "idle", "worried", 0.4, 0.97), guy(0.42, "fan2", "shrug", "worried", 0.42, 0.97)],
                labels=labels, **kw)


S = [
    ("h1", "In thick fog, the pilots may not see the runway until they're a hundred feet above it. Sometimes, not even then.",
     [None, "Sometimes"], cock([lab("100 FT ABOVE THE GROUND…", 0.5, 0.16, "sign", 40), lab("…STILL ONLY FOG", 0.5, 0.3, "red", 36, 1)])),
    ("h2", "Yet the plane comes down right on the centerline, at the right angle, almost every time.",
     [None, "angle"], side(0.88, [lab("ON THE CENTERLINE", 0.5, 0.1, "tag", 36), lab("AT THE RIGHT ANGLE", 0.5, 0.22, "tag", 36, 1)], "point", "happy")),
    ("h3", "So how does a plane land when nobody can see? And why does your flight still get diverted sometimes?",
     [None, "diverted"], gate([lab("HOW, IF NOBODY CAN SEE?", 0.36, 0.14, "sign", 34), lab("WHY DIVERTED?", 0.36, 0.27, "red", 34, 1)])),
    ("h4", "Let's ride the invisible rails down to the runway.",
     [None, "rails"], side(0.3, [lab("RIDE THE INVISIBLE RAILS", 0.55, 0.12, "burst", 38, 1)], "wave", "happy")),
    ("s01", "Here's the secret. The runway sends out two radio beams, and the plane can feel them even when the pilots can't see a thing.",
     [None, "two"], top(0.0, [lab("THE RUNWAY SENDS 2 RADIO BEAMS", 0.5, 0.1, "sign", 36, 1), lab("(DRAWING NOT TO SCALE)", 0.7, 0.9, "dark", 22)], chapter="THE INVISIBLE RAILS"),
     "FAA AIM, ILS"),
    ("s02", "The first beam is the localizer. It points straight down the runway's centerline and tells the plane: a little left, a little right.",
     [None, "localizer", "left"], top(-0.12, [lab("BEAM 1: THE LOCALIZER", 0.5, 0.1, "sign", 36, 1), lab("← TOO FAR LEFT: STEER RIGHT", 0.32, 0.86, "red", 30, 2)]),
     "FAA AIM, ILS"),
    ("s03", "The second is the glide slope. It's a slanted beam, usually tilted about three degrees, like an invisible ramp down to the runway.",
     [None, "glide", "ramp"], side(0.45, [lab("BEAM 2: THE GLIDE SLOPE", 0.58, 0.1, "sign", 36, 1), lab("~3° · AN INVISIBLE RAMP (NOT TO SCALE)", 0.58, 0.22, "tag", 28, 2)]),
     "FAA AIM, ILS"),
    ("s03b", "Three degrees sounds tiny, but it's steady: roughly three hundred feet lower for every nautical mile flown.",
     [None, "steady", "nautical"], wb(dict(kind="big", value="~300 FT / MILE", sub="A 3° PATH: ABOUT 318 FT DOWN PER NAUTICAL MILE (OUR MATH)", color=BLUE_, at=[1]), expr="happy"),
     "Our math"),
    ("s04", "Together they form a kind of rail in the sky. The system is called ILS, the instrument landing system.",
     [None, "ILS"], wb(dict(kind="list", title="ILS = INSTRUMENT LANDING SYSTEM", items=["Localizer → left / right", "Glide slope → up / down", "Together: a rail in the sky"], at=[None, None, 1]), pose="present")),
    ("s05", "Follow both beams, and the plane slides down a path that ends right at the touchdown zone.",
     [None, "touchdown"], side(0.93, [lab("→ THE TOUCHDOWN ZONE", 0.62, 0.62, "burst", 34, 1)], "point", "happy")),
    ("s06", "But beams aren't eyes. So every approach has a moment of truth: the decision height.",
     [None, "decision"], cock([lab("BEAMS AREN'T EYES", 0.5, 0.16, "tag", 38), lab("THE DECISION HEIGHT", 0.5, 0.3, "burst", 38, 1)], chapter="THE MOMENT OF TRUTH")),
    ("s07", "On a normal approach, that's two hundred feet above the ground. At that point, the pilots must see the runway lights.",
     [None, "normal", "lights"], cock([lab("NORMAL APPROACH: 200 FT", 0.5, 0.12, "sign", 36, 1), lab("RUNWAY LIGHTS IN SIGHT?", 0.5, 0.26, "tag", 34, 2)], lights=2),
     "ICAO CAT I / 14 CFR 91.175"),
    ("s08", "If they can't, there's no guessing. They push the power up and climb away. It's called a go-around.",
     [None, "power", "go"], dict(type="illo", set="sky", people=[], props=[dict(kind="jet", x=0.5, y=0.62, s=1.4)],
                                 labels=[lab("NO LIGHTS? NO GUESSING", 0.5, 0.14, "red", 36), lab("POWER UP · CLIMB AWAY", 0.5, 0.78, "tag", 34, 1), lab("= A GO-AROUND", 0.5, 0.9, "burst", 34, 2)],
                                 cam={"zoom": 1.1, "y": 0.4}), "14 CFR 91.175"),
    ("s09", "The worse the fog, the lower an approach is allowed to go: two hundred feet, then one hundred, then fifty.",
     [None, "lower"], dict(type="illo", set="whiteboard", people=[guy(0.14, J, "present", "talk", 0.6, 0.98)],
                           props=[dict(kind="stairs", x=0.33, y=0.6, w=0.52, h=0.44, steps=[["CAT I · 200 FT", 4], ["CAT II · 100 FT", 2], ["CAT IIIA · <100", 1.2], ["CAT IIIB · <50", 0.8]], color=[150, 190, 240])],
                           labels=[lab("HOW LOW BEFORE YOU MUST SEE THE RUNWAY", 0.59, 0.1, "sign", 26), lab("WORSE FOG → LOWER LIMIT", 0.59, 0.72, "tag", 28, 1)]),
     "ICAO approach categories"),
    ("s09b", "Visibility counts too. On the lowest approaches, the pilots may see only about fifty meters of runway ahead. That's around a hundred sixty-five feet.",
     [None, "lowest", "That's"], cock([lab("LOWEST APPROACHES: ~50 M OF VISIBLE RUNWAY", 0.5, 0.12, "sign", 32, 1), lab("≈ 165 FT", 0.5, 0.26, "burst", 36, 2)], lights="on", alpha=60),
     "ICAO CAT IIIB minimum RVR"),
    ("s10", "And in the most advanced categories, there may be no decision height at all. The plane lands itself.",
     [None, "advanced", "lands"], wb(dict(kind="big", value="NO DECISION\nHEIGHT", sub="CAT III: AUTOLAND DOES THE LANDING", color=BLUE_, at=[1]), expr="surprised"),
     "ICAO approach categories"),
    ("s11", "That's autoland. Two, often three, autopilots fly the approach together, and they keep checking each other.",
     [None, "autopilots", "checking"], cock([lab("AUTOLAND", 0.5, 0.12, "burst", 40), lab("2–3 AUTOPILOTS, CHECKING EACH OTHER", 0.5, 0.26, "tag", 32, 1)], lights="on", alpha=70,
                                             chapter="WHEN THE PLANE LANDS ITSELF"), "Autoland (reported)"),
    ("s12", "The pilots don't relax. They watch every number, ready to take over or go around.",
     [None, "watch", "ready"], cock([lab("THE PILOTS WATCH EVERY NUMBER", 0.5, 0.12, "sign", 34, 1), lab("READY TO GO AROUND", 0.5, 0.26, "red", 34, 2)], lights="on", alpha=120)),
    ("s13", "This isn't new. The first airliner certified for these landings was a French jet, the Caravelle, back in 1968.",
     [None, "French"], wb(dict(kind="big", value="1968", sub="FIRST AIRLINER CERTIFIED FOR CAT III: THE CARAVELLE (REPORTED)", color=GOLD, at=[1]), expr="happy"),
     "Autoland history (reported)"),
    ("s14", "So why do flights still get diverted in fog? Because everything in the chain has to be certified.",
     [None, "everything"], gate([lab("DIVERTED: FOG", 0.36, 0.27, "red", 34), lab("EVERY LINK MUST BE CERTIFIED", 0.36, 0.14, "sign", 32, 1)], chapter="WHY YOUR FLIGHT STILL DIVERTS")),
    ("s15", "The plane needs the right equipment. The crew needs special training. And the airport and runway need approved systems too.",
     [None, "crew", "airport"], wb(dict(kind="list", title="FOR THE LOWEST LANDINGS, ALL 3 NEED APPROVAL", items=["The plane: certified equipment", "The crew: special training", "The airport & runway: approved systems"], at=[None, 1, 2]),
                                   pose="present"), "FAA OpSpec C060 / Order 8400.13"),
    ("s16", "If one link is missing, say a runway only approved for normal approaches, the plane must wait or divert.",
     [None, "runway", "wait"], dict(type="illo", set="sky", people=[], props=[dict(kind="jet", x=0.55, y=0.5, s=1.2, flip=True)],
                                    labels=[lab("ONE LINK MISSING", 0.5, 0.14, "red", 36), lab("RUNWAY RATED: NORMAL ONLY", 0.5, 0.74, "tag", 30, 1), lab("→ HOLD OR DIVERT", 0.5, 0.86, "burst", 34, 2)])),
    ("s17", "And even when everything works, fog slows the whole airport down.",
     [None, "fog"], dict(type="illo", set="tower", people=[guy(0.3, "atc2", "hold", "worried", 0.5, 0.97), guy(0.8, J, "pointl", "talk", 0.5, 0.99)],
                         labels=[lab("FOG SLOWS THE WHOLE AIRPORT", 0.55, 0.12, "sign", 34, 1)], tint="fog" if False else None)),
    ("s18", "Those radio beams are sensitive. Planes and vehicles must stay clear of them, so the gaps between landings get bigger.",
     [None, "stay", "gaps"], top(0.0, [lab("PROTECT THE BEAMS: KEEP CLEAR", 0.5, 0.1, "red", 34, 1), lab("BIGGER GAPS BETWEEN LANDINGS", 0.5, 0.88, "tag", 32, 2)]),
     "UK MAA RA3274; ICAO paper"),
    ("s19", "At London Heathrow, an older study found landings fell from about forty-four an hour to between twenty-two and thirty.",
     [None, "landings", "between"], wb(dict(kind="bars", title="HEATHROW ARRIVALS PER HOUR (1996–2001 DATA)", items=[["GOOD WEATHER", 44, GREEN, "~44"], ["LOW VISIBILITY", 26, RED_, "22–30"]], at=[None, 1]),
                                       expr="surprised"), "ICAO conference paper (reported)"),
    ("s20", "That's up to half the landings, gone. So one foggy morning can ripple through the whole day's schedule.",
     [None, "half", "ripple"], gate([lab("UP TO HALF THE LANDINGS, GONE", 0.36, 0.14, "red", 32, 1), lab("DELAYS RIPPLE", 0.36, 0.27, "tag", 32, 2)])),
    ("s21", "So next time you land in fog, you'll know: the plane was riding invisible rails, and the pilots were waiting for one moment.",
     [None, "rails", "moment"], side(0.8, [lab("INVISIBLE RAILS", 0.55, 0.12, "tag", 36, 1), lab("+ ONE MOMENT OF TRUTH", 0.55, 0.24, "burst", 34, 2)], "point", "smirk")),
    ("s22", "Runway in sight, or go around. Subscribe to Runway Logic for more of how flying really works.",
     [None, "Subscribe"], cock([lab("RUNWAY IN SIGHT… OR GO AROUND", 0.5, 0.12, "burst", 36), lab("SUBSCRIBE · RUNWAY LOGIC", 0.5, 0.26, "red", 34, 1)], lights="on", alpha=220)),
]

base = json.loads((HERE.parent / "05-checked-bag" / "edit.json").read_text())
spec = {k: base[k] for k in ("theme", "brand", "width", "height", "fps", "voice_draft", "music", "pad", "subtitles", "ambient", "max_still", "sfx_pack")}
spec.update(title="How Planes Land When Pilots Can't See", mascot={"on": False}, callouts=False, callouts_numeric=False, brand_mark=False,
            pad_overrides={"h1": 0.2, "h2": 0.25, "h3": 0.3, "h4": 0.5, "s07": 0.7, "s10": 0.6},
            sub_fix={"localiser": "localizer", "caravel": "Caravelle", "glideslope": "glide slope", "heathrow's": "Heathrow's", "center line": "centerline", "auto land": "autoland", "fogg": "fog"})
spec["scenes"] = []
for sid, text, at, v, *src in S:
    v = {a: b for a, b in v.items() if b is not None}; v["at"] = at; v["zoom"] = 1.0; v.setdefault("cam", {"zoom": 1.06})
    sc = {"id": sid, "text": text, "visual": v}
    if src:
        sc["source"] = src[0]
    spec["scenes"].append(sc)

spec["thumbnail"] = {"variants": [
    {"layout": "illo", "scene": dict(type="illo", set="cockpit", props=[dict(kind="rwylights", x=0.62, y=0.38, s=1.0, alpha=150)]),
     "words": [["LANDING", "w"], ["BLIND", "y"], ["IN FOG", "w"]], "small": "100 FT AND STILL NOTHING", "pill": "y"},
    {"layout": "illo", "scene": dict(type="illo", set="fogside", people=[guy(0.1, J, "point", "surprised", 0.5, 1.0)], props=[dict(kind="jet", x=0.5, y=0.75, s=0.7)]),
     "words": [["THE", "w"], ["INVISIBLE", "y"], ["RAILS", "w"]], "small": "HOW ILS WORKS", "pill": "y"},
    {"layout": "illo", "scene": dict(type="illo", set="gate", people=[guy(0.12, J, "shrug", "worried", 0.6, 1.0)]),
     "words": [["WHY YOUR", "w"], ["FLIGHT", "w"], ["DIVERTED", "r"]], "small": "FOG, EXPLAINED", "pill": "y"},
]}
(HERE / "edit.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
print("ok", len(spec["scenes"]), "scenes,", sum(len(s["text"].split()) for s in spec["scenes"]), "words")
