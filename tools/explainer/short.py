#!/usr/bin/env python3
"""Vertical Shorts (1080x1920) built from the same scene schema as the long-form explainer.

    python3 -m tools.explainer.short channels/<slug>/shorts/<id> [--draft] [--still]

Layout (keeps clear of the Shorts UI: top bar, right-side buttons, bottom title area):
  y  125      brand
  y  200-450  hook headline (left) + Tag (right)
  y  500-1411 the visual: scenes are drawn on a 1280x1080 canvas and scaled to 1080x911
  y  1490     karaoke subtitle
  y  1572     source line
edit.json adds to the long-form keys: "headline": [["COSTCO KEEPS", "w"], ["3¢ PER $1", "g"]].
Outputs build/short.mp4 (or short_draft.mp4), build/captions.srt, build/cover.jpg.
"""
import argparse, json, math, re, subprocess, sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.shorts import audio  # noqa: E402
from tools.explainer.render import (THEMES, F, Ambient, appear, build_timeline, captions_srt, clamp, col, ease,  # noqa: E402
                                    gradient, make_audio, make_voice, render_scene_frame, glue_text)
from tools.explainer.mascot import TagDirector, voice_features  # noqa: E402

W, H = 1080, 1920
CW, CH = 1280, 1080            # content canvas
CS = W / CW                    # 0.84
CY = 500                       # content top
TAG_BASE = 470                 # Tag stands on this line, top-right


class ContentChrome:
    """Transparent chrome for the content canvas; remembers the source line for the vertical frame."""
    def __init__(self, size=(CW, CH)):
        self.bg = Image.new("RGBA", size, (0, 0, 0, 0))
        self.source = None

    def frame(self, chapter=None, chapter_t=None, source=None, t=0.0):
        self.source = source
        img = self.bg.copy()
        return img, ImageDraw.Draw(img)


class Vertical:
    def __init__(self, T, spec):
        self.T = T
        bg = gradient(W, H, T["bg"])
        vig = Image.new("L", (W, H), 0)
        ImageDraw.Draw(vig).ellipse((-W * 0.4, -H * 0.15, W * 1.4, H * 1.15), fill=255)
        vig = vig.filter(ImageFilter.GaussianBlur(200))
        dark = Image.new("RGBA", (W, H), (0, 0, 0, 120)); dark.putalpha(Image.eval(vig, lambda v: int((255 - v) * 0.6)))
        bg.alpha_composite(dark)
        d = ImageDraw.Draw(bg)
        words = spec["brand"].split(); f = F(30, "Black")
        x = W / 2 - f.getlength(spec["brand"]) / 2
        for i, w in enumerate(words):
            d.text((x, 125), w, font=f, fill=(T["g"] if i == len(words) - 1 else T["w"]) + (210,), anchor="lm")
            x += f.getlength(w + " ")
        # soft panel behind the visual so it reads as one "screen"
        d.rounded_rectangle((24, CY - 20, W - 24, CY + int(CH * CS) + 20), 36, fill=T["panel"] + (110,))
        self.bg = bg
        self.head = spec.get("headline", [])
        size = 96
        while size > 40 and max(F(size, "Black").getlength(t) for t, _ in self.head) > 720:
            size -= 2
        self.hsize = size

    def headline(self, img, gt):
        d = ImageDraw.Draw(img); s = self.hsize
        y0 = TAG_BASE - 20 - len(self.head) * s * 1.08
        for i, (txt, c) in enumerate(self.head):
            a = appear(gt, 0.05 + i * 0.18, 0.35)
            sc = 1 + 0.15 * (1 - a)
            d.text((56 - (1 - a) * 30, y0 + i * s * 1.08 + s / 2), txt, font=F(s * sc, "Black"), fill=col(self.T, c, a),
                   anchor="lm", stroke_width=4, stroke_fill=(5, 10, 20, int(255 * a)))


