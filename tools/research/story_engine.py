#!/usr/bin/env python3
"""Story engine for Shorts: find what already works, then write OUR OWN stories from it.

    python3 -m tools.research.story_engine scan  channels/<slug> [--per 20] [--top 40]
    python3 -m tools.research.story_engine news  channels/<slug> news.json      # import news Claude found (WebSearch)
    python3 -m tools.research.story_engine check channels/<slug>                 # validate story cards

1. scan  - searches YouTube (metadata only) with the Shorts-style questions in `research/story_queries.txt`, keeps
           videos ≤ 75 s, ranks them by views and views/day, groups them into topics, and writes
           `research/signals_<date>.md/.json`: the questions audiences already watch, with the competitor examples.
2. news  - merges current news items (title, url, date, why) into the same signals file. Claude collects them with its
           web search tool (official/primary links preferred) because news hosts are not reachable from the container.
3. cards - Claude writes story cards in `channels/<slug>/stories/<id>.json` (schema below) from the signals: a hook
           question, 5-8 beats (question -> someone tries -> backfire fact -> reaction -> loop), sourced facts.
           `check` validates them so every card is ready for the make-short skill.

Competitor and news items are TOPIC SIGNALS only: never copy a script, title wording, character, thumbnail or footage.

Story card schema:
{"id": "airplane-mode", "title": "<= 60 chars", "format": "can-we | setup-fails | story",
 "signal": ["url of the competitor video or news item that proves demand"],
 "hook": "the first line, a question, <= 12 words",
 "beats": [{"text": "narration line", "visual": "what we see", "fact": 0}],   # fact = index into facts, optional
 "facts": [{"claim": "...", "label": "confirmed|reported|our math|illustrative", "url": "https://..."}],
 "payoff": "the reaction / punchline", "loop": "how the last line leads back to the hook",
 "score": {"curiosity": 1-5, "visual": 1-5, "facts": 1-5, "us": 1-5}}
"""
import argparse, json, re, subprocess, sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

STOP = set("the a an of to in on is are why what how do does you your can we it its for with and or if my this that be "
           "really actually happens happen when shorts short facts fact explained".split())


def _search(q, n):
    r = subprocess.run(["yt-dlp", "--no-warnings", "-J", "--flat-playlist", f"ytsearch{n}:{q}"],
                       capture_output=True, text=True, timeout=180)
    try:
        return [e for e in json.loads(r.stdout).get("entries", []) if e and e.get("id")]
    except Exception:
        return []


def _key(title):
    w = [x for x in re.findall(r"[a-z]+", title.lower()) if x not in STOP and len(x) > 2]
    return " ".join(sorted(set(w))[:4])


def _stem(w):
    return w[:-1] if w.endswith("s") and len(w) > 4 else w


def _relevant(q, title):
    """At least two topic words of the question appear in the title (one if the question has only one)."""
    qw = {_stem(w) for w in re.findall(r"[a-z0-9]+", q.lower()) if w not in STOP and len(w) > 2 and w != "shorts"}
    tw = {_stem(w) for w in re.findall(r"[a-z0-9]+", title.lower())}
    return len(qw & tw) >= min(2, len(qw))


def scan(chan, per, top):
    qf = chan / "research" / "story_queries.txt"
    qs = [l.strip() for l in qf.read_text().splitlines() if l.strip() and not l.startswith("#")]
    seen, rows = set(), []
    for q in qs:
        for e in _search(q if "#shorts" in q else q + " #shorts", per):  # plain searches return mostly long videos
            if e["id"] in seen or not e.get("view_count") or (e.get("duration") or 999) > 75:
                continue
            if not _relevant(q, e.get("title", "")):  # drop memes/ads that only share the search slot
                continue
            seen.add(e["id"])
            rows.append({"id": e["id"], "title": e.get("title", ""), "channel": e.get("channel") or e.get("uploader") or "",
                         "views": e["view_count"], "dur": e.get("duration"), "query": q,
                         "url": f"https://www.youtube.com/shorts/{e['id']}"})
        print(f"[scan] {q!r}: {len(rows)} so far", file=sys.stderr)
    rows.sort(key=lambda r: -r["views"])
    groups = defaultdict(list)
    for r in rows:
        groups[r["query"]].append(r)
    topics = sorted(({"query": q, "total_views": sum(x["views"] for x in v), "best": v[:3]} for q, v in groups.items()),
                    key=lambda t: -t["total_views"])
    return {"date": date.today().isoformat(), "kind": "competitor", "top": rows[:top], "topics": topics, "news": []}


