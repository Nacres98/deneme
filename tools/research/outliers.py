#!/usr/bin/env python3
"""Find proven, high-view videos in a channel's niche ("outliers") as a starting point for ORIGINAL videos.

    python3 -m tools.research.outliers channels/behind-the-price [--per 25] [--top 30] [--shorts]

Reads `research/queries.txt` (one search per line) in the channel folder, searches YouTube (yt-dlp, metadata only,
no video download), then ranks by an outlier score:
    score = views / max(channel subscribers, 1000)  (how far the video beat its channel's normal reach)
plus views per day since upload. Writes `research/outliers_<date>.md` + `.json`, and fetches English
auto-captions of the top N into `research/transcripts/<id>.txt` for structure study (hook, beats, pacing).

Other creators' videos are STYLE AND TOPIC references only: never copy their script, title wording, footage or
thumbnails. Use them to learn which questions audiences click on, then answer the question our own way with
official sources (facts.md) and our own animation.
"""
import argparse, json, re, subprocess, sys
from datetime import date, datetime
from pathlib import Path


def ytdlp_json(args, timeout=180):
    r = subprocess.run(["yt-dlp", "--no-warnings", "-J", *args], capture_output=True, text=True, timeout=timeout)
    return json.loads(r.stdout) if r.stdout.strip() else None


def search(q, n):
    d = ytdlp_json(["--flat-playlist", f"ytsearch{n}:{q}"])
    return [e for e in (d or {}).get("entries", []) if e and e.get("id")]


def details(vid):
    try:
        return ytdlp_json(["--skip-download", "--ignore-no-formats-error", f"https://www.youtube.com/watch?v={vid}"], timeout=90)
    except Exception:
        return None


def heat_summary(hm, dur):
    """'Most replayed' heatmap -> where viewers rewatch (peaks) and how much interest is left after the intro."""
    if not hm:
        return {}
    v = [h["value"] for h in hm]
    peaks = sorted(range(len(hm)), key=lambda i: -v[i])
    out, used = [], []
    for i in peaks:
        if i < 2 or any(abs(i - j) < 3 for j in used):
            continue
        used.append(i); out.append(f"{int(hm[i]['start_time']) // 60}:{int(hm[i]['start_time']) % 60:02d} ({v[i]:.2f})")
        if len(out) == 3:
            break
    after_intro = sum(v[2:6]) / 4 if len(v) > 6 else None
    return {"peaks": out, "after_intro": round(after_intro, 2) if after_intro is not None else None}


def vtt_to_text(vtt):
    lines, seen = [], set()
    for ln in vtt.splitlines():
        if "-->" in ln or ln.startswith(("WEBVTT", "Kind:", "Language:")) or not ln.strip():
            continue
        ln = re.sub(r"<[^>]+>", "", ln).strip()
        if ln and ln not in seen:
            seen.add(ln); lines.append(ln)
    return " ".join(lines)


