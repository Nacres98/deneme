#!/usr/bin/env python3
"""Channel pulse: public views and likes of the newest uploads (YouTube's public channel feed, no key), saved and compared.

    python3 -m tools.analytics.pulse            # take a snapshot, then report
    python3 -m tools.analytics.pulse --report   # report only, no network

Each snapshot is appended to analytics/snapshots.csv. The report gives views at the same age (6/12/18/24/48/72 h) for every video,
so a new one is compared with the earlier ones fairly, plus the current speed and whether a video has stopped.
Not in the feed: "chose to watch" %, retention, countries, comments. Those come from Studio (the user's Chrome report)."""
import csv, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "analytics/snapshots.csv"; HEAD = ["taken_utc", "channel", "video_id", "published_utc", "views", "likes", "title"]
CH = {"Boxhead Buddy": "UCjBNo2R-TD_AYcuIp1rXJUA", "Odd Door Studios": "UCOLD-jHXdN9aknZM8T64n5Q"}
N = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}; AGES = (6, 12, 18, 24, 48, 72); TR = timezone(timedelta(hours=3))


def snap():
    now = datetime.now(timezone.utc).replace(microsecond=0); rows = []
    for name, cid in CH.items():
        x = ET.fromstring(urllib.request.urlopen(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", timeout=30).read())
        for e in x.findall("a:entry", N):
            c = e.find("m:group/m:community", N); st = c.find("m:statistics", N) if c is not None else None; lk = c.find("m:starRating", N) if c is not None else None
            if st is None: continue   # a video without public numbers yet
            rows.append([now.isoformat(), name, e.find("yt:videoId", N).text, e.find("a:published", N).text, st.get("views"), lk.get("count") if lk is not None else "", e.find("a:title", N).text])
    new = not OUT.exists()
    with OUT.open("a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(HEAD)
        w.writerows(rows)
    print(f"saved {len(rows)} videos at {now.astimezone(TR):%d.%m %H:%M} TR")


def at(pts, h):
    """Views at age h: between the two neighbouring snapshots, only when they are close enough to mean something."""
    for (a, v), (b, w) in zip(pts, pts[1:]):
        if a <= h <= b and b - a <= max(7, h * .35): return round(v + (w - v) * (h - a) / max(1e-6, b - a))


def verdict(pts):
    """'Stopped' needs a window of at least 10 h: one quiet hour between two pushes is normal."""
    age, v = pts[-1]; old = [p for p in pts[1:] if age - p[0] >= 10]   # pts[0] is the upload itself, not a measurement
    last = [p for p in pts[1:] if age - p[0] >= 2]; sp = (v - last[-1][1]) / (age - last[-1][0]) if last else None
    if age < 18 or not old: return sp, "too early to say" if age < 18 else "needs a second look (10 h apart)"
    g = (v - old[-1][1]) / (age - old[-1][0]); day = g * 24 / max(v, 1)
    return sp, f"{'STOPPED' if day < .03 or g < 2 else 'slowing' if day < .15 else 'RISING'} (+{g:.1f} views/h, +{day:.0%} a day)"


def report():
    vids = {}
    for r in csv.DictReader(OUT.open()):
        p = datetime.fromisoformat(r["published_utc"]); t = datetime.fromisoformat(r["taken_utc"])
        q = vids.setdefault((r["channel"], r["video_id"]), dict(p=p, pts=[])); q["pts"].append(((t - p).total_seconds() / 3600, int(r["views"]))); q.update(title=r["title"], likes=r["likes"])
    for ch in CH:
        print(f"\n== {ch}")
        for (c, i), q in sorted(vids.items(), key=lambda k: k[1]["p"], reverse=True):
            if c != ch: continue
            pts = sorted([(0.0, 0)] + q["pts"]); sp, v = verdict(pts); same = {h: at(pts, h) for h in AGES}
            lk = f"{100 * int(q['likes'] or 0) / max(1, pts[-1][1]):.1f}%"
            print(f"{q['p'].astimezone(TR):%d.%m %H:%M} | {q['title'][:58]} | age {pts[-1][0]:.0f} h | views {pts[-1][1]} | likes {q['likes']} ({lk}) | now {'-' if sp is None else f'{sp:.0f}/h'} | {v}"
                  + (" | at " + ", ".join(f"{h}h {n}" for h, n in same.items() if n is not None) if any(n is not None for n in same.values()) else ""))


if __name__ == "__main__":
    if "--report" not in sys.argv: snap()
    report()