def write(chan, sig):
    out = chan / "research" / f"signals_{sig['date']}"
    out.with_suffix(".json").write_text(json.dumps(sig, indent=1, ensure_ascii=False))
    L = [f"# Story signals · {sig['date']}", "",
         "Topic signals only (what audiences already watch). Write our own story; never copy titles, scripts or art.", "",
         "## Questions that pull views (sum of the top Shorts per search)", "", "| Question searched | Views (top Shorts) | Best example |", "|---|---|---|"]
    for t in sig["topics"]:
        b = t["best"][0] if t["best"] else None
        L.append(f"| {t['query']} | {t['total_views']:,} | " + (f"[{b['title'][:60]}]({b['url']}) · {b['channel']} · {b['views']:,}" if b else "-") + " |")
    L += ["", "## Top competitor Shorts", "", "| Views | Length | Title | Channel |", "|---|---|---|---|"]
    for r in sig["top"]:
        L.append(f"| {r['views']:,} | {r['dur'] or '-'}s | [{r['title'][:70]}]({r['url']}) | {r['channel']} |")
    if sig.get("news"):
        L += ["", "## News signals", "", "| Date | Item | Why it can be a Short |", "|---|---|---|"]
        for n in sig["news"]:
            L.append(f"| {n.get('date', '')} | [{n['title'][:80]}]({n['url']}) | {n.get('why', '')} |")
    out.with_suffix(".md").write_text("\n".join(L) + "\n")
    print(out.with_suffix(".md"))


def latest(chan):
    fs = sorted((chan / "research").glob("signals_*.json"))
    return json.loads(fs[-1].read_text()) if fs else {"date": date.today().isoformat(), "top": [], "topics": [], "news": []}


def check(chan):
    bad = 0
    for f in sorted((chan / "stories").glob("*.json")):
        c, errs = json.loads(f.read_text()), []
        for k in ("id", "title", "format", "signal", "hook", "beats", "facts", "payoff", "loop", "score"):
            if k not in c:
                errs.append(f"missing {k}")
        if len(c.get("title", "")) > 60: errs.append("title > 60 chars")
        skel = "skeleton" in c   # stake -> ask -> twist -> steps (shorts_playbook.md): a stake hook may be a statement
        if len(c.get("hook", "").split()) > (14 if skel else 12): errs.append("hook too long")
        if not skel and not c.get("hook", "").rstrip().endswith("?") and c.get("format") == "can-we": errs.append("can-we hook is not a question")
        nb = len(c.get("beats", []))
        lo, hi = (7, 11) if skel else {"can-we": (5, 9), "setup-fails": (9, 15), "story": (8, 14)}.get(c.get("format"), (5, 15))
        if not lo <= nb <= hi: errs.append(f"{nb} beats (want {lo}-{hi})")
        words = sum(len(b.get("text", "").split()) for b in c.get("beats", []))
        wlo, whi = (70, 120) if skel else (45, 85)
        if (skel or c.get("format") == "can-we") and not wlo <= words <= whi: errs.append(f"{words} words (want {wlo}-{whi})")
        if skel and not any("ASK " in b.get("visual", "") for b in c.get("beats", [])[:4]):
            errs.append("skeleton: no big-question (ask) scene in the first 4 beats")
        for i, fa in enumerate(c.get("facts", [])):
            if fa.get("label") not in ("confirmed", "reported", "our math", "illustrative"): errs.append(f"fact {i} label")
            if fa.get("label") != "illustrative" and not str(fa.get("url", "")).startswith("http"): errs.append(f"fact {i} has no link")
        for b in c.get("beats", []):
            if b.get("fact") is not None and b["fact"] >= len(c.get("facts", [])): errs.append("beat points to a missing fact")
            if not b.get("visual"): errs.append("beat without a visual")
        texts = [b.get("text", "") for b in c.get("beats", [])]
        if texts and re.search(r"basically said|\bsaid:", texts[-1], re.I): errs.append("ending is an object quote (end on the answer + loop)")
        link = re.compile(r"^(but|so|that.s|thats|because|then|and|now|which|this|even|still|plus|it|the trick|one|two|three|first|keep|say|you.d|the problem|that means)\b", re.I)
        loose = [i + 1 for i, t in enumerate(texts[1:], 1) if not link.search(t.strip())]
        if len(loose) > len(texts) // 3: errs.append(f"weak flow: beats {loose} don't follow from the one before (start with but/so/that's why/then)")
        sc = c.get("score", {}); tot = sum(sc.values()) if sc else 0
        if tot < 15: errs.append(f"score {tot}/20 (< 15: rewrite or drop)")
        bad += bool(errs)
        print(f"{'FAIL' if errs else 'OK  '} {f.name}  score {tot}/20  {len(c.get('beats', []))} beats, {words} words" + ("".join(f"\n      - {e}" for e in errs)))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["scan", "news", "check"]); ap.add_argument("chan"); ap.add_argument("file", nargs="?")
    ap.add_argument("--per", type=int, default=20); ap.add_argument("--top", type=int, default=40)
    a = ap.parse_args(); chan = Path(a.chan)
    if a.cmd == "scan":
        sig = scan(chan, a.per, a.top); sig["news"] = latest(chan).get("news", []) if (chan / "research").glob("signals_*.json") else []
        write(chan, sig)
    elif a.cmd == "news":
        sig = latest(chan); items = json.loads(Path(a.file).read_text())
        urls = {n["url"] for n in sig.get("news", [])}
        sig.setdefault("news", []).extend(n for n in items if n["url"] not in urls); sig["date"] = sig.get("date") or date.today().isoformat()
        write(chan, sig)
    else:
        sys.exit(1 if check(chan) else 0)


if __name__ == "__main__":
    main()