def subtitle(img, T, words, gt):
    if not words:
        return
    cur = None
    for i, w in enumerate(words):
        if w["s"] - 0.05 <= gt <= w["e"] + 0.25:
            cur = i
    if cur is None:
        return
    starts = [0]
    for i in range(1, len(words)):
        prev = words[i - 1]["w"]
        if i - starts[-1] >= 4 or prev.endswith((".", "?", "!")) or (prev.endswith(",") and i - starts[-1] >= 2):
            starts.append(i)
    c0 = max(s for s in starts if s <= cur)
    nxt = [s for s in starts if s > c0]
    chunk = words[c0:(nxt[0] if nxt else len(words))]
    toks = glue_text([w["w"] for w in chunk])
    size = 60
    while size > 34 and F(size, "Black").getlength(" ".join(t for t, _ in toks)) > W - 140:
        size -= 2
    f = F(size, "Black"); d = ImageDraw.Draw(img)
    full = " ".join(t for t, _ in toks); tw = f.getlength(full)
    x = W / 2 - tw / 2; y = 1490
    d.rounded_rectangle((x - 28, y - size * 0.75, x + tw + 28, y + size * 0.75), 22, fill=(6, 10, 22, 200))
    for t, j in toks:
        on = c0 + j[-1] >= cur >= c0 + j[0]
        d.text((x, y), t, font=f, fill=(T["y"] if on else T["w"]) + (255,), anchor="lm", stroke_width=3, stroke_fill=(5, 10, 20, 255))
        x += f.getlength(t + " ")


def subtitle_word(img, words, gt, y=1600):
    """Small one-word captions (layout "full", sub_style "word"): white, lowercase, dark outline, no box."""
    cur = None
    for i, w in enumerate(words or []):
        if w["s"] - 0.05 <= gt <= w["e"] + 0.15:
            cur = i
    if cur is None:
        return
    toks = glue_text([words[cur]["w"]])
    txt = " ".join(t for t, _ in toks).strip().lower()
    d = ImageDraw.Draw(img); f = F(62, "Black")
    d.text((W / 2, y), txt, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(20, 16, 34, 255))


def skip_chip(img, text, t):
    """Time chip top-left: "days later" (fast-forward icon) or "rewind" (rewind icon)."""
    a = appear(t, 0.05, 0.25)
    if a <= 0:
        return
    d = ImageDraw.Draw(img); f = F(50, "Black"); x, y = 58, 168
    rew = text.lower().startswith("rewind")
    for j in range(2):  # two triangles
        ox = x + j * 26
        tri = [(ox + 30, y - 20), (ox + 30, y + 20), (ox, y)] if rew else [(ox, y - 20), (ox, y + 20), (ox + 30, y)]
        d.polygon(tri, fill=(255, 210, 60, int(255 * a)), outline=(20, 16, 34, int(255 * a)), width=4)
    d.text((x + 74, y), text, font=f, fill=(255, 255, 255, int(255 * a)), anchor="lm", stroke_width=6, stroke_fill=(20, 16, 34, int(255 * a)))


def rewind_fx(img, t, seed=0):
    """VHS-style rewind: horizontal band shifts for the first 0.45 s of a "rewind" scene."""
    k = 1 - clamp(t / 0.45)
    if k <= 0:
        return img
    import random as _r
    rnd = _r.Random(int(t * 60) + seed)
    out = img.copy()
    for _ in range(9):
        y0 = rnd.randint(0, H - 60); h = rnd.randint(14, 70); dx = int((rnd.random() - 0.5) * 120 * k)
        band = img.crop((0, y0, W, y0 + h))
        out.paste(band, (dx, y0))
    tint = Image.new("RGBA", (W, H), (60, 120, 200, int(70 * k)))
    out.alpha_composite(tint)
    return out


ORANGE = (255, 150, 40)


def progress_bar(img, gt, total, T):
    """Thin progress bar across the top (the reel's 'how far are we' cue): fills left to right over the whole Short."""
    d = ImageDraw.Draw(img); x0, x1, y = 58, W - 58, 112
    d.rounded_rectangle((x0, y - 6, x1, y + 6), 6, fill=(255, 255, 255, 70))
    xe = x0 + (x1 - x0) * clamp(gt / max(total, 0.1))
    if xe > x0 + 12:
        d.rounded_rectangle((x0, y - 6, xe, y + 6), 6, fill=T["g"] + (255,))


def meter_chip(img, label, value, prev, t):
    """Persistent score chip top-right (label + value); pops when the value changes at a scene start."""
    if not value:
        return
    d = ImageDraw.Draw(img)
    pop = 1 + (0.25 * (1 - clamp(t / 0.35)) if value != prev else 0)
    fv = F(int(62 * pop), "Black"); fl = F(26, "Black")
    x = W - 58; y = 190
    wv = max(fv.getlength(value), fl.getlength(label))
    d.rounded_rectangle((x - wv - 36, y - 46, x + 4, y + 70 * pop), 20, fill=(8, 14, 30, 190), outline=(255, 255, 255, 90), width=3)
    d.text((x - 16, y - 24), label, font=fl, fill=(255, 255, 255, 220), anchor="rm")
    d.text((x - 16, y + 26 * pop), value, font=fv, fill=(255, 214, 64, 255), anchor="rm", stroke_width=4, stroke_fill=(20, 16, 34, 255))


