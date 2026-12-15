"""Story scenes for the "What If" POV story channel (Plot Twist You). Everything is drawn in code: our own cartoon cast
(round "bean" kids with big eyes, real skin tones, hair and outfits), school/home sets, props, speech bubbles and effects.

Scene visual: {"type": "shot", "set": "cafeteria", "chars": [...], "props": [...], "bubble": {...}, "cam": {...}, "fx": [...],
               "caption": [...], "at": [...anchor words...]}

  set      one of SETS (classroom, cafeteria, hallway, bedroom, schoolfront, street, kitchen, gym, park, office, night)
           "tint": "night"|"sunset" recolours the set
  chars    [{"who": "kai", "x": 0.3, "scale": 1.0, "face": 1|-1, "expr": "happy", "pose": "wave", "talk": true,
             "from": 0.0 (walks in from this x), "fx": ["hearts"], "change": [{"at": 1, "expr": "shock", "pose": "up"}],
             "hold": "milk", "z": 0}]   who = a CAST key or an inline spec dict
  props    [{"kind": "milk", "x": 0.5, "y": 0.72, "s": 1.0, "at": 0}]  (y = fraction of height, at = appear at anchor)
  bubble   {"who": 0, "text": "Is this seat taken?", "at": 0, "kind": "say"|"think"|"shout"} (or a list of bubbles)
  cam      {"zoom": 1.15, "x": 0.5, "y": 0.45, "move": "push"|"pull"|"pan"|"still", "shake": 0}
  fx       scene-wide: "hearts", "sparkle", "gasp", "rain", "spot" (spotlight on char 0), "speed", "confetti"
  caption  big hook text: [["WHAT IF", "w"], ["SHE WAS A SPY?", "r"]] (colours w/y/r/c/p)
  title    small location card, e.g. "MONDAY · 8:02 AM"
Expressions: normal happy talk surprised shock sad cry angry smirk shy love determined scared sleepy proud worried
Poses: idle wave point hips up cross hold think facepalm shrug run sit
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from tools.explainer.anim import F, clamp, ease, appear, ET, c, mix, text

W0, H0 = 1920, 1080
INK = (34, 28, 48)
WHT = (255, 255, 255)
PINK = (255, 120, 150)
RED = (235, 70, 80)
YEL = (255, 212, 70)
CYAN = (110, 210, 255)
PURP = (170, 120, 255)
COLS = {"w": WHT, "y": YEL, "r": (255, 84, 112), "c": CYAN, "p": PURP, "g": (120, 230, 150)}

SKIN = {"1": (255, 224, 196), "2": (241, 194, 152), "3": (214, 160, 118), "4": (176, 118, 80), "5": (128, 82, 56), "6": (92, 60, 42)}

# ------------------------------------------------------------------ cast (story 01; extend per story)
CAST = {
    "kai":   dict(skin="3", hair="spiky", hair_col=(40, 30, 30), outfit="hoodie", top=(255, 196, 40), pants=(60, 80, 130), acc=None),
    "mira":  dict(skin="2", hair="long", hair_col=(30, 22, 30), outfit="jacket", top=(120, 90, 200), inner=(240, 240, 250), pants=(40, 40, 60), acc="headphones"),
    "ollie": dict(skin="1", hair="curly", hair_col=(230, 140, 60), outfit="tshirt", top=(90, 200, 140), pants=(70, 70, 90), acc="glasses"),
    "zara":  dict(skin="4", hair="puffs", hair_col=(30, 20, 20), outfit="tshirt", top=(255, 110, 150), pants=(80, 60, 120), acc=None),
    "brick": dict(skin="2", hair="buzz", hair_col=(120, 80, 40), outfit="jersey", top=(220, 60, 60), pants=(50, 50, 70), acc=None, wide=1.25),
    "mom":   dict(skin="3", hair="bun", hair_col=(50, 34, 30), outfit="sweater", top=(110, 170, 220), pants=(60, 60, 80), acc=None, adult=True),
    "dad":   dict(skin="3", hair="short", hair_col=(40, 30, 28), outfit="shirt", top=(240, 240, 240), pants=(70, 80, 100), acc="glasses", adult=True),
    "teacher": dict(skin="5", hair="short", hair_col=(30, 30, 30), outfit="cardigan", top=(170, 110, 80), inner=(240, 236, 220), pants=(60, 50, 50), acc="glasses", adult=True),
    "principal": dict(skin="1", hair="bald", hair_col=(200, 200, 200), outfit="suit", top=(60, 64, 80), pants=(50, 54, 70), acc="mustache", adult=True, wide=1.15),
    "pell":  dict(skin="2", hair="bun", hair_col=(170, 170, 176), outfit="shirt", top=(190, 180, 230), pants=(70, 70, 90), acc=None, adult=True),
    "envoy": dict(skin="5", hair="short", hair_col=(200, 200, 200), outfit="suit", top=(40, 40, 90), pants=(40, 40, 70), acc="mustache", adult=True),
    "kid1":  dict(skin="5", hair="short", hair_col=(20, 20, 20), outfit="tshirt", top=(100, 160, 255), pants=(60, 60, 80), acc=None),
    "kid2":  dict(skin="1", hair="ponytail", hair_col=(240, 200, 100), outfit="tshirt", top=(255, 160, 80), pants=(60, 80, 120), acc=None),
    "shadow": dict(skin="3", hair="spiky", hair_col=(40, 34, 60), outfit="hoodie", top=(52, 46, 76), pants=(44, 40, 64), acc=None),
    "kid3":  dict(skin="4", hair="beanie", hair_col=(30, 20, 20), outfit="hoodie", top=(120, 120, 140), pants=(50, 50, 60), acc=None),
}


# ------------------------------------------------------------------ helpers
def _rr(d, box, r, fill, outline=None, width=0):
    x0, y0, x1, y1 = box
    if x1 - x0 < 1 or y1 - y0 < 1:
        return
    d.rounded_rectangle((x0, y0, x1, y1), min(r, (x1 - x0) / 2, (y1 - y0) / 2), fill=fill, outline=outline, width=width)


def _dark(col, k=0.25):
    return mix(col, (0, 0, 0), k)


def _light(col, k=0.25):
    return mix(col, (255, 255, 255), k)


def heart(d, x, y, s, col=PINK, a=1.0):
    d.ellipse((x - s, y - s * 0.8, x, y + s * 0.1), fill=c(col, a))
    d.ellipse((x, y - s * 0.8, x + s, y + s * 0.1), fill=c(col, a))
    d.polygon([(x - s * 0.98, y - s * 0.2), (x + s * 0.98, y - s * 0.2), (x, y + s * 0.95)], fill=c(col, a))


def star(d, x, y, r, col=YEL, a=1.0, rot=0.0):
    pts = []
    for i in range(10):
        ang = rot + i * math.pi / 5 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr))
    d.polygon(pts, fill=c(col, a))


def sweat(d, x, y, s, a=1.0):
    d.polygon([(x, y - s), (x - s * 0.55, y + s * 0.2), (x + s * 0.55, y + s * 0.2)], fill=c((150, 210, 255), a))
    d.ellipse((x - s * 0.55, y - s * 0.25, x + s * 0.55, y + s * 0.75), fill=c((150, 210, 255), a))


# ------------------------------------------------------------------ character rig
def _arm_targets(pose, t, sx, sy, r, side):
    """Hand position for the arm on `side` (-1 left of screen, +1 right) given shoulder (sx, sy)."""
    down = (sx + side * r * 0.35, sy + r * 1.25)
    if pose == "wave" and side == 1:
        return (sx + r * 0.9 + math.sin(t * 9) * r * 0.25, sy - r * 1.0)
    if pose == "point" and side == 1:
        return (sx + r * 1.5, sy - r * 0.15)
    if pose == "hips":
        return (sx + side * r * 0.55, sy + r * 0.75)
    if pose == "up":
        return (sx + side * r * 0.7 + math.sin(t * 8 + side) * r * 0.08, sy - r * 1.2)
    if pose == "cross":
        return (sx - side * r * 0.55, sy + r * 0.55)
    if pose == "hold":
        return (sx - side * r * 0.2, sy + r * 0.65)
    if pose == "think" and side == 1:
        return (sx - r * 0.35, sy - r * 0.35)
    if pose == "facepalm" and side == 1:
        return (sx - r * 0.45, sy - r * 0.75)
    if pose == "shrug":
        return (sx + side * r * 1.0, sy - r * 0.05)
    if pose == "run":
        return (sx + side * r * 0.6 * math.sin(t * 14 + (0 if side > 0 else math.pi)), sy + r * 0.8)
    return down


def _hair_back(d, spec, hx, hy, r, a):
    hc = spec["hair_col"]; st = spec["hair"]
    if st == "long":
        _rr(d, (hx - r * 1.08, hy - r * 0.6, hx + r * 1.08, hy + r * 1.75), r * 0.6, c(hc, a))
    elif st == "ponytail":
        d.ellipse((hx + r * 0.75, hy - r * 0.35, hx + r * 1.35, hy + r * 1.15), fill=c(hc, a))
    elif st == "bun":
        d.ellipse((hx - r * 0.42, hy - r * 1.42, hx + r * 0.42, hy - r * 0.62), fill=c(hc, a))
    elif st == "puffs":
        for sx_ in (-1, 1):
            d.ellipse((hx + sx_ * r * 0.95 - r * 0.42, hy - r * 1.05, hx + sx_ * r * 0.95 + r * 0.42, hy - r * 0.2), fill=c(hc, a))


def _hair_front(d, spec, hx, hy, r, a):
    hc = spec["hair_col"]; st = spec["hair"]
    if st in ("short", "long", "ponytail", "bun", "puffs"):
        d.chord((hx - r * 1.02, hy - r * 1.04, hx + r * 1.02, hy + r * 0.9), 180, 360, fill=c(hc, a))
        if st == "short":
            d.polygon([(hx - r * 1.0, hy - r * 0.05), (hx - r * 0.2, hy - r * 0.5), (hx + r * 1.0, hy - r * 0.08), (hx + r * 0.95, hy - r * 0.4), (hx - r * 0.9, hy - r * 0.45)], fill=c(hc, a))
        else:  # side-swept fringe
            d.polygon([(hx - r * 1.0, hy + r * 0.05), (hx - r * 0.6, hy - r * 0.62), (hx + r * 0.55, hy - r * 0.35), (hx + r * 1.02, hy + r * 0.1), (hx + r * 0.98, hy - r * 0.5), (hx - r * 0.95, hy - r * 0.5)], fill=c(hc, a))
    elif st == "spiky":
        pts = [(hx - r * 1.05, hy - r * 0.05)]
        for i in range(7):
            u = i / 6
            pts.append((hx - r * 1.0 + u * r * 2.0, hy - r * (0.82 + 0.3 * (1 if i % 2 == 0 else 0)) - r * 0.22 * math.sin(u * math.pi)))
        pts += [(hx + r * 1.05, hy - r * 0.05), (hx + r * 0.6, hy - r * 0.48), (hx, hy - r * 0.38), (hx - r * 0.6, hy - r * 0.5)]
        d.chord((hx - r * 1.02, hy - r * 1.04, hx + r * 1.02, hy + r * 0.9), 180, 360, fill=c(hc, a))
        d.polygon(pts, fill=c(hc, a))
    elif st == "curly":
        for i in range(9):
            ang = math.pi + i * math.pi / 8
            d.ellipse((hx + math.cos(ang) * r * 0.82 - r * 0.38, hy + math.sin(ang) * r * 0.82 - r * 0.38,
                       hx + math.cos(ang) * r * 0.82 + r * 0.38, hy + math.sin(ang) * r * 0.82 + r * 0.38), fill=c(hc, a))
        d.chord((hx - r * 0.9, hy - r * 0.95, hx + r * 0.9, hy + r * 0.3), 180, 360, fill=c(hc, a))
    elif st == "buzz":
        d.chord((hx - r * 1.0, hy - r * 1.0, hx + r * 1.0, hy + r * 0.6), 190, 350, fill=c(hc, 0.85 * a))
    elif st == "beanie":
        d.chord((hx - r * 1.06, hy - r * 1.12, hx + r * 1.06, hy + r * 0.7), 180, 360, fill=c((90, 90, 110), a))
        _rr(d, (hx - r * 1.08, hy - r * 0.32, hx + r * 1.08, hy - r * 0.05), r * 0.12, c((70, 70, 90), a))
        d.ellipse((hx - r * 0.2, hy - r * 1.35, hx + r * 0.2, hy - r * 0.95), fill=c((240, 240, 250), a))


def _face(d, spec, hx, hy, r, expr, t, look, talk, a, blush=False):
    ex, ey = r * 0.4, hy + r * 0.08
    ew, eh = r * 0.27, r * 0.34
    if expr in ("surprised", "shock", "scared"):
        ew, eh = r * 0.32, r * 0.4
    blink = (t % 3.3) < 0.12 and expr not in ("happy", "love", "sleepy", "smirk")
    lx = clamp(look, -1, 1) * r * 0.08
    py = r * 0.06 if expr in ("sad", "cry", "shy", "worried") else 0
    for s_ in (-1, 1):
        cx = hx + s_ * ex
        if expr in ("happy", "proud"):
            d.arc((cx - ew, ey - eh * 0.6, cx + ew, ey + eh * 0.9), 200, 340, fill=c(INK, a), width=max(3, int(r * 0.09)))
        elif expr == "love":
            heart(d, cx, ey, r * 0.24, PINK, a)
        elif expr == "sleepy":
            d.line((cx - ew, ey + r * 0.04, cx + ew, ey + r * 0.04), fill=c(INK, a), width=max(3, int(r * 0.08)))
        elif blink:
            d.line((cx - ew, ey, cx + ew, ey), fill=c(INK, a), width=max(3, int(r * 0.08)))
        else:
            d.ellipse((cx - ew, ey - eh, cx + ew, ey + eh), fill=c(WHT, a), outline=c(INK, a), width=max(2, int(r * 0.04)))
            pr = r * (0.09 if expr in ("shock", "scared") else 0.15)
            if expr == "smirk":
                d.chord((cx - ew, ey - eh, cx + ew, ey + eh), 180, 360, fill=c(_dark(SKIN[spec["skin"]], 0.12), a))
            d.ellipse((cx + lx - pr, ey + py - pr, cx + lx + pr, ey + py + pr), fill=c(INK, a))
            d.ellipse((cx + lx - pr * 0.2 + pr * 0.35, ey + py - pr * 0.75, cx + lx + pr * 0.5, ey + py - pr * 0.1), fill=c(WHT, a))
        # brows
        bw = r * 0.22; by = ey - eh - r * 0.12
        if expr in ("angry", "determined"):
            d.line((cx - s_ * bw, by - r * 0.08, cx + s_ * bw, by + r * 0.06), fill=c(INK, a), width=max(3, int(r * 0.08)))
        elif expr in ("sad", "cry", "worried", "scared"):
            d.line((cx - s_ * bw, by + r * 0.06, cx + s_ * bw, by - r * 0.08), fill=c(INK, a), width=max(3, int(r * 0.07)))
        elif expr in ("surprised", "shock"):
            d.arc((cx - bw, by - r * 0.16, cx + bw, by + r * 0.08), 200, 340, fill=c(INK, a), width=max(3, int(r * 0.07)))
    # mouth
    my = hy + r * 0.52
    mw = r * 0.26
    if talk or expr == "talk":
        o = 0.25 + 0.75 * abs(math.sin(t * 13))
        d.ellipse((hx - mw * 0.7, my - r * 0.06, hx + mw * 0.7, my + r * 0.06 + r * 0.2 * o), fill=c((120, 40, 60), a))
    elif expr in ("happy", "love", "proud"):
        d.chord((hx - mw, my - r * 0.18, hx + mw, my + r * 0.2), 0, 180, fill=c((120, 40, 60), a))
        d.chord((hx - mw * 0.55, my + r * 0.04, hx + mw * 0.55, my + r * 0.2), 0, 180, fill=c((255, 120, 140), a))
    elif expr in ("surprised", "shock", "scared"):
        d.ellipse((hx - mw * 0.45, my - r * 0.04, hx + mw * 0.45, my + r * 0.26), fill=c((120, 40, 60), a))
    elif expr in ("sad", "cry", "worried"):
        d.arc((hx - mw * 0.8, my + r * 0.02, hx + mw * 0.8, my + r * 0.3), 200, 340, fill=c(INK, a), width=max(3, int(r * 0.07)))
    elif expr == "angry":
        d.line((hx - mw * 0.7, my + r * 0.08, hx + mw * 0.7, my + r * 0.08), fill=c(INK, a), width=max(3, int(r * 0.08)))
    elif expr == "smirk":
        d.arc((hx - mw * 0.2, my - r * 0.16, hx + mw * 1.1, my + r * 0.14), 20, 120, fill=c(INK, a), width=max(3, int(r * 0.08)))
    elif expr == "shy":
        pts = [(hx - mw * 0.7 + i * mw * 0.35, my + r * 0.08 + (r * 0.04 if i % 2 else -r * 0.02)) for i in range(5)]
        d.line(pts, fill=c(INK, a), width=max(3, int(r * 0.06)))
    elif expr == "sleepy":
        d.ellipse((hx - mw * 0.25, my, hx + mw * 0.25, my + r * 0.14), fill=c((120, 40, 60), a))
    else:  # normal, determined
        d.arc((hx - mw * 0.8, my - r * 0.14, hx + mw * 0.8, my + r * 0.14), 20, 160, fill=c(INK, a), width=max(3, int(r * 0.08)))
    if blush or expr in ("shy", "love"):
        for s_ in (-1, 1):
            d.ellipse((hx + s_ * r * 0.62 - r * 0.2, hy + r * 0.32, hx + s_ * r * 0.62 + r * 0.2, hy + r * 0.5), fill=c((255, 120, 140), 0.55 * a))
    if expr == "cry":
        for s_ in (-1, 1):
            k = (t * 1.6) % 1.0
            d.ellipse((hx + s_ * ex - r * 0.07, ey + eh + k * r * 0.5, hx + s_ * ex + r * 0.07, ey + eh + k * r * 0.5 + r * 0.16), fill=c((140, 200, 255), a))
    if expr in ("shock", "worried", "scared"):
        sweat(d, hx + r * 0.95, hy - r * 0.45, r * 0.16, a)


def _acc(d, spec, hx, hy, r, a):
    ac = spec.get("acc")
    if ac == "glasses":
        for s_ in (-1, 1):
            d.ellipse((hx + s_ * r * 0.4 - r * 0.3, hy + r * 0.08 - r * 0.3, hx + s_ * r * 0.4 + r * 0.3, hy + r * 0.08 + r * 0.3), outline=c(INK, a), width=max(3, int(r * 0.07)))
        d.line((hx - r * 0.1, hy + r * 0.04, hx + r * 0.1, hy + r * 0.04), fill=c(INK, a), width=max(3, int(r * 0.06)))
    elif ac == "headphones":
        d.arc((hx - r * 1.08, hy - r * 1.12, hx + r * 1.08, hy + r * 0.9), 190, 350, fill=c((240, 240, 250), a), width=max(4, int(r * 0.12)))
        for s_ in (-1, 1):
            _rr(d, (hx + s_ * r * 1.0 - r * 0.18, hy - r * 0.1, hx + s_ * r * 1.0 + r * 0.18, hy + r * 0.38), r * 0.1, c((240, 240, 250), a))
    elif ac == "mustache":
        for s_ in (-1, 1):
            d.ellipse((hx + s_ * r * 0.22 - r * 0.24, hy + r * 0.32, hx + s_ * r * 0.22 + r * 0.24, hy + r * 0.48), fill=c((200, 200, 200), a))
    elif ac == "cap":
        d.chord((hx - r * 1.04, hy - r * 1.1, hx + r * 1.04, hy + r * 0.6), 180, 360, fill=c(spec.get("cap_col", (240, 80, 80)), a))
        _rr(d, (hx - r * 0.2, hy - r * 0.32, hx + r * 1.45, hy - r * 0.15), r * 0.08, c(_dark(spec.get("cap_col", (240, 80, 80))), a))
    elif ac == "crown":
        d.polygon([(hx - r * 0.5, hy - r * 0.9), (hx - r * 0.5, hy - r * 1.35), (hx - r * 0.25, hy - r * 1.1), (hx, hy - r * 1.45), (hx + r * 0.25, hy - r * 1.1), (hx + r * 0.5, hy - r * 1.35), (hx + r * 0.5, hy - r * 0.9)], fill=c(YEL, a))


def draw_char(img, spec, x, base, h, t, expr="normal", pose="idle", face=1, talk=False, a=1.0, walk=False, look=0.0, hold=None, blush=False):
    """Draw one cast member with feet at (x, base), total height ~h. face=-1 mirrors."""
    adult = spec.get("adult")
    h = h * (1.18 if adult else 1.0)
    pad = int(h * 0.75)
    lay = Image.new("RGBA", (pad * 2, int(h * 1.35)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    cx, by = pad, lay.height - 4
    bob = math.sin(t * (12 if walk else 2.4)) * h * (0.018 if walk else 0.006)
    if pose == "up" or expr == "shock":
        bob -= abs(math.sin(t * 6)) * h * 0.01
    r = h * (0.2 if adult else 0.235)
    wide = spec.get("wide", 1.0)
    leg_h = h * (0.22 if adult else 0.16)
    hy = by - h + r + bob
    body_top = hy + r * 0.82
    body_bot = by - leg_h + bob
    bw = r * 0.9 * wide
    skin = SKIN[spec["skin"]]
    top = spec["top"]; pants = spec.get("pants", (60, 60, 80))
    # legs
    sw = math.sin(t * 12) * r * 0.18 if walk or pose == "run" else 0
    if spec.get("outfit") == "dress":
        d.polygon([(cx - bw * 0.8, body_bot - r * 0.4), (cx + bw * 0.8, body_bot - r * 0.4), (cx + bw * 1.15, body_bot + leg_h * 0.45), (cx - bw * 1.15, body_bot + leg_h * 0.45)], fill=c(top, a))
    for s_ in (-1, 1):
        lx = cx + s_ * bw * 0.42 + s_ * sw
        _rr(d, (lx - r * 0.22, body_bot - r * 0.2, lx + r * 0.22, by - r * 0.1), r * 0.12, c(pants if spec.get("outfit") != "dress" else skin, a))
        _rr(d, (lx - r * 0.3, by - r * 0.22, lx + r * 0.36 * 1, by + 2), r * 0.12, c((40, 40, 52), a))
    # hair behind
    _hair_back(d, spec, cx, hy, r, a)
    # body / outfit
    oc = top
    _rr(d, (cx - bw, body_top, cx + bw, body_bot + r * 0.05), r * 0.45, c(oc, a), outline=c(_dark(oc, 0.35), a), width=max(2, int(r * 0.05)))
    of = spec.get("outfit")
    if of == "hoodie":
        d.chord((cx - r * 0.7, body_top - r * 0.12, cx + r * 0.7, body_top + r * 0.55), 0, 180, fill=c(_dark(oc, 0.15), a))
        _rr(d, (cx - bw * 0.55, body_bot - r * 0.6, cx + bw * 0.55, body_bot - r * 0.2), r * 0.15, c(_dark(oc, 0.1), a))
        for s_ in (-1, 1):
            d.line((cx + s_ * r * 0.2, body_top + r * 0.3, cx + s_ * r * 0.22, body_top + r * 0.75), fill=c(WHT, a), width=max(2, int(r * 0.05)))
    elif of in ("jacket", "cardigan"):
        inner = spec.get("inner", (240, 240, 240))
        d.polygon([(cx - r * 0.3, body_top + r * 0.05), (cx + r * 0.3, body_top + r * 0.05), (cx + r * 0.18, body_bot), (cx - r * 0.18, body_bot)], fill=c(inner, a))
    elif of == "suit":
        d.polygon([(cx - r * 0.3, body_top + r * 0.05), (cx + r * 0.3, body_top + r * 0.05), (cx, body_top + r * 0.9)], fill=c(WHT, a))
        d.polygon([(cx - r * 0.08, body_top + r * 0.15), (cx + r * 0.08, body_top + r * 0.15), (cx + r * 0.1, body_top + r * 0.8), (cx, body_top + r * 0.95), (cx - r * 0.1, body_top + r * 0.8)], fill=c(RED, a))
    elif of == "jersey":
        for k in (0.35, 0.6):
            d.rectangle((cx - bw, body_top + (body_bot - body_top) * k, cx + bw, body_top + (body_bot - body_top) * k + r * 0.14), fill=c(WHT, a))
    elif of == "shirt":
        d.polygon([(cx - r * 0.25, body_top), (cx + r * 0.25, body_top), (cx, body_top + r * 0.3)], fill=c(_dark(oc, 0.1), a))
        d.line((cx, body_top + r * 0.3, cx, body_bot), fill=c(_dark(oc, 0.15), a), width=max(2, int(r * 0.04)))
    elif of == "sweater":
        for k in range(3):
            d.line((cx - bw * 0.8, body_top + r * (0.5 + 0.35 * k), cx + bw * 0.8, body_top + r * (0.5 + 0.35 * k)), fill=c(_light(oc, 0.2), a), width=max(2, int(r * 0.05)))
    # arms
    sy = body_top + r * 0.3
    for s_ in (-1, 1):
        sx = cx + s_ * bw * 0.86
        hx_, hy_ = _arm_targets(pose, t, sx, sy, r, s_)
        d.line((sx, sy, hx_, hy_), fill=c(oc, a), width=max(4, int(r * 0.34)))
        d.ellipse((sx - r * 0.17, sy - r * 0.17, sx + r * 0.17, sy + r * 0.17), fill=c(oc, a))
        d.ellipse((hx_ - r * 0.17, hy_ - r * 0.17, hx_ + r * 0.17, hy_ + r * 0.17), fill=c(skin, a))
    if hold:
        draw_prop(d, hold, cx + r * 0.05, sy + r * 0.62, r * 0.55, t, a)
    # head
    d.ellipse((cx - r, hy - r, cx + r, hy + r), fill=c(skin, a), outline=c(_dark(skin, 0.3), a), width=max(2, int(r * 0.04)))
    for s_ in (-1, 1):  # ears
        d.ellipse((cx + s_ * r * 0.95 - r * 0.16, hy - r * 0.05, cx + s_ * r * 0.95 + r * 0.16, hy + r * 0.3), fill=c(skin, a))
    _hair_front(d, spec, cx, hy, r, a)
    _face(d, spec, cx, hy, r, expr, t, look, talk, a, blush)
    _acc(d, spec, cx, hy, r, a)
    if pose == "facepalm":  # hand over the face again on top
        d.ellipse((cx - r * 0.62, hy - r * 0.05, cx - r * 0.18, hy + r * 0.38), fill=c(skin, a))
    if face < 0:
        lay = lay.transpose(Image.FLIP_LEFT_RIGHT)
    # soft shadow
    sh = ImageDraw.Draw(img, "RGBA")
    sh.ellipse((x - r * 1.1, base - r * 0.12, x + r * 1.1, base + r * 0.12), fill=(0, 0, 0, int(60 * a)))
    img.alpha_composite(lay, (int(x - pad), int(base - lay.height + 4)))
    return hy - (by - base) + base - base, r  # head y relative is not needed by callers except bubbles


def head_pos(x, base, h, adult=False):
    h = h * (1.18 if adult else 1.0)
    r = h * (0.2 if adult else 0.235)
    return x, base - h + r, r


# ------------------------------------------------------------------ props
def draw_prop(d, kind, x, y, s, t=0.0, a=1.0, **kw):
    ink = c(INK, a)
    if kind == "crown":
        pts = [(x - s * 0.6, y), (x - s * 0.6, y - s * 0.6), (x - s * 0.3, y - s * 0.25), (x, y - s * 0.75), (x + s * 0.3, y - s * 0.25), (x + s * 0.6, y - s * 0.6), (x + s * 0.6, y)]
        d.polygon(pts, fill=c(YEL, a), outline=ink, width=max(3, int(s * 0.07)))
        for gx, gc in ((-0.3, RED), (0, CYAN), (0.3, RED)):
            d.ellipse((x + gx * s - s * 0.08, y - s * 0.18, x + gx * s + s * 0.08, y - s * 0.02), fill=c(gc, a), outline=ink, width=2)
    elif kind == "limo":  # long black car, facing right; y = ground
        L = s * 6
        _rr(d, (x - L / 2, y - s * 1.0, x + L / 2, y - s * 0.25), s * 0.2, c((24, 24, 30), a))
        _rr(d, (x - L * 0.32, y - s * 1.45, x + L * 0.26, y - s * 0.9), s * 0.25, c((30, 30, 38), a))
        for i in range(4):
            wx = x - L * 0.28 + i * L * 0.13
            _rr(d, (wx, y - s * 1.35, wx + L * 0.1, y - s * 0.98), s * 0.06, c((140, 170, 200), a))
        for wx in (x - L * 0.33, x + L * 0.33):
            d.ellipse((wx - s * 0.32, y - s * 0.6, wx + s * 0.32, y + s * 0.04), fill=c((20, 20, 24), a), outline=c((120, 120, 130), a), width=max(3, int(s * 0.08)))
        d.ellipse((x + L / 2 - s * 0.2, y - s * 0.85, x + L / 2 - s * 0.02, y - s * 0.65), fill=c(YEL, a))
        flag = kw.get("flag", True)
        if flag:  # small royal pennant on the front
            d.line((x + L * 0.42, y - s * 1.0, x + L * 0.42, y - s * 1.6), fill=c((200, 200, 200), a), width=4)
            d.polygon([(x + L * 0.42, y - s * 1.6), (x + L * 0.42 + s * 0.5, y - s * 1.45), (x + L * 0.42, y - s * 1.3)], fill=c(PURP, a))
    elif kind == "pot":  # big cooking pot with steam
        _rr(d, (x - s * 0.8, y - s * 0.9, x + s * 0.8, y), s * 0.12, c((170, 176, 190), a), ink, max(3, int(s * 0.06)))
        _rr(d, (x - s * 0.9, y - s * 1.0, x + s * 0.9, y - s * 0.85), s * 0.06, c((140, 146, 160), a), ink, max(3, int(s * 0.06)))
        for k in range(3):
            ph = (t * 0.5 + k / 3) % 1.0
            sx = x + (k - 1) * s * 0.4 + math.sin(t * 2 + k) * s * 0.08
            d.ellipse((sx - s * 0.15, y - s * 1.2 - ph * s * 0.9 - s * 0.15, sx + s * 0.15, y - s * 1.2 - ph * s * 0.9 + s * 0.15), fill=c(WHT, a * (1 - ph) * 0.8))
    elif kind == "locket":
        d.line((x - s * 0.3, y - s * 0.7, x, y - s * 0.25, x + s * 0.3, y - s * 0.7), fill=c(YEL, a), width=4)
        d.ellipse((x - s * 0.28, y - s * 0.3, x + s * 0.28, y + s * 0.3), fill=c(YEL, a), outline=ink, width=3)
        draw_prop(d, "crown", x, y + s * 0.12, s * 0.28, t, a)
    elif kind == "counter":  # serving counter (drawn in front of the characters with "front": true); w = width in px factor
        Wd = s * kw.get("w", 8)
        _rr(d, (x - Wd / 2, y - s * 1.6, x + Wd / 2, y + s * 2), s * 0.08, c((180, 186, 198), a), ink, max(3, int(s * 0.06)))
        _rr(d, (x - Wd / 2 - s * 0.1, y - s * 1.75, x + Wd / 2 + s * 0.1, y - s * 1.5), s * 0.06, c((210, 214, 224), a), ink, max(3, int(s * 0.06)))
        n = int(Wd // (s * 1.6))
        for i in range(n):
            px = x - Wd / 2 + s * 0.25 + i * s * 1.6
            col = [(240, 200, 90), (200, 90, 70), (120, 180, 90), (240, 230, 200)][i % 4]
            _rr(d, (px, y - s * 1.95, px + s * 1.3, y - s * 1.65), s * 0.05, c(col, a), ink, 2)
        for i in range(int(Wd // (s * 1.2))):
            d.line((x - Wd / 2 + s * 0.6 + i * s * 1.2, y - s * 1.2, x - Wd / 2 + s * 0.6 + i * s * 1.2, y + s * 1.8), fill=c((160, 166, 178), a), width=3)
    elif kind == "sign":  # wall sign with text
        txt = kw.get("text", "SIGN"); f = F(int(s * 0.5), "Black")
        tw = f.getlength(txt)
        _rr(d, (x - tw / 2 - s * 0.4, y - s * 0.5, x + tw / 2 + s * 0.4, y + s * 0.5), s * 0.12, c(tuple(kw.get("bg", (250, 250, 250))), a), ink, max(3, int(s * 0.06)))
        d.text((x, y), txt, font=f, fill=c(tuple(kw.get("fg", RED)), a), anchor="mm")
    elif kind == "milk":
        _rr(d, (x - s * 0.35, y - s * 0.6, x + s * 0.35, y + s * 0.5), s * 0.06, c((250, 250, 255), a))
        d.polygon([(x - s * 0.35, y - s * 0.6), (x, y - s * 0.95), (x + s * 0.35, y - s * 0.6)], fill=c((230, 230, 240), a))
        _rr(d, (x - s * 0.35, y - s * 0.25, x + s * 0.35, y + s * 0.1), 2, c((140, 90, 60), a))
    elif kind == "phone":
        _rr(d, (x - s * 0.32, y - s * 0.6, x + s * 0.32, y + s * 0.6), s * 0.1, c((30, 30, 40), a))
        _rr(d, (x - s * 0.26, y - s * 0.5, x + s * 0.26, y + s * 0.48), s * 0.06, c((120, 200, 255), a))
    elif kind == "book":
        _rr(d, (x - s * 0.5, y - s * 0.35, x + s * 0.5, y + s * 0.35), s * 0.05, c((200, 70, 70), a))
        d.line((x, y - s * 0.35, x, y + s * 0.35), fill=c((140, 40, 40), a), width=3)
    elif kind == "letter":
        _rr(d, (x - s * 0.55, y - s * 0.35, x + s * 0.55, y + s * 0.35), s * 0.04, c((255, 245, 230), a))
        d.line((x - s * 0.55, y - s * 0.35, x, y + s * 0.05, x + s * 0.55, y - s * 0.35), fill=c((220, 200, 180), a), width=3)
        heart(d, x, y + s * 0.05, s * 0.16, RED, a)
    elif kind == "trophy":
        d.chord((x - s * 0.45, y - s * 0.8, x + s * 0.45, y + s * 0.1), 0, 180, fill=c(YEL, a))
        _rr(d, (x - s * 0.08, y - s * 0.4, x + s * 0.08, y + s * 0.3), 2, c(YEL, a))
        _rr(d, (x - s * 0.35, y + s * 0.3, x + s * 0.35, y + s * 0.45), 3, c((180, 140, 40), a))
    elif kind == "controller":
        _rr(d, (x - s * 0.7, y - s * 0.3, x + s * 0.7, y + s * 0.3), s * 0.28, c((50, 50, 70), a))
        d.ellipse((x + s * 0.3, y - s * 0.12, x + s * 0.46, y + s * 0.04), fill=c(RED, a))
        d.ellipse((x + s * 0.12, y - s * 0.02, x + s * 0.28, y + s * 0.14), fill=c(CYAN, a))
        d.line((x - s * 0.5, y, x - s * 0.2, y), fill=c(WHT, a), width=4); d.line((x - s * 0.35, y - s * 0.15, x - s * 0.35, y + s * 0.15), fill=c(WHT, a), width=4)
    elif kind == "pizza":
        d.polygon([(x - s * 0.5, y - s * 0.4), (x + s * 0.5, y - s * 0.4), (x, y + s * 0.6)], fill=c((250, 200, 90), a))
        for px, py in ((-0.15, -0.15), (0.15, -0.2), (0, 0.15)):
            d.ellipse((x + px * s - s * 0.08, y + py * s - s * 0.08, x + px * s + s * 0.08, y + py * s + s * 0.08), fill=c((200, 60, 50), a))
    elif kind == "gift":
        _rr(d, (x - s * 0.45, y - s * 0.35, x + s * 0.45, y + s * 0.45), 4, c((120, 200, 255), a))
        d.rectangle((x - s * 0.08, y - s * 0.35, x + s * 0.08, y + s * 0.45), fill=c(RED, a))
        d.ellipse((x - s * 0.3, y - s * 0.6, x, y - s * 0.3), outline=c(RED, a), width=4); d.ellipse((x, y - s * 0.6, x + s * 0.3, y - s * 0.3), outline=c(RED, a), width=4)
    elif kind == "laptop":
        _rr(d, (x - s * 0.7, y - s * 0.75, x + s * 0.7, y + s * 0.05), s * 0.06, c((60, 64, 80), a))
        _rr(d, (x - s * 0.62, y - s * 0.68, x + s * 0.62, y - s * 0.02), s * 0.04, c((90, 200, 255), a))
        _rr(d, (x - s * 0.85, y + s * 0.05, x + s * 0.85, y + s * 0.15), s * 0.05, c((150, 154, 170), a))
    elif kind == "tray":
        _rr(d, (x - s * 0.8, y - s * 0.1, x + s * 0.8, y + s * 0.1), s * 0.06, c((220, 120, 80), a))
        d.ellipse((x - s * 0.5, y - s * 0.35, x - s * 0.05, y - s * 0.05), fill=c((250, 230, 120), a))
        _rr(d, (x + s * 0.1, y - s * 0.4, x + s * 0.4, y - s * 0.08), 3, c((250, 250, 255), a))
    elif kind == "medal":
        d.polygon([(x - s * 0.2, y - s * 0.8), (x + s * 0.2, y - s * 0.8), (x + s * 0.1, y - s * 0.2), (x - s * 0.1, y - s * 0.2)], fill=c(RED, a))
        d.ellipse((x - s * 0.3, y - s * 0.3, x + s * 0.3, y + s * 0.3), fill=c(YEL, a))
    elif kind == "dog":  # sitting dog, facing right (face=-1 flips); tail wags with t; "talk": mouth moves; y = ground
        fc = kw.get("face", 1); col = c(tuple(kw.get("col", (214, 160, 90))), a); dk = c(_dark(tuple(kw.get("col", (214, 160, 90))), 0.3), a)
        X = lambda u: x + fc * u * s
        wag = math.sin(t * 14) * 0.35 * kw.get("wag", 1.0)
        tx, ty = X(-0.75), y - s * 0.45
        d.line([(X(-0.55), y - s * 0.35), (tx, ty), (tx + fc * math.sin(wag) * s * 0.4 - fc * s * 0.1, ty - math.cos(wag) * s * 0.45)], fill=dk, width=max(4, int(s * 0.14)), joint="curve")
        d.ellipse((X(-0.7) if fc > 0 else X(0.3), y - s * 1.0, X(0.3) if fc > 0 else X(-0.7), y), fill=col, outline=ink, width=max(3, int(s * 0.06)))
        bob = math.sin(t * 3) * s * 0.03
        hx, hy = X(0.35), y - s * 1.15 + bob; R = s * 0.42
        d.ellipse((hx - R, hy - R, hx + R, hy + R), fill=col, outline=ink, width=max(3, int(s * 0.06)))
        for ex in (-0.32, 0.22):
            ox = hx + fc * ex * s
            d.ellipse((ox - s * 0.14, hy - s * 0.42, ox + s * 0.14, hy + s * 0.05), fill=dk, outline=ink, width=max(2, int(s * 0.04)))
        sx_ = hx + fc * R * 0.75
        d.ellipse((sx_ - s * 0.22, hy - s * 0.02, sx_ + s * 0.22, hy + s * 0.3), fill=c((240, 220, 190), a), outline=ink, width=max(2, int(s * 0.04)))
        d.ellipse((sx_ + fc * s * 0.1 - s * 0.07, hy, sx_ + fc * s * 0.1 + s * 0.07, hy + s * 0.1), fill=ink)
        for ex in (-0.05, 0.2):
            ox = hx + fc * ex * s
            d.ellipse((ox - s * 0.06, hy - s * 0.16, ox + s * 0.06, hy - s * 0.02), fill=ink)
        mo = abs(math.sin(t * 9)) * s * 0.1 if kw.get("talk") else s * 0.02
        d.ellipse((sx_ - s * 0.1, hy + s * 0.2, sx_ + s * 0.1, hy + s * 0.22 + mo), fill=c((120, 40, 50), a))
        if kw.get("collar", True):
            d.line([(hx - s * 0.3, hy + R * 0.85), (hx + s * 0.3, hy + R * 0.85)], fill=c(RED, a), width=max(4, int(s * 0.09)))
    elif kind == "door":  # standalone door; opens from t >= "open_t" over 1.5 s (or fixed "open" 0-1); glow behind; "knock" list of times shakes it
        w, h = s * 1.4, s * 2.8
        op = kw.get("open", 0.0)
        if kw.get("open_t") is not None:
            op = max(op, clamp((t - kw["open_t"]) / 1.5))
        sh = 0.0
        for kt in kw.get("knock", []):
            if 0 <= t - kt < 0.45:
                sh = math.sin((t - kt) * 60) * s * 0.04
        x0, y0 = x - w / 2 + sh, y - h
        d.rectangle((x0 - s * 0.12, y0 - s * 0.12, x0 + w + s * 0.12, y), fill=c((120, 84, 60), a), outline=ink, width=max(3, int(s * 0.06)))
        gl = tuple(kw.get("glow", (255, 236, 150)))
        d.rectangle((x0, y0, x0 + w, y), fill=c(gl, a))
        for i in range(6):  # light rays leaking out
            if op > 0 and (t * 2 + i) % 3 < 2:
                yy = y0 + h * (i + 0.5) / 6
                d.line([(x0 + w, yy), (x0 + w + s * 0.8 * op, yy + (i - 2.5) * s * 0.12)], fill=c(_light(gl, 0.4), a * 0.8 * op), width=max(2, int(s * 0.05)))
        pw = w * (1 - 0.85 * op)  # door panel swings open (gets narrower)
        d.rectangle((x0, y0, x0 + pw, y), fill=c(tuple(kw.get("col", (170, 70, 70))), a), outline=ink, width=max(3, int(s * 0.06)))
        if pw > w * 0.4:
            for py0, py1 in ((0.08, 0.45), (0.55, 0.92)):
                _rr(d, (x0 + pw * 0.15, y0 + h * py0, x0 + pw * 0.85, y0 + h * py1), s * 0.05, None, outline=c(_dark(tuple(kw.get("col", (170, 70, 70))), 0.3), a), width=max(2, int(s * 0.05)))
            d.ellipse((x0 + pw * 0.78, y0 + h * 0.5, x0 + pw * 0.9, y0 + h * 0.56), fill=c(YEL, a), outline=ink, width=2)
    elif kind == "bigscreen":
        _rr(d, (x - s * 2.2, y - s * 1.3, x + s * 2.2, y + s * 1.1), s * 0.1, c((30, 30, 44), a))
        _rr(d, (x - s * 2.05, y - s * 1.15, x + s * 2.05, y + s * 0.95), s * 0.06, c((70, 40, 140), a))


# ------------------------------------------------------------------ sets (cached static backgrounds)
_SET = {}


def _sky(d, w, h, top, bot, y1):
    for i in range(int(y1)):
        d.line((0, i, w, i), fill=mix(top, bot, i / max(1, y1)) + (255,))


def _window(d, x0, y0, x1, y1, sky=((150, 210, 255), (210, 240, 255)), frame=(250, 250, 250)):
    _rr(d, (x0 - 10, y0 - 10, x1 + 10, y1 + 10), 8, frame + (255,))
    for i in range(int(y0), int(y1)):
        d.line((x0, i, x1, i), fill=mix(sky[0], sky[1], (i - y0) / max(1, y1 - y0)) + (255,))
    d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=frame + (255,), width=10)
    d.ellipse((x0 + (x1 - x0) * 0.15, y0 + (y1 - y0) * 0.55, x0 + (x1 - x0) * 0.55, y0 + (y1 - y0) * 0.95), fill=(120, 200, 120, 255))


class InkDraw(ImageDraw.ImageDraw):
    """ImageDraw that gives every sizeable filled shape a thick ink outline (the box-head "illo" look).
    Sides lying on the canvas edge get no line; small details, lines and text are left as they are."""
    INK_W = 6
    MIN = 26

    def _big(self, xy):
        try:
            if len(xy) == 4 and not isinstance(xy[0], (tuple, list)):
                x0, y0, x1, y1 = xy
            else:
                pts = [tuple(q) for q in xy]
                x0, x1 = min(q[0] for q in pts), max(q[0] for q in pts); y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
            return (x1 - x0 >= self.MIN and y1 - y0 >= self.MIN), (x0, y0, x1, y1)
        except Exception:
            return False, None

    def _ok(self, kw):
        f = kw.get("fill")
        return kw.get("outline") is None and f is not None and (len(f) < 4 or f[3] > 200)

    def rectangle(self, xy, fill=None, outline=None, width=1):
        big, b = self._big(xy)
        if outline is None and fill is not None and big and (len(fill) < 4 or fill[3] > 200):
            super().rectangle(xy, fill=fill)
            W_, H_ = self.im.size
            x0, y0, x1, y1 = b; w = self.INK_W
            for on, seg in ((x0 > 1, (x0, y0, x0, y1)), (x1 < W_ - 1, (x1, y0, x1, y1)), (y0 > 1, (x0, y0, x1, y0)), (y1 < H_ - 1, (x0, y1, x1, y1))):
                if on:
                    super().line(seg, fill=(28, 26, 34, 255), width=w)
            return
        super().rectangle(xy, fill=fill, outline=outline, width=width)

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1, **kw):
        big, _ = self._big(xy)
        if outline is None and fill is not None and big and (len(fill) < 4 or fill[3] > 200):
            outline, width = (28, 26, 34, 255), self.INK_W
        super().rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width, **kw)

    def ellipse(self, xy, fill=None, outline=None, width=1):
        big, _ = self._big(xy)
        if outline is None and fill is not None and big and (len(fill) < 4 or fill[3] > 200):
            outline, width = (28, 26, 34, 255), self.INK_W
        super().ellipse(xy, fill=fill, outline=outline, width=width)

    def polygon(self, xy, fill=None, outline=None, width=1):
        big, _ = self._big(xy)
        if outline is None and fill is not None and big and (len(fill) < 4 or fill[3] > 200):
            outline, width = (28, 26, 34, 255), self.INK_W
        super().polygon(xy, fill=fill, outline=outline, width=width)

    def chord(self, xy, start, end, fill=None, outline=None, width=1):
        big, _ = self._big(xy)
        if outline is None and fill is not None and big and (len(fill) < 4 or fill[3] > 200):
            outline, width = (28, 26, 34, 255), self.INK_W
        super().chord(xy, start, end, fill=fill, outline=outline, width=width)


def build_set(name, w=W0, h=H0, ink=False):
    key = (name, w, h, ink)
    if key in _SET:
        return _SET[key]
    img = Image.new("RGBA", (w, h), (0, 0, 0, 255)); d = InkDraw(img, "RGBA") if ink else ImageDraw.Draw(img, "RGBA")
    fy = h * 0.74  # floor line
    if name == "classroom":
        d.rectangle((0, 0, w, fy), fill=(250, 226, 170, 255))
        d.rectangle((0, fy, w, h), fill=(196, 140, 96, 255))
        for i in range(0, w, 120):
            d.line((i, fy, i - 80, h), fill=(180, 124, 82, 255), width=3)
        _rr(d, (w * 0.28, h * 0.12, w * 0.72, h * 0.5), 10, (60, 100, 80, 255), outline=(150, 100, 60, 255), width=14)
        d.text((w * 0.34, h * 0.2), "2 + 2 = ?", font=F(60, "Bold"), fill=(240, 240, 230, 200))
        for x0 in (w * 0.03, w * 0.82):
            _window(d, x0, h * 0.12, x0 + w * 0.15, h * 0.48)
        d.ellipse((w * 0.765, h * 0.06, w * 0.81, h * 0.14), fill=(255, 255, 255, 255), outline=(60, 60, 60, 255), width=5)
        d.line((w * 0.7875, h * 0.1, w * 0.7875, h * 0.07), fill=(60, 60, 60, 255), width=4); d.line((w * 0.7875, h * 0.1, w * 0.802, h * 0.1), fill=(60, 60, 60, 255), width=4)
        for k in range(4):
            dx = w * (0.08 + k * 0.24)
            _rr(d, (dx, fy + h * 0.06, dx + w * 0.16, fy + h * 0.1), 6, (210, 170, 120, 255))
            d.rectangle((dx + 14, fy + h * 0.1, dx + 24, h), fill=(120, 120, 130, 255)); d.rectangle((dx + w * 0.16 - 24, fy + h * 0.1, dx + w * 0.16 - 14, h), fill=(120, 120, 130, 255))
    elif name == "cafeteria":
        d.rectangle((0, 0, w, fy), fill=(206, 232, 236, 255))
        d.rectangle((0, fy, w, h), fill=(232, 222, 206, 255))
        for i in range(0, w, 160):
            for j in range(int(fy), h, 80):
                if (i // 160 + j // 80) % 2 == 0:
                    d.rectangle((i, j, i + 160, j + 80), fill=(214, 202, 184, 255))
        for k in range(4):
            _window(d, w * (0.05 + k * 0.24), h * 0.1, w * (0.19 + k * 0.24), h * 0.42)
        _rr(d, (w * 0.0, h * 0.5, w * 1.0, h * 0.56), 0, (120, 170, 190, 255))
        d.text((w * 0.5, h * 0.06), "CAFETERIA", font=F(40, "Black"), fill=(90, 140, 160, 255), anchor="mm")
    elif name == "hallway":
        d.rectangle((0, 0, w, fy), fill=(236, 230, 214, 255))
        d.rectangle((0, fy, w, h), fill=(190, 196, 206, 255))
        for i in range(0, w, 70):
            d.line((i, fy, i, h), fill=(176, 182, 194, 255), width=2)
        cols = [(80, 140, 220), (90, 150, 230)]
        for k in range(16):
            x0 = k * w / 16
            _rr(d, (x0 + 4, h * 0.2, x0 + w / 16 - 4, fy), 4, cols[k % 2] + (255,))
            for v in range(3):
                d.line((x0 + 20, h * 0.26 + v * 12, x0 + w / 16 - 20, h * 0.26 + v * 12), fill=(50, 100, 170, 255), width=4)
            d.rectangle((x0 + w / 16 - 22, h * 0.45, x0 + w / 16 - 14, h * 0.5), fill=(220, 220, 230, 255))
        _rr(d, (w * 0.7, h * 0.05, w * 0.95, h * 0.15), 10, (255, 255, 255, 255))
        d.text((w * 0.825, h * 0.1), "BE KIND :)", font=F(38, "Black"), fill=(240, 90, 110, 255), anchor="mm")
    elif name == "bedroom":
        d.rectangle((0, 0, w, fy), fill=(170, 180, 240, 255))
        d.rectangle((0, fy, w, h), fill=(150, 110, 90, 255))
        _window(d, w * 0.6, h * 0.12, w * 0.85, h * 0.45)
        _rr(d, (w * 0.05, h * 0.55, w * 0.42, fy + 40), 30, (90, 70, 130, 255))
        _rr(d, (w * 0.03, h * 0.45, w * 0.1, fy + 40), 20, (110, 80, 60, 255))
        _rr(d, (w * 0.08, h * 0.52, w * 0.18, h * 0.6), 20, (250, 250, 255, 255))
        _rr(d, (w * 0.18, h * 0.6, w * 0.42, h * 0.72), 18, (255, 180, 80, 255))
        _rr(d, (w * 0.25, h * 0.14, w * 0.4, h * 0.36), 6, (255, 110, 150, 255))
        star(d, w * 0.325, h * 0.25, 46, YEL)
    elif name == "schoolfront":
        _sky(d, w, h, (120, 190, 255), (200, 235, 255), fy)
        _rr(d, (w * 0.12, h * 0.18, w * 0.88, fy), 0, (220, 120, 90, 255))
        d.polygon([(w * 0.42, h * 0.18), (w * 0.5, h * 0.06), (w * 0.58, h * 0.18)], fill=(200, 100, 80, 255))
        _rr(d, (w * 0.3, h * 0.08, w * 0.7, h * 0.16), 10, (255, 255, 255, 255))
        d.text((w * 0.5, h * 0.12), "MAPLE GROVE MIDDLE", font=F(40, "Black"), fill=(200, 80, 70, 255), anchor="mm")
        for k in range(6):
            for j in range(2):
                _window(d, w * (0.16 + k * 0.12), h * (0.24 + j * 0.2), w * (0.24 + k * 0.12), h * (0.36 + j * 0.2), frame=(240, 240, 240))
        _rr(d, (w * 0.45, h * 0.55, w * 0.55, fy), 6, (120, 70, 50, 255))
        d.rectangle((0, fy, w, h), fill=(150, 200, 110, 255))
        d.polygon([(w * 0.44, h), (w * 0.47, fy), (w * 0.53, fy), (w * 0.56, h)], fill=(200, 196, 186, 255))
        for tx in (w * 0.05, w * 0.95):
            d.rectangle((tx - 14, h * 0.45, tx + 14, fy), fill=(120, 80, 50, 255))
            d.ellipse((tx - 110, h * 0.25, tx + 110, h * 0.52), fill=(90, 170, 90, 255))
    elif name == "street":
        _sky(d, w, h, (130, 200, 255), (220, 240, 255), fy)
        cols = [(250, 200, 140), (170, 210, 240), (240, 160, 170), (190, 230, 170)]
        for k in range(5):
            x0 = w * (k * 0.21 - 0.02)
            _rr(d, (x0, h * 0.32, x0 + w * 0.18, fy), 0, cols[k % 4] + (255,))
            d.polygon([(x0 - 20, h * 0.32), (x0 + w * 0.09, h * 0.14), (x0 + w * 0.18 + 20, h * 0.32)], fill=(170, 80, 70, 255))
            _window(d, x0 + w * 0.02, h * 0.4, x0 + w * 0.08, h * 0.52)
            _rr(d, (x0 + w * 0.11, h * 0.5, x0 + w * 0.16, fy), 4, (110, 70, 50, 255))
        d.rectangle((0, fy, w, h), fill=(110, 110, 120, 255))
        d.rectangle((0, fy, w, fy + 30), fill=(200, 200, 205, 255))
        for i in range(0, w, 200):
            d.rectangle((i, h * 0.9, i + 100, h * 0.91), fill=(250, 230, 120, 255))
    elif name == "kitchen":
        d.rectangle((0, 0, w, fy), fill=(250, 240, 210, 255))
        for i in range(0, w, 60):
            d.line((i, h * 0.35, i, h * 0.55), fill=(230, 220, 190, 255), width=2)
        d.rectangle((0, fy, w, h), fill=(210, 180, 140, 255))
        _rr(d, (0, h * 0.55, w, fy), 0, (120, 170, 160, 255))
        _rr(d, (0, h * 0.53, w, h * 0.56), 0, (240, 240, 240, 255))
        _window(d, w * 0.4, h * 0.1, w * 0.6, h * 0.35)
        _rr(d, (w * 0.78, h * 0.12, w * 0.95, fy), 10, (230, 235, 240, 255))
        d.line((w * 0.79, h * 0.4, w * 0.94, h * 0.4), fill=(190, 196, 206, 255), width=5)
        _rr(d, (w * 0.3, fy + h * 0.04, w * 0.7, fy + h * 0.08), 8, (170, 120, 80, 255))
    elif name == "gym":
        d.rectangle((0, 0, w, fy), fill=(230, 210, 170, 255))
        for j in range(5):
            _rr(d, (0, h * (0.2 + j * 0.09), w, h * (0.26 + j * 0.09)), 0, (200, 170, 120, 255))
        d.rectangle((0, fy, w, h), fill=(230, 180, 110, 255))
        d.arc((w * 0.3, fy + 20, w * 0.7, h + 200), 180, 360, fill=(255, 255, 255, 255), width=6)
        _rr(d, (w * 0.4, h * 0.04, w * 0.6, h * 0.16), 8, (40, 40, 50, 255))
        d.text((w * 0.5, h * 0.1), "HOME 00 : 00 AWAY", font=F(28, "Black"), fill=(255, 100, 80, 255), anchor="mm")
    elif name == "park":
        _sky(d, w, h, (110, 190, 255), (210, 240, 255), fy)
        for k in range(5):
            tx = w * (0.05 + k * 0.24)
            d.rectangle((tx - 16, h * 0.42, tx + 16, fy), fill=(120, 80, 50, 255))
            d.ellipse((tx - 130, h * 0.18, tx + 130, h * 0.5), fill=(80 + 10 * k, 170, 90, 255))
        d.rectangle((0, fy, w, h), fill=(130, 200, 100, 255))
        _rr(d, (w * 0.36, fy - h * 0.08, w * 0.64, fy - h * 0.06), 4, (160, 110, 70, 255))
        for bx in (w * 0.38, w * 0.62):
            d.rectangle((bx - 6, fy - h * 0.06, bx + 6, fy + 10), fill=(90, 90, 100, 255))
    elif name == "office":
        d.rectangle((0, 0, w, fy), fill=(200, 190, 220, 255))
        d.rectangle((0, fy, w, h), fill=(120, 90, 80, 255))
        _rr(d, (w * 0.08, h * 0.12, w * 0.3, h * 0.42), 6, (160, 120, 80, 255))
        d.text((w * 0.19, h * 0.27), "PRINCIPAL", font=F(36, "Black"), fill=(255, 230, 180, 255), anchor="mm")
        _window(d, w * 0.66, h * 0.1, w * 0.9, h * 0.42)
        _rr(d, (w * 0.25, fy - h * 0.02, w * 0.75, fy + h * 0.08), 10, (140, 90, 60, 255))
    elif name == "night":
        _sky(d, w, h, (20, 22, 60), (60, 50, 110), fy)
        rnd = random.Random(3)
        for _ in range(120):
            sx, sy = rnd.random() * w, rnd.random() * fy * 0.8
            d.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=(255, 255, 255, 200))
        d.ellipse((w * 0.78, h * 0.08, w * 0.88, h * 0.26), fill=(255, 245, 210, 255))
        for k in range(6):
            x0 = w * (k * 0.18)
            _rr(d, (x0, h * 0.4, x0 + w * 0.15, fy), 0, (40, 40, 80, 255))
            for j in range(3):
                d.rectangle((x0 + 30 + j * 70, h * 0.48, x0 + 70 + j * 70, h * 0.54), fill=(255, 220, 120, 230) if (k + j) % 2 else (70, 70, 110, 255))
        d.rectangle((0, fy, w, h), fill=(50, 50, 70, 255))
    elif name == "library":
        d.rectangle((0, 0, w, fy), fill=(230, 214, 186, 255))
        d.rectangle((0, fy, w, h), fill=(140, 90, 70, 255))
        bc = [(200, 80, 80), (80, 140, 200), (90, 170, 110), (230, 180, 70), (150, 100, 190)]
        rnd = random.Random(5)
        for sx0 in (w * 0.02, w * 0.62):
            _rr(d, (sx0, h * 0.08, sx0 + w * 0.36, fy), 6, (130, 84, 56, 255))
            for j in range(5):
                y1 = h * (0.12 + j * 0.12)
                x = sx0 + 16
                while x < sx0 + w * 0.36 - 40:
                    bw_ = 18 + rnd.random() * 22
                    d.rectangle((x, y1 + rnd.random() * 14, x + bw_, y1 + h * 0.1), fill=bc[rnd.randrange(5)] + (255,))
                    x += bw_ + 4
                d.rectangle((sx0 + 8, y1 + h * 0.1, sx0 + w * 0.36 - 8, y1 + h * 0.11), fill=(100, 64, 44, 255))
        _window(d, w * 0.42, h * 0.1, w * 0.58, h * 0.42)
        _rr(d, (w * 0.25, fy + h * 0.03, w * 0.75, fy + h * 0.08), 8, (170, 120, 80, 255))
        d.text((w * 0.5, h * 0.48), "QUIET PLEASE", font=F(34, "Black"), fill=(130, 90, 60, 255), anchor="mm")
    elif name == "arena":
        _sky(d, w, h, (30, 20, 70), (90, 40, 140), h)
        for k in range(7):  # stage lights
            x = w * (0.08 + k * 0.14)
            d.polygon([(x - 20, 0), (x + 20, 0), (x + 180, h * 0.7), (x - 180, h * 0.7)], fill=(255, 255, 255, 18))
        _rr(d, (w * 0.27, h * 0.03, w * 0.73, h * 0.29), 16, (20, 20, 34, 255))
        _rr(d, (w * 0.283, h * 0.05, w * 0.717, h * 0.27), 10, (60, 30, 130, 255))
        d.text((w * 0.5, h * 0.12), "SKY RUSH", font=F(76, "Black"), fill=(255, 214, 64, 255), anchor="mm")
        d.text((w * 0.5, h * 0.21), "SCHOOL TOURNAMENT · FINAL", font=F(38, "Black"), fill=(255, 255, 255, 255), anchor="mm")
        d.rectangle((0, fy, w, h), fill=(40, 30, 70, 255))
        _rr(d, (w * 0.05, fy - 10, w * 0.95, fy + 20), 6, (255, 84, 112, 255))
    else:  # plain gradient stage
        _sky(d, w, h, (60, 50, 120), (140, 90, 180), h)
    _SET[key] = img
    return img


def _tint(img, kind):
    if kind == "night":
        ov = Image.new("RGBA", img.size, (20, 20, 80, 120))
    elif kind == "sunset":
        ov = Image.new("RGBA", img.size, (255, 120, 60, 70))
    elif kind == "dream":
        ov = Image.new("RGBA", img.size, (255, 180, 230, 60))
    else:
        return img
    out = img.copy(); out.alpha_composite(ov)
    return out


# ------------------------------------------------------------------ bubbles, captions, fx
def bubble(d, x, y, txt, a=1.0, kind="say", side=1, size=46):
    f = F(size, "ExtraBold")
    lines = []
    for word in txt.split():
        if lines and f.getlength(lines[-1] + " " + word) < 560:
            lines[-1] += " " + word
        else:
            lines.append(word)
    tw = max(f.getlength(l) for l in lines); th = len(lines) * size * 1.15
    bx0, by0 = x - tw / 2 - 34, y - th - 60
    bx1, by1 = x + tw / 2 + 34, y - 30
    if bx0 < 30:
        bx1 += 30 - bx0; bx0 = 30
    if bx1 > W0 - 30:
        bx0 -= bx1 - (W0 - 30); bx1 = W0 - 30
    by0 = max(by0, 20);
    fill = c(WHT, a) if kind != "shout" else c((255, 240, 120), a)
    if kind == "think":
        _rr(d, (bx0, by0, bx1, by1), 60, fill, outline=c(INK, a), width=5)
        for k, rr in enumerate((18, 12, 8)):
            px, py = x + side * (20 + k * 26), by1 + 20 + k * 26
            d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=fill, outline=c(INK, a), width=4)
    else:
        if kind == "shout":
            pts = []
            hw, hh = (bx1 - bx0) / 2 * 1.3, (by1 - by0) / 2 * 1.45  # ellipse around the text box, so corners stay inside
            cxb = min(max((bx0 + bx1) / 2, hw + 40), W0 - hw - 40); cyb = max((by0 + by1) / 2, hh + 40)
            bx0, bx1 = cxb - (bx1 - bx0) / 2, cxb + (bx1 - bx0) / 2; by0, by1 = cyb - (by1 - by0) / 2, cyb + (by1 - by0) / 2
            for i in range(24):
                ang = i * math.pi / 12
                rx, ry = hw + (26 if i % 2 == 0 else 0), hh + (26 if i % 2 == 0 else 0)
                pts.append((cxb + math.cos(ang) * rx, cyb + math.sin(ang) * ry))
            d.polygon(pts, fill=fill, outline=c(INK, a))
        else:
            tx = min(max(x, bx0 + 40), bx1 - 40)
            d.polygon([(tx - 22, by1 - 4), (tx + 22, by1 - 4), (tx + side * 10, by1 + 44)], fill=fill, outline=c(INK, a))
            _rr(d, (bx0, by0, bx1, by1), 34, fill, outline=c(INK, a), width=5)
            d.line((tx - 19, by1 - 2, tx + 19, by1 - 2), fill=fill, width=8)
    yy = by0 + 30 + size * 0.5
    for l in lines:
        text(d, ((bx0 + bx1) / 2, yy), l, size, c(INK, a), "ExtraBold")
        yy += size * 1.15


def caption(d, lines, t, w=W0, h=H0, y0=None):
    n = len(lines)
    y = y0 if y0 is not None else h * 0.14  # top third, above the faces
    for i, (s, col) in enumerate(lines):
        k = appear(t, 0.15 + i * 0.35, 0.3)
        if k <= 0:
            continue
        size = 120 * (1 + 0.25 * (1 - ease(k)))
        f = F(size, "Black")
        while f.getlength(s) > w * 0.9 and size > 40:
            size -= 6; f = F(size, "Black")
        text(d, (w / 2, y), s, size, c(COLS.get(col, WHT), k), "Black", stroke=10)
        y += size * 1.05


def fx_layer(d, kind, t, w, h, a=1.0, anchor=(0.5, 0.4)):
    rnd = random.Random(hash(kind) & 0xffff)
    if kind == "hearts":
        for i in range(14):
            ph = (t * 0.35 + rnd.random()) % 1.0
            x = w * (0.1 + 0.8 * rnd.random()) + math.sin(t * 2 + i) * 30
            y = h * (0.95 - 0.9 * ph)
            heart(d, x, y, 18 + rnd.random() * 26, PINK, a * (1 - ph) * 0.9)
    elif kind == "sparkle":
        for i in range(16):
            x, y = w * rnd.random(), h * 0.7 * rnd.random()
            k = 0.5 + 0.5 * math.sin(t * 5 + i * 1.7)
            star(d, x, y, 10 + 18 * k, YEL, a * k, t + i)
    elif kind == "gasp":
        cx, cy = w * anchor[0], h * anchor[1]
        for i in range(18):
            ang = i * math.pi / 9 + 0.1
            r0 = 300 + 30 * math.sin(t * 10 + i)
            d.line((cx + math.cos(ang) * r0, cy + math.sin(ang) * r0, cx + math.cos(ang) * (r0 + 140), cy + math.sin(ang) * (r0 + 140)), fill=c(INK, 0.5 * a), width=8)
    elif kind == "speed":
        for i in range(40):
            y = h * rnd.random(); x = (rnd.random() * w * 1.5 - t * 1800 * (0.5 + rnd.random())) % (w * 1.4) - w * 0.2
            d.line((x, y, x + 200, y), fill=c(WHT, 0.5 * a), width=4)
    elif kind == "rain":
        for i in range(120):
            x = (rnd.random() * w + t * 80) % w; y = (rnd.random() * h + t * 900) % h
            d.line((x, y, x - 8, y + 30), fill=c((180, 200, 255), 0.6 * a), width=3)
    elif kind == "confetti":
        cols = [PINK, YEL, CYAN, PURP, (120, 230, 150)]
        for i in range(70):
            x = w * rnd.random() + math.sin(t * 3 + i) * 40
            y = (rnd.random() * h + t * (200 + 200 * rnd.random())) % h
            d.rectangle((x, y, x + 14, y + 22), fill=c(cols[i % 5], a))
    elif kind == "crowd":
        rnd2 = random.Random(9)
        skins = list(SKIN.values()); hairs = [(30, 20, 20), (120, 80, 40), (230, 180, 90), (40, 30, 30), (200, 100, 50)]
        for row in range(3):
            for i in range(17):
                x = w * (i + 0.5 * (row % 2)) / 16; y = h * (1.02 - row * 0.07) + math.sin(t * 6 + i + row) * 6
                rr = 46 - row * 6
                sk = skins[rnd2.randrange(6)]
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c(_dark(sk, 0.35 + row * 0.1), a))
                d.chord((x - rr, y - rr, x + rr, y + rr * 0.6), 180, 360, fill=c(_dark(hairs[rnd2.randrange(5)], 0.3 + row * 0.1), a))
    elif kind == "gloom":
        for i in range(6):
            x = w * (0.2 + 0.12 * i)
            d.line((x, 0, x - 40, h * 0.35), fill=c((80, 80, 140), 0.35 * a), width=10)


def spotlight(img, x, y, r, a=1.0):
    m = Image.new("L", img.size, int(150 * a))
    ImageDraw.Draw(m).ellipse((x - r, y - r * 1.4, x + r, y + r * 0.6), fill=0)
    m = m.filter(ImageFilter.GaussianBlur(40))
    dark = Image.new("RGBA", img.size, (10, 6, 30, 255)); dark.putalpha(m)
    img.alpha_composite(dark)


# ------------------------------------------------------------------ the shot

# ------------------------------------------------------------------ box-head style ("style": "box" in a visual)
# Same cast, drawn as the thick-outline box-head characters of tools/explainer/anim_illo.py.
def _boxcast():
    from tools.explainer import anim_illo as I
    L = {k: dict(v, small=False) for k, v in I.LOOKS.items() if k in ("kai", "mira", "ollie", "brick", "zara", "teacher")}
    L["principal"] = {"skin": "1", "hair": "bald", "top": "suit", "topc": (60, 64, 80), "tie": RED, "pants": (50, 54, 70), "mustache": True}
    L["mom"] = {"skin": "3", "hair": "long", "hairc": (50, 34, 30), "top": "cardigan", "topc": (110, 170, 220), "pants": (60, 60, 80)}
    L["dad"] = {"skin": "3", "hair": "short", "hairc": (40, 30, 28), "glasses": True, "top": "shirt", "topc": (240, 240, 240), "pants": (70, 80, 100)}
    L["pell"] = {"skin": "2", "hair": "side", "hairc": (170, 170, 176), "hat": "paper", "hatc": (250, 250, 250), "top": "shirt", "topc": (190, 180, 230), "apron": True, "pants": (70, 70, 90)}
    L["envoy"] = {"skin": "5", "hair": "short", "hairc": (200, 200, 200), "top": "suit", "topc": (40, 40, 90), "tie": (230, 180, 40), "pants": (40, 40, 70), "mustache": True}
    L["kid1"] = {"skin": "5", "hair": "short", "hairc": (20, 20, 20), "top": "tee", "topc": (100, 160, 255), "pants": (60, 60, 80)}
    L["kid2"] = {"skin": "1", "hair": "pony", "hairc": (240, 200, 100), "top": "tee", "topc": (255, 160, 80), "pants": (60, 80, 120)}
    L["kid3"] = {"skin": "4", "hat": "beanie", "hatc": (90, 90, 110), "top": "hoodie", "topc": (120, 120, 140), "pants": (50, 50, 60)}
    L["shadow"] = {"skin": "s", "hair": "spiky", "hairc": (40, 34, 60), "top": "hoodie", "topc": (52, 46, 76), "pants": (44, 40, 64)}  # Kai's shadow (PTY Short 01)
    return L


_BOX = {}
BOX_EXPR = {"shy": "happy", "love": "happy", "normal": "neutral", "think": "neutral", "cry": "cry", "proud": "proud"}
BOX_POSE = {"up": "cheer", "hips": "idle", "cross": "hold", "facepalm": "think", "run": "idle"}
BOX_H = 0.92  # box heads read smaller than round heads at the same height: scale up a little


def box_head(x, base, h, adult=False):
    """(hx, hy, r) of a box-head character drawn by draw_char_box, for bubbles and fx."""
    H_ = h * BOX_H * (1.12 if adult else 1.0)
    u = H_ / 100.0
    return x, base - H_ + 17 * u, 18 * u


def draw_char_box(img, who, x, base, h, t, expr="normal", pose="idle", face=1, talk=False, hold=None, blush=False, adult=False):
    from tools.explainer import anim_illo as I
    if not _BOX:
        _BOX.update(_boxcast())
    look = _BOX[who] if isinstance(who, str) else who
    H_ = h * BOX_H * (1.12 if adult else 1.0)
    lw, lh = int(H_ * 1.3), int(H_ * 1.12)
    lay = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    pen = I.Pen(lay, H_ / 670.0)
    e = BOX_EXPR.get(expr, expr)
    if talk and int(t * 7) % 2 and e not in ("shock", "surprised", "scared"):
        e = "talk"
    bob = math.sin(t * 2.4) * 0.004 + (abs(math.sin(t * 6)) * -0.008 if pose == "up" else 0)
    hand = None
    pp = BOX_POSE.get(pose, pose)
    if hold and pp not in ("hold", "holdpoint"):
        pp = "hold"
    r = I.person(pen, 0.5, 0.985 + bob, H_ / lh, look, pp, e, None, face)
    hand = r["hand"]
    cx, hy0, hw = r["head"]
    u = H_ / 100.0
    if blush or expr in ("shy", "love"):
        for s_ in (-1, 1):
            pen.d.ellipse((cx + s_ * 11 * u - 3.5 * u, hy0 + 21 * u, cx + s_ * 11 * u + 3.5 * u, hy0 + 25 * u), fill=(255, 130, 150, 170))
    if expr == "cry":
        for s_ in (-1, 1):
            ty = hy0 + 22 * u + ((t * 40) % (8 * u))
            pen.d.ellipse((cx + s_ * 8 * u - 1.6 * u, ty, cx + s_ * 8 * u + 1.6 * u, ty + 3.6 * u), fill=(110, 190, 255), outline=I.INK, width=max(1, pen.ow // 2))
    if hold:
        hx = cx
        hy = r["hand"][1] + 6 * u
        kind = hold if hold in ("controller", "phone", "laptop", "book", "tray") else hold
        I.prop(pen, kind, hx / lw, hy / lh, H_ / 670.0 * (0.9 if kind != "laptop" else 0.8) / pen.k)
    sh = ImageDraw.Draw(img, "RGBA")
    sh.ellipse((x - H_ * 0.22, base - H_ * 0.025, x + H_ * 0.22, base + H_ * 0.025), fill=(0, 0, 0, 55))
    img.alpha_composite(lay, (int(x - lw / 2), int(base - lh * 0.985)))


def _spec(who):
    return CAST[who] if isinstance(who, str) else who


def v_shot(img, d, T, W, H, t, dur, v):
    boxy = v.get("style") == "box"
    if boxy:
        canvas = _tint(build_set(v.get("set", "stage"), W, H, True), v.get("tint")).copy()
    else:
        canvas = _tint(build_set(v.get("set", "stage"), W, H), v.get("tint")).copy()
    cd = ImageDraw.Draw(canvas, "RGBA")
    base = H * float(v.get("floor", 0.9))
    PK = ("kind", "x", "y", "s", "at", "front")

    def _props(front):
        for p in v.get("props", []):
            if bool(p.get("front")) != front or (p.get("at") is not None and t < ET(v, p["at"], 0)):
                continue
            draw_prop(cd, p["kind"], W * p.get("x", 0.5), H * p.get("y", 0.75), 60 * p.get("s", 1.0), t, 1.0, **{a: b for a, b in p.items() if a not in PK})
    _props(False)
    chars = v.get("chars", [])
    heads = []
    order = sorted(range(len(chars)), key=lambda i: chars[i].get("z", 0))
    for i in order:
        ch = chars[i]; sp = _spec(ch["who"])
        expr, pose, talk = ch.get("expr", "normal"), ch.get("pose", "idle"), ch.get("talk", False)
        hold, blush = ch.get("hold"), ch.get("blush", False)
        for chg in ch.get("change", []):
            if t >= ET(v, chg.get("at", 0), dur * 0.5):
                expr = chg.get("expr", expr); pose = chg.get("pose", pose); talk = chg.get("talk", talk)
                hold = chg.get("hold", hold); blush = chg.get("blush", blush)
        x = ch.get("x", 0.5); walk = False
        if "from" in ch:
            st = ET(v, ch["walk_at"], 0.0) if "walk_at" in ch else 0.0
            u = clamp((t - st) / ch.get("walk_dur", 1.6))
            x = ch["from"] + (x - ch["from"]) * ease(u)
            walk = 0 < u < 1
        h = H * 0.62 * ch.get("scale", 1.0)
        bx = W * x
        bb = base + H * ch.get("dy", 0.0)
        if boxy:
            draw_char_box(canvas, ch["who"], bx, bb, h, t + i * 0.7, expr, pose, ch.get("face", 1), talk, hold, blush, sp.get("adult"))
            hx, hy, r = box_head(bx, bb, h, sp.get("adult"))
        else:
            draw_char(canvas, sp, bx, bb, h, t + i * 0.7, expr, "run" if walk and ch.get("run") else pose, ch.get("face", 1), talk, 1.0, walk, ch.get("look", 0.0), hold, blush)
            hx, hy, r = head_pos(bx, bb, h, sp.get("adult"))
        heads.append((hx, hy, r))
        for fx in ch.get("fx", []):
            if fx == "hearts":
                for k in range(3):
                    ph = (t * 0.6 + k / 3) % 1.0
                    heart(cd, hx + (k - 1) * r * 0.9, hy - r * 1.2 - ph * r * 1.2, r * 0.22, PINK, 1 - ph)
            elif fx == "exclaim":
                text(cd, (hx + r * 1.2, hy - r * 1.3), "!", r * 1.0, c(RED), "Black", stroke=6)
            elif fx == "question":
                text(cd, (hx + r * 1.2, hy - r * 1.3), "?", r * 1.0, c(CYAN), "Black", stroke=6)
            elif fx == "zzz":
                text(cd, (hx + r * 1.1, hy - r * 1.2 - (t * 20) % 30), "Z z", r * 0.6, c(WHT), "Black", stroke=5)
            elif fx == "sparkle":
                for k in range(4):
                    star(cd, hx + math.cos(t * 2 + k * 1.6) * r * 1.6, hy + math.sin(t * 2 + k * 1.6) * r * 1.3, r * 0.18, YEL, 0.9)
            elif fx == "anger":
                text(cd, (hx + r * 0.95, hy - r * 0.95), "#", r * 0.6, c(RED), "Black", stroke=4)
            elif fx == "gloom":
                for k in range(4):
                    cd.line((hx - r + k * r * 0.6, hy - r * 1.5, hx - r + k * r * 0.6, hy - r * 0.9), fill=c((90, 90, 160), 0.6), width=6)
    _props(True)
    for fx in v.get("fx", []):
        if fx == "spot" and heads:
            spotlight(canvas, heads[0][0], heads[0][1] + heads[0][2] * 1.5, heads[0][2] * 3.2)
        else:
            fx_layer(cd, fx, t, W, H, 1.0, v.get("fx_anchor", (0.5, 0.4)))
    bubbles = v.get("bubble")
    if bubbles:
        for b in (bubbles if isinstance(bubbles, list) else [bubbles]):
            st = ET(v, b["at"], 0.3) if b.get("at") is not None else 0.3
            k = appear(t, st, 0.25)
            if k > 0 and "bx" in b:  # free position (e.g. a talking pet prop)
                bubble(cd, W * b["bx"], H * b.get("by", 0.3), b["text"], k, b.get("kind", "say"), b.get("side", 1), b.get("size", 46))
            elif k > 0 and b.get("who") is not None and b["who"] < len(heads):
                hx, hy, r = heads[b["who"]]
                side = -1 if hx > W / 2 else 1
                bubble(cd, hx + side * r * 0.4, hy - r * 1.15, b["text"], k, b.get("kind", "say"), side, b.get("size", 46))
            elif k > 0:
                bubble(cd, W / 2, H * 0.3, b["text"], k, b.get("kind", "say"), 1, b.get("size", 46))
    cam = v.get("cam", {})
    z0, z1 = 1.0, cam.get("zoom", 1.06)
    mv = cam.get("move", "push")
    u = ease(clamp(t / max(dur, 0.1)))
    if mv == "pull":
        z = z1 + (z0 - z1) * u
    elif mv == "still":
        z = z1
    elif mv == "snap":  # quick punch-in at an anchor
        z = z0 + (z1 - z0) * ease(clamp((t - ET(v, cam.get("at", 0), 0.0)) / 0.25))
    else:
        z = z0 + (z1 - z0) * u
    fxc, fyc = W * cam.get("x", 0.5), H * cam.get("y", 0.5)
    if mv == "pan":
        fxc = W * (cam.get("x0", 0.4) + (cam.get("x", 0.6) - cam.get("x0", 0.4)) * u); z = max(z1, 1.12)
    sk = cam.get("shake", 0) * (1 - clamp((t - ET(v, cam.get("shake_at", 0), 0.0)) / 0.6)) if cam.get("shake") else 0
    if t < ET(v, cam.get("shake_at", 0), 0.0):
        sk = 0
    ox = math.sin(t * 60) * sk * 18; oy = math.cos(t * 53) * sk * 12
    cw, chh = W / z, H / z
    x0 = clamp(fxc - cw / 2 + ox, 0, W - cw); y0 = clamp(fyc - chh / 2 + oy, 0, H - chh)
    if z > 1.001 or sk:
        canvas = canvas.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh))
    img.alpha_composite(canvas)
    # screen-space overlays (not zoomed, never cropped by the camera)
    if v.get("caption"):
        cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dk = ImageDraw.Draw(cap, "RGBA")
        dk.rectangle((0, 0, W, H), fill=(10, 6, 30, int(110 * appear(t, 0.0, 0.3))))
        caption(dk, v["caption"], t, W, H)
        img.alpha_composite(cap)
    if v.get("title"):
        od = ImageDraw.Draw(img, "RGBA")
        k = appear(t, 0.1, 0.3)
        f = F(34, "Black"); tw = f.getlength(v["title"])
        _rr(od, (40, 36, 40 + tw + 50, 96), 26, c((20, 16, 40), 0.85 * k))
        text(od, (65 + tw / 2, 66), v["title"], 34, c(YEL, k), "Black")


def v_card(img, d, T, W, H, t, dur, v):
    """Full-screen title card (story chapter or end screen): bright gradient, big words, optional character."""
    canvas = build_set("stage", W, H, v.get("style") == "box").copy(); cd = ImageDraw.Draw(canvas, "RGBA")
    fx_layer(cd, v.get("fx", "sparkle"), t, W, H, 0.8)
    if v.get("char"):
        if v.get("style") == "box":
            draw_char_box(canvas, v["char"], W * 0.5, H * 0.98, H * 0.5, t, v.get("expr", "happy"), v.get("pose", "wave"))
        else:
            draw_char(canvas, _spec(v["char"]), W * 0.5, H * 0.98, H * 0.5, t, v.get("expr", "happy"), v.get("pose", "wave"))
    caption(cd, v.get("lines", [["PLOT TWIST", "y"], ["YOU", "w"]]), t, W, H, y0=H * 0.2)
    img.alpha_composite(canvas)


def thumb(v, out):
    """Story thumbnail (1280x720): a set, 1-3 big characters with strong faces, 2-4 huge words, an optional badge.
    v: {"layout": "story", "set": "library", "tint": None, "chars": [{"who": "mira", "x": 0.7, "expr": "smirk", "pose": "idle",
        "hold": None, "face": -1, "h": 0.95, "glow": "y"}], "words": [["SHE'S", "w"], ["#1", "y"]], "side": "left",
        "badge": "WORLD #1", "fx": ["sparkle"]}"""
    W, H = W0, H0
    boxy = v.get("style") == "box"
    img = _tint(build_set(v.get("set", "stage"), W, H, boxy), v.get("tint")).copy()
    dk = Image.new("RGBA", (W, H), (10, 6, 30, 70)); img.alpha_composite(dk)
    d = ImageDraw.Draw(img, "RGBA")
    for fx in v.get("fx", []):
        fx_layer(d, fx, 1.3, W, H, 1.0, v.get("fx_anchor", (0.5, 0.4)))
    for ch in v.get("chars", []):
        x = W * ch["x"]; h = H * ch.get("h", 0.95); base = H * ch.get("base", 1.18)
        if ch.get("glow"):
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(g).ellipse((x - h * 0.45, base - h * 1.15, x + h * 0.45, base - h * 0.25), fill=COLS[ch["glow"]] + (150,))
            img.alpha_composite(g.filter(ImageFilter.GaussianBlur(70)))
        if boxy:
            draw_char_box(img, ch["who"], x, base, h, 1.3, ch.get("expr", "happy"), ch.get("pose", "idle"), ch.get("face", 1),
                          hold=ch.get("hold"), blush=ch.get("blush", False), adult=_spec(ch["who"]).get("adult"))
        else:
            draw_char(img, _spec(ch["who"]), x, base, h, 1.3, ch.get("expr", "happy"), ch.get("pose", "idle"), ch.get("face", 1),
                      hold=ch.get("hold"), look=ch.get("look", 0.0), blush=ch.get("blush", False))
    d = ImageDraw.Draw(img, "RGBA")
    side = v.get("side", "left"); cx = W * (0.27 if side == "left" else 0.73 if side == "right" else 0.5)
    y = H * v.get("words_y", 0.1); maxw = W * (0.5 if side in ("left", "right") else 0.9)
    for word, col in v.get("words", []):
        size = 190; f = F(size, "Black")
        while f.getlength(word) > maxw and size > 60:
            size -= 6; f = F(size, "Black")
        text(d, (cx, y + size / 2), word, size, COLS.get(col, WHT) + (255,), "Black", stroke=14)
        y += size * 1.02
    if v.get("badge"):
        f = F(70, "Black"); tw = f.getlength(v["badge"]); bx, by = v.get("badge_xy", (cx, y + 70))
        bx = W * bx if bx < 1.5 else bx; by = H * by if by < 1.5 else by
        _rr(d, (bx - tw / 2 - 36, by - 54, bx + tw / 2 + 36, by + 54), 26, COLS.get(v.get("badge_col", "r"), (255, 84, 112)) + (255,),
            outline=INK + (255,), width=8)
        text(d, (bx, by), v["badge"], 70, (255, 255, 255, 255) if v.get("badge_col", "r") != "y" else INK + (255,), "Black")
    if v.get("arrow"):
        (x0, y0), (x1, y1) = [(W * a, H * b) for a, b in v["arrow"]]
        d.line((x0, y0, x1, y1), fill=(255, 84, 112, 255), width=26)
        ang = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(x1 + math.cos(ang) * 50, y1 + math.sin(ang) * 50), (x1 + math.cos(ang + 2.3) * 60, y1 + math.sin(ang + 2.3) * 60),
                   (x1 + math.cos(ang - 2.3) * 60, y1 + math.sin(ang - 2.3) * 60)], fill=(255, 84, 112, 255))
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=92)


VISUALS = {"shot": v_shot, "card": v_card}
