#!/usr/bin/env python3
"""Retention QA for a rendered explainer video or Short. Run after every render, fix every FAIL before delivery.

    python3 -m tools.explainer.qa channels/<slug>/videos/<id>     # long video (build/video.mp4)
    python3 -m tools.explainer.qa channels/<slug>/shorts/<id>     # Short (build/short.mp4)

Checks (see channels/retention_playbook.md for the why):
  empty    content area has (almost) nothing on it at a sampled moment        FAIL
  late     a scene's first anchored element appears after half the scene      WARN (>0.5) / FAIL (>0.8)
  anchor   an anchor word was not found in the narration (fell back to default)  WARN
  long     a scene is longer than 12 s (one visual on screen too long)         WARN
  repeat   the same visual type 3+ scenes in a row                            WARN
  mix      one visual type is more than 25% of the scenes                     WARN
  subs     a caption word that is not in the script (whisper mishearing)       FAIL -> add to edit.json "sub_fix"
  words    a narration sentence longer than 28 words (hard to follow)          WARN
  length   long video outside edit.json length_target (default 3.5–8 min) / Short over 59 s                WARN
Exit code 1 if any FAIL.
"""
import io, json, re, subprocess, sys
from pathlib import Path

from PIL import Image


def frame_ink(video, t, box, scale):
    """Share of 'ink' pixels (clearly brighter than the dark background) in the content box at time t."""
    x, y, w, h = box
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
                          "-vf", f"crop={w}:{h}:{x}:{y},scale={w // scale}:{h // scale}", "-f", "image2pipe", "-vcodec", "ppm", "-"],
                         capture_output=True).stdout
    if not out:
        return 1.0
    px = Image.open(io.BytesIO(out)).convert("L").tobytes()
    return sum(1 for p in px if p > 110) / len(px)


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def main():
    proj = Path(sys.argv[1]).resolve()
    spec = json.loads((proj / "edit.json").read_text())
    short = (proj / "build" / "short.mp4").exists() and not (proj / "build" / "video.mp4").exists()
    video = proj / "build" / ("short.mp4" if short else "video.mp4")
    tl = json.loads((proj / "build" / "timeline.json").read_text())
    scenes = {s["id"]: s for s in spec["scenes"]}
    box, scale = ((0, 560, 1080, 480), 6) if short else ((110, 130, 1700, 680), 10)
    issues = []

    def add(level, sid, kind, msg):
        issues.append((level, sid, kind, msg))

    # --- per scene: empty frames, late / missing anchors, long scenes
    for seg in tl["scenes"]:
        sid, t0, dur = seg["id"], seg["t0"], seg["dur"]
        for f in (0.12, 0.3, 0.6, 0.9):
            if frame_ink(video, t0 + dur * f, box, scale) < 0.004:
                add("FAIL", sid, "empty", f"almost nothing on screen at {t0 + dur * f:.1f}s ({int(f * 100)}% into the scene)")
                break
        for b in seg.get("beats", []):
            v = b["visual"]; ts = v.get("_t") or []
            at = v.get("at") or []
            for i, w in enumerate(at):
                if w and (i >= len(ts) or ts[i] is None):
                    add("WARN", sid, "anchor", f"anchor '{w}' not found in the narration (default timing used)")
            first = next((x for x in ts if x is not None), None)
            if at and at[0] is None:
                first = 0.0  # index 0 null = the visual starts at once
            bd = b["end"] - b["start"]
            if first is not None and bd > 2 and first / bd > 0.5:
                add("FAIL" if first / bd > 0.8 else "WARN", sid, "late",
                    f"first anchored element appears at {first:.1f}s of {bd:.1f}s ({int(100 * first / bd)}%); give index 0 null or an earlier word")
        if dur > 12:
            add("WARN", sid, "long", f"{dur:.1f}s on one scene; split it or add a beat")

    # --- visual variety
    types = [s["visual"]["type"] for s in spec["scenes"] if s["visual"]["type"] != "title"]
    run = 1
    for i in range(1, len(types)):
        run = run + 1 if types[i] == types[i - 1] else 1
        if run == 3:
            add("WARN", spec["scenes"][i]["id"], "repeat", f"'{types[i]}' three scenes in a row")
    for ty in set(types):
        if types.count(ty) / max(len(types), 1) > 0.25 and len(types) > 8:
            add("WARN", "-", "mix", f"'{ty}' is {types.count(ty)}/{len(types)} scenes")

    # --- captions vs script
    script = " ".join(s["text"] for s in spec["scenes"])
    known = {norm(w) for w in re.split(r"[\s\-–—/]+", script)} | set(spec.get("sub_fix", {}).values())
    known = {norm(k) for k in known}
    srt = proj / "build" / "captions.srt"
    if srt.exists():
        bad = {}
        for line in srt.read_text().splitlines():
            if "-->" in line or line.strip().isdigit() or not line.strip():
                continue
            for w in re.split(r"[\s\-–—/]+", line):
                n = norm(w)
                if n and not re.search(r"\d", n) and n not in known and n.rstrip("s") not in known and n + "s" not in known:
                    bad[n] = bad.get(n, 0) + 1
        for w, k in sorted(bad.items()):
            add("FAIL", "-", "subs", f"caption word '{w}' ({k}x) is not in the script; add it to edit.json \"sub_fix\"")

    # --- sentence length, total length
    for s in spec["scenes"]:
        for sent in re.split(r"(?<=[.!?])\s+", s["text"]):
            if len(sent.split()) > 28:
                add("WARN", s["id"], "words", f"{len(sent.split())}-word sentence: split it")
    total = tl["total"]
    if short and total > 59:
        add("WARN", "-", "length", f"Short is {total:.1f}s (> 59 s)")
    lo, hi = spec.get("length_target", [3.5, 8])  # minutes; long-form plan (2026-12-11) sets [8, 12] in edit.json
    if not short and not lo * 60 <= total <= hi * 60:
        add("WARN", "-", "length", f"video is {total / 60:.1f} min (target {lo}–{hi})")

    for lvl, sid, kind, msg in sorted(issues, key=lambda x: (x[0] != "FAIL", x[1])):
        print(f"{lvl:4} {sid:5} {kind:7} {msg}")
    nf = sum(1 for i in issues if i[0] == "FAIL")
    print(f"[qa] {video.relative_to(proj.parents[2])}: {nf} FAIL, {len(issues) - nf} WARN, {total:.1f}s")
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