def step_chip(img, num, label, t):
    """Numbered step badge top-left ("1  HOLLOW HULL"): slides in at the scene start."""
    a = appear(t, 0.0, 0.25)
    if a <= 0:
        return
    d = ImageDraw.Draw(img); x = 58 - 40 * (1 - a); y = 190
    d.rounded_rectangle((x, y - 44, x + 88, y + 44), 22, fill=(255, 214, 64, int(255 * a)), outline=(20, 16, 34, int(255 * a)), width=4)
    d.text((x + 44, y + 2), str(num), font=F(64, "Black"), fill=(20, 16, 34, int(255 * a)), anchor="mm")
    if label:
        d.text((x + 108, y), label.upper(), font=F(40, "Black"), fill=(255, 255, 255, int(255 * a)), anchor="lm",
               stroke_width=6, stroke_fill=(20, 16, 34, int(255 * a)))


def ask_card(img, text, t):
    """The big 'WILL IT…?' question (orange, centred in the top third): punches in, then holds for the scene."""
    a = appear(t, 0.0, 0.2)
    if a <= 0:
        return
    size = 120
    while size > 60 and F(size, "Black").getlength(text) > W - 140:
        size -= 4
    sc = 1 + 0.35 * (1 - a)
    ImageDraw.Draw(img).text((W / 2, 330), text, font=F(size * sc, "Black"), fill=ORANGE + (int(255 * a),), anchor="mm",
                             stroke_width=12, stroke_fill=(20, 16, 34, int(255 * a)))


