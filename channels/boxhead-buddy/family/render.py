"""Render beats: /root/.venvs/bpy/bin/python render.py <scene> [<scene> ...] [--still 0.4,1.0,1.6] [--pct 50] [--samples 6] [--look]: realistic house (look.py), frames go to build/frames2"""
import sys, time, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import bpy  # noqa: E402
from tools.skit3d import family as F, kit as K  # noqa: E402
import look as LOOK, plan, scenes, scenes2, scenes3, scenes4, scenes5, scenes6, scenes7  # noqa: E402,F401

A = sys.argv[1:]; opt = lambda n, d: A[A.index(n) + 1] if n in A else d
names = []
for a in A:
    if a.startswith("--"): break
    names.append(a)
still = opt("--still", None); pct = int(opt("--pct", 50)); smp = int(opt("--samples", 6)); F.AUD = str(HERE / "audio" / "gen")
PK, PN = map(int, opt('--part', '0/1').split('/'))   # --part k/n: every n-th frame, for several workers on one beat
dur = {i: d for s in [*plan.VIDEOS, *plan.STORIES] for i, d in plan.shots(s)}
for n in names:
    try:
        sc = K.reset(pct, smp); sc.cycles.adaptive_threshold = 0.05; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.denoising_prefilter = "FAST"; sc.cycles.denoising_quality = "BALANCED"; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(opt('--threads', 1)); sc.view_settings.exposure = 0.3; K.paint_face.__defaults__[4].clear(); K.paint_frog_mouth.__defaults__[2].clear()
        fn, ev, _ = scenes.SC[n]; F.EV[:] = ev; upd = fn(); LK = '--look' in A; LK and (scenes5.finish(n) if n.startswith('bl_') else scenes6.finish(n) if n.startswith(('of_', 'pj_')) else (LOOK.apply(n), 'mh4' in bpy.data.objects and scenes4.finish(n))); out = HERE / "build" / ("stills" if still else "frames2" if "--look" in A else "frames") / n; out.mkdir(parents=True, exist_ok=True)
        ts = [float(x) for x in still.split(",")] if still else [i / 30 for i in range(round(dur[n] * 30))]
        for i, t in enumerate(ts):
            f = out / (f"t{t:.2f}.png" if still else f"f{i:04d}.png")
            if not still and (f.exists() or i % PN != PK): continue
            t0 = time.time(); upd(t); u = time.time() - t0; sc.render.filepath = str(f); bpy.ops.render.render(write_still=True); print(f"[{n}] {i + 1}/{len(ts)} upd {u:.1f}s total {time.time() - t0:.1f}s", flush=True)
    except Exception:
        traceback.print_exc(); print("FAILED", n, flush=True)