def transcript(vid, out_dir):
    out = out_dir / f"{vid}.txt"
    if out.exists():
        return out
    tmp = out_dir / f"_{vid}"
    subprocess.run(["yt-dlp", "--no-warnings", "--skip-download", "--write-auto-subs", "--write-subs", "--sub-langs", "en.*,en",
                    "--sub-format", "vtt", "-o", str(tmp), f"https://www.youtube.com/watch?v={vid}"],
                   capture_output=True, text=True, timeout=120)
    vtts = sorted(out_dir.glob(f"_{vid}*.vtt"))
    if vtts:
        out.write_text(vtt_to_text(vtts[0].read_text(errors="ignore")))
    for f in out_dir.glob(f"_{vid}*"):
        f.unlink()
    return out if out.exists() else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("channel")
    ap.add_argument("--per", type=int, default=25, help="results per search")
    ap.add_argument("--top", type=int, default=30, help="videos to look up in detail")
    ap.add_argument("--transcripts", type=int, default=0, help="auto-captions of the top N (often blocked by YouTube's bot check)")
    ap.add_argument("--shorts", action="store_true", help="rank Shorts (<= 70 s) instead of long videos")
    ap.add_argument("--md-only", metavar="JSON", help="rebuild the .md table from an existing outliers json (no searching)")
    a = ap.parse_args()
    cdir = Path(a.channel).resolve(); rdir = cdir / "research"; rdir.mkdir(exist_ok=True)
    if a.md_only:
        rows = json.loads(Path(a.md_only).read_text()); write_md(rdir, Path(a.md_only).stem.replace("outliers_", ""), rows, a.shorts); return
    queries = [q.strip() for q in (rdir / "queries.txt").read_text().splitlines() if q.strip() and not q.startswith("#")]
    pool = {}
    for q in queries:
        for e in search(q + (" #shorts" if a.shorts else ""), a.per):
            dur = e.get("duration") or 0
            if (a.shorts and dur and dur <= 70) or (not a.shorts and 150 <= dur <= 2400):
                e["query"] = q
                pool.setdefault(e["id"], e)
        print(f"[search] {q}: pool {len(pool)}", file=sys.stderr)
    cand = sorted(pool.values(), key=lambda e: -(e.get("view_count") or 0))[: a.top]
    rows = []
    for e in cand:
        d = details(e["id"]) or {}
        subs = d.get("channel_follower_count") or 0
        views = d.get("view_count") or e.get("view_count") or 0
        up = d.get("upload_date")
        days = max((date.today() - datetime.strptime(up, "%Y%m%d").date()).days, 1) if up else None
        rows.append({"id": e["id"], "title": d.get("title") or e.get("title"), "channel": d.get("channel") or e.get("channel"),
                     "views": views, "subs": subs, "duration": d.get("duration") or e.get("duration"),
                     "upload": up, "views_per_day": round(views / days) if days else None,
                     "score": round(views / max(subs, 1000), 2), "likes": d.get("like_count"),
                     "chapters": [c.get("title") for c in (d.get("chapters") or [])][:12], "query": e["query"],
                     "heat": heat_summary(d.get("heatmap"), d.get("duration")), "comments": d.get("comment_count"),
                     "thumb": f"https://i.ytimg.com/vi/{e['id']}/hqdefault.jpg", "url": f"https://www.youtube.com/watch?v={e['id']}"})
        print(f"[detail] {rows[-1]['score']:>7} {views:>10,} {rows[-1]['title'][:70]}", file=sys.stderr)
    rows.sort(key=lambda r: -r["score"])
    tdir = rdir / "transcripts"; tdir.mkdir(exist_ok=True)
    for r in rows[: a.transcripts]:
        p = transcript(r["id"], tdir)
        r["transcript"] = str(p.relative_to(cdir)) if p else None
    tag = ("shorts_" if a.shorts else "") + date.today().isoformat()
    (rdir / f"outliers_{tag}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    write_md(rdir, tag, rows, a.shorts)


def write_md(rdir, tag, rows, shorts):
    a = argparse.Namespace(shorts=shorts)
    # a big channel reporting < 1000 subscribers (seen with Business Insider: 106) is a yt-dlp glitch: rank those last
    for r in rows:
        r["subs_unreliable"] = r["subs"] < 1000 and r["views"] > 200_000
    rows = sorted(rows, key=lambda r: (r["subs_unreliable"], -r["score"]))
    md = [f"# Outliers ({'Shorts' if a.shorts else 'long videos'}) · {date.today()}",
          "", "Score = views ÷ channel subscribers (how far a video beat its channel's normal reach). Style/topic reference only.", "",
          "Rewatch peaks = 'most replayed' moments (the strongest beats). Intro hold = average interest right after the hook (0–1).", "",
          "| # | Score | Views | Subs | Views/day | Length | Intro hold | Rewatch peaks | Title | Channel |", "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        ln = f"{(r['duration'] or 0) // 60}:{(r['duration'] or 0) % 60:02d}"
        h = r.get("heat") or {}
        hold = h.get("after_intro"); peaks = ", ".join(h.get("peaks") or []) or "-"
        md.append(f"| {i} | {str(r['score']) + ' (subs?)' if r['subs_unreliable'] else r['score']} | {r['views']:,} | {r['subs']:,} | {r['views_per_day'] or '-'} | {ln} | "
                  f"{hold if hold is not None else '-'} | {peaks} | [{r['title'].replace('|', '/')}]({r['url']}) | {r['channel']} |")
    (rdir / f"outliers_{tag}.md").write_text("\n".join(md) + "\n")
    print(rdir / f"outliers_{tag}.md")


if __name__ == "__main__":
    main()