def cover_text(img, head, a=1.0):
    """Thumbnail-style words: huge, centred in the top third, yellow + white with a thick outline."""
    if not head or a <= 0:
        return
    d = ImageDraw.Draw(img)
    size = 170
    while size > 70 and max(F(size, "Black").getlength(t) for t, _ in head) > W - 120:
        size -= 4
    y = 250
    for i, (txt, c) in enumerate(head):
        fill = (255, 214, 64) if i == 0 else (255, 255, 255)
        sc = 1 + 0.12 * (1 - a)
        d.text((W / 2, y), txt, font=F(size * sc, "Black"), fill=fill + (int(255 * a),), anchor="mt",
               stroke_width=12, stroke_fill=(20, 16, 34, int(255 * a)))
        y += size * 1.02


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--still", action="store_true")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    spec = json.loads((proj / "edit.json").read_text())
    from tools.explainer.render import SUB_FIX
    SUB_FIX.update({k.lower(): v for k, v in spec.get("sub_fix", {}).items()})
    (proj / "build").mkdir(exist_ok=True)
    T = THEMES[spec["theme"]]; fps = spec.get("fps", 30)
    scenes = {s["id"]: s for s in spec["scenes"]}
    full = spec.get("layout") == "full"
    FS = spec.get("full_scale", 1.5)                  # content render scale in "full" layout (sharper crop)
    FCW, FCH = int(round(CW * FS)), int(round(CH * FS))
    vert = Vertical(T, spec); cc = ContentChrome((FCW, FCH) if full else (CW, CH))
    ambient = Ambient(T, W, H) if spec.get("ambient", True) else None

    vdir = make_voice(proj, spec, a.draft)
    tl, total = build_timeline(proj, spec, vdir)
    print(f"[timeline] {len(tl)} scenes, {total:.1f}s")
    (proj / "build" / "timeline.json").write_text(json.dumps({"total": total, "scenes": [{k: v for k, v in x.items() if k != "words"} for x in tl]}, indent=1))  # for tools.explainer.qa
    for seg in tl:  # Shorts: keyword pills only for numbers (words like "MONEY" read as noise); the punch zoom stays
        for c in seg["callouts"]:
            if not re.match(r"^[$\d]", c["text"]):
                c["text"] = ""
    if total > 59:
        print("[warn] longer than 59 s")

    meters, meters_prev, cur = {}, {}, None   # the meter value carries forward until a scene sets a new one
    for seg in tl:
        meters_prev[seg["id"]] = cur
        cur = scenes[seg["id"]].get("meter", cur)
        meters[seg["id"]] = cur

    def frame_full(seg, t):
        gt = seg["t0"] + t
        sc = scenes[seg["id"]]
        content = render_scene_frame(cc, T, FCW, FCH, sc, dict(seg, words=None, cut=True), t, None, False)
        bg = Image.new("RGBA", (FCW, FCH), tuple(T["bg"][-1][1]) + (255,))
        bg.alpha_composite(content)
        cw = FCH * W / H; vx = sc["visual"].get("vx", 0.5)
        x0 = min(max(0, FCW * vx - cw / 2), FCW - cw)
        img = bg.resize((W, H), Image.LANCZOS, box=(x0, 0, x0 + cw, FCH))
        if sc.get("skip", "").lower().startswith("rewind"):
            img = rewind_fx(img, t)
        if gt < 1.9:
            cover_text(img, spec.get("headline"), 1.0 if gt < 1.5 else 1 - (gt - 1.5) / 0.4)
        if sc.get("skip"):
            skip_chip(img, sc["skip"], t)
        if gt >= 1.9:
            if sc.get("step"):
                step_chip(img, sc["step"], sc.get("step_label", ""), t)
            if sc.get("ask"):
                ask_card(img, sc["ask"], t)
            if spec.get("meter"):
                meter_chip(img, spec["meter"], meters[seg["id"]], meters_prev[seg["id"]], t)
        if spec.get("progress"):
            progress_bar(img, gt, total, T)
        if spec.get("sub_style", "word") == "word":
            subtitle_word(img, seg.get("words"), gt, spec.get("sub_y", 1600))
        else:
            subtitle(img, T, seg.get("words"), gt)
        src = sc.get("source")
        if src:
            ImageDraw.Draw(img).text((58, 272), "source: " + src, font=F(24, "SemiBold"), fill=(255, 255, 255, 210),
                                     anchor="lm", stroke_width=3, stroke_fill=(20, 16, 34, 200))
        return img

    def frame(seg, t, director=None):
        if full:
            return frame_full(seg, t)
        gt = seg["t0"] + t
        img = vert.bg.copy()
        if ambient:
            ambient.draw(img, gt)
        content = render_scene_frame(cc, T, CW, CH, scenes[seg["id"]], dict(seg, words=None, cut=True), t, None, False)  # hard cuts: no empty frames
        content = content.resize((W, int(CH * CS)), Image.LANCZOS)
        img.alpha_composite(content, (0, CY))
        vert.headline(img, gt)
        subtitle(img, T, seg.get("words"), gt)
        src = scenes[seg["id"]].get("source")
        if src:
            ImageDraw.Draw(img).text((W / 2, 1572), "SOURCE: " + src.upper(), font=F(22, "SemiBold"),
                                     fill=col(T, "dim", 0.9), anchor="mm")
        if director:
            tag, (x0, y0), _ = director.frame(gt)
            cx0, cy0 = max(0, -x0), max(0, -y0)
            cx1, cy1 = min(tag.width, W - x0), min(tag.height, H - y0)
            if cx1 > cx0 and cy1 > cy0:
                img.alpha_composite(tag.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))
        return img

    if a.still:
        sd = proj / "build" / "stills"; sd.mkdir(exist_ok=True)
        for seg in tl:
            frame(seg, seg["dur"] * 0.7).convert("RGB").save(sd / f"{seg['id']}.jpg", quality=88)
        print("[still]", sd); return

    mix, vo = make_audio(proj, spec, vdir, tl, total)
    director = None
    m = spec.get("mascot", {})
    if m.get("on"):
        loud, bright = voice_features(vo, audio.SR, fps, int(total * fps) + 2)
        rig = presets = None
        if m.get("character") == "pip":
            from tools.explainer import pip
            rig, presets = pip.draw_pip, pip.PRESETS
        director = TagDirector(tl, scenes, loud, bright, fps, W, TAG_BASE + 14, height=m.get("height", 300), rig=rig, presets=presets)
    captions_srt(proj, spec, vdir, tl)
    out = proj / "build" / ("short" + ("_draft" if a.draft else "") + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-i", str(mix), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)],
                          stdin=subprocess.PIPE)
    cover_at = spec.get("cover_at", min(1.0, tl[0]["dur"] * 0.5) if full else tl[0]["dur"] * 0.8)
    for seg in tl:
        for f in range(int(round(seg["dur"] * fps))):
            t = f / fps
            img = frame(seg, t, director)
            if abs(seg["t0"] + t - cover_at) < 0.5 / fps:
                img.convert("RGB").save(proj / "build" / "cover.jpg", quality=92)
            ff.stdin.write(img.convert("RGB").tobytes())
        print(f"[render] {seg['id']} {seg['dur']:.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    print("[done]", out)


if __name__ == "__main__":
    main()
