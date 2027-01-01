#!/usr/bin/env python3
"""Password-protected upload panel for both channels.

Scans channels/<slug>/ (channel_setup.md, branding/, videos/*/youtube_upload.md, videos/*/build/)
and writes a static site to panel_dist/: index.html + encrypted blobs. Everything (manifest, images,
video, upload packs) is AES-256-GCM encrypted with a key derived from the password (PBKDF2-SHA256),
so the files are unreadable without it. The page decrypts in the browser.

    PANEL_PASSWORD=... python3 -m tools.panel.build_panel      # or put the password in .panel_password
    python3 -m tools.panel.build_panel --new-password          # generate one, saved to .panel_password

Then publish panel_dist/ as the artifact (index.html + d/*.txt (base64 of IV+ciphertext)). Video files above CHUNK bytes are split.
"""
import argparse, base64, hashlib, hmac, io, json, os, re, secrets, shutil, subprocess, zipfile
from datetime import datetime
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "panel_dist"
PWFILE = ROOT / ".panel_password"
SALTFILE = Path(__file__).parent / "salt.txt"
ITER = 600_000
CHUNK = 20 * 1024 * 1024
DELETED = Path(__file__).parent / "deleted.json"  # videos removed from the panel; never re-added
CHANNEL_ORDER = ["boxhead-buddy", "night-cleaner", "plot-twist-you"]  # 2026-12-28 user: Odd Door Studios takes the place of runway-logic (files kept in the repo)
COLORS = {"economy": {"bg": "#0b1a2e", "accent": "#ffd400", "support": "#2ecc71"},
          "aviation": {"bg": "#181d24", "accent": "#ff8a3d", "support": "#4fc3f7"},
          "story": {"bg": "#1c1630", "accent": "#ffd640", "support": "#ff5470"},
          "ocean": {"bg": "#06162a", "accent": "#ffc400", "support": "#5adce6"},
          "blocky": {"bg": "#1d1a2b", "accent": "#ff8028", "support": "#78c45a"},
          "cinema": {"bg": "#0c1f26", "accent": "#f0c878", "support": "#4fb3a5"}}


class Vault:
    def __init__(self, password):
        # salt is public (it is in index.html too); keeping it fixed keeps file ids stable between builds,
        # so a republish only uploads new files and removes the ones that are gone
        if not SALTFILE.exists():
            SALTFILE.write_text(secrets.token_hex(16) + "\n")
        self.salt = bytes.fromhex(SALTFILE.read_text().strip())
        self.key = PBKDF2HMAC(hashes.SHA256(), 32, self.salt, ITER).derive(password.encode())
        self.aes = AESGCM(self.key)
        self.blobs = {}

    def enc(self, data):
        iv = secrets.token_bytes(12)
        return iv + self.aes.encrypt(iv, data, None)

    def add(self, data, name):
        """Store bytes; returns {'parts': [...], 'size', 'name'}."""
        fid = hmac.new(self.key, data, hashlib.sha256).hexdigest()[:20]
        parts = []
        for i in range(0, max(len(data), 1), CHUNK):
            pid = f"{fid}{i // CHUNK}"
            self.blobs[pid] = self.enc(data[i:i + CHUNK])
            parts.append(pid)
        return {"parts": parts, "size": len(data), "name": name}


def md_sections(text):
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^##\s+(.*)", line)
        if m:
            cur = m.group(1).strip(); out[cur] = []
        elif cur:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def find(sections, word):
    for k, v in sections.items():
        if word.lower() in k.lower():
            return v
    return ""


def code_block(s):
    m = re.search(r"```[a-z]*\n(.*?)```", s, re.S)
    return m.group(1).strip() if m else ""


def duration(p):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                           capture_output=True, text=True)
        return float(r.stdout.strip())
    except Exception:
        return None


def video_entry(vdir, V, kind="long", uid=""):
    up = vdir / "youtube_upload.md"
    if not up.exists():
        return None
    secs = md_sections(up.read_text())
    titles = [re.sub(r"^-\s*[A-Z]:\s*", "", l).strip() for l in find(secs, "Title").splitlines() if l.startswith("-")]
    desc = code_block(find(secs, "Description"))
    chapters = [{"t": m.group(1), "label": m.group(2)} for m in re.finditer(r"^(\d{1,2}:\d{2}(?::\d{2})?)\s+(.+)$", desc, re.M)]
    tags = find(secs, "Tags").strip()
    settings = [re.sub(r"^\s*-\s*", "", l) for l in find(secs, "Settings").splitlines() if l.strip().startswith("-")]
    settings = [re.sub(r"[*`]", "", s) for s in settings]
    ref_sec = find(secs, "Referans videolar")   # links the user opens to compare our result with the reference
    refs = [{"t": m.group(1), "url": m.group(2), "note": m.group(3).strip(" ·")} for m in re.finditer(r"^- \[(.+?)\]\((https://[^)\s]+)\)(.*)$", ref_sec, re.M)]
    ref_note = " ".join(l for l in ref_sec.splitlines() if l.strip() and not l.startswith("- "))
    thumb_sec = find(secs, "Thumbnail")
    mm = re.search(r"thumbnail_([A-Z])\.jpg", thumb_sec)
    main_t = mm.group(1) if mm else ("A" if kind == "long" else "kapak")
    b = vdir / "build"
    thumbs = []
    for p in sorted(b.glob("thumbnail_*.jpg")) + ([b / "cover.jpg"] if (b / "cover.jpg").exists() else []):
        letter = "kapak" if p.stem == "cover" else p.stem.split("_")[-1]
        thumbs.append({"label": letter, "main": letter == main_t, "file": V.add(p.read_bytes(), p.name)})
    thumbs.sort(key=lambda t: not t["main"])
    srt = (b / "captions.srt").read_text() if (b / "captions.srt").exists() else ""
    files = []
    vid = b / ("video.mp4" if kind == "long" else "short.mp4")
    dur = duration(vid) if vid.exists() else None
    if vid.exists() and dur:  # dur is None while a render is still writing the file
        # added later by fit_videos(), in upload order, as long as the panel stays under its size limit
        files.append({"kind": "video", "label": "Final video (1080p, MP4)" if kind == "long" else "Final Short (1080×1920, MP4)",
                      "pending": str(vid), "name": f"{vdir.name}.mp4"})
    # upload pack: everything YouTube Studio asks for, in one zip
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(b.glob("thumbnail_*.jpg")):
            z.write(p, p.name)
        if srt:
            z.writestr("captions.srt", srt)
        z.writestr("titles.txt", "\n".join(titles) + "\n")
        z.writestr("description.txt", desc + "\n")
        z.writestr("tags.txt", tags + "\n")
        z.write(up, "youtube_upload.md")
    files.append({"kind": "zip", "label": "Upload pack (thumbnails, captions.srt, description, tags)",
                  "file": V.add(buf.getvalue(), f"{vdir.name}_upload_pack.zip")})
    if srt:
        files.append({"kind": "srt", "label": "Altyazı dosyası (captions.srt, YouTube'a direkt yüklenir)",
                      "file": V.add(srt.encode("utf-8"), f"{vdir.name}_captions.srt")})
    meta = json.loads((vdir / "panel.json").read_text()) if (vdir / "panel.json").exists() else {}
    ej = json.loads((vdir / "edit.json").read_text()) if (vdir / "edit.json").exists() else {}
    status = meta.get("status") or ("ready" if vid.exists() else "in_progress")
    return {"id": vdir.name, "uid": uid, "kind": kind, "titles": titles, "description": desc, "chapters": chapters, "tags": tags,
            "settings": settings, "refs": refs, "ref_note": ref_note, "thumbs": thumbs, "files": files, "srt": srt, "duration": dur,
            "status": status, "uploaded_url": meta.get("url", ""), "parent": ej.get("parent", ""),
            "built": datetime.fromtimestamp(vid.stat().st_mtime).strftime("%Y-%m-%d %H:%M") if vid.exists() else ""}


def zipped(name, text):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(name, text)
    return buf.getvalue()


def channel_entry(cdir, V):
    setup = (cdir / "channel_setup.md").read_text() if (cdir / "channel_setup.md").exists() else ""
    first = setup.splitlines()[0] if setup else cdir.name
    name = re.sub(r"^#\s*", "", first).split(":")[0].strip()
    cj = json.loads((cdir / "channel.json").read_text()) if (cdir / "channel.json").exists() else {}
    name = cj.get("channel_name", name)
    theme = cj.get("theme") or ("aviation" if "runway" in cdir.name else "economy")
    secs = md_sections(setup)
    hm = re.search(r"`(@[A-Za-z0-9_]+)`", find(secs, "handle"))
    status = re.search(r"\*\*Durum[^*]*\*\*\s*(.*)", find(secs, "handle"))
    br = cdir / "branding"
    brand = []
    for fn, label in [("avatar_800.jpg", "Profil resmi 800×800"), ("banner_2560x1440.jpg", "Banner 2560×1440")]:
        if (br / fn).exists():
            brand.append({"label": label, "file": V.add((br / fn).read_bytes(), f"{cdir.name}_{fn}")})
    gone = set(json.loads(DELETED.read_text())) if DELETED.exists() else set()
    vdirs = [d for d in sorted((cdir / "videos").glob("*")) if d.is_dir()] if (cdir / "videos").exists() else []
    videos = [v for v in (video_entry(d, V, "long", f"{cdir.name}/{d.name}") for d in vdirs if f"{cdir.name}/{d.name}" not in gone) if v]
    sdirs = [d for d in sorted((cdir / "shorts").glob("*")) if d.is_dir()] if (cdir / "shorts").exists() else []
    videos += [v for v in (video_entry(d, V, "short", f"{cdir.name}/shorts/{d.name}") for d in sdirs
                           if f"{cdir.name}/shorts/{d.name}" not in gone) if v]
    for v in videos:  # Shorts made from each long video (edit.json "parent" of the Short)
        if v["kind"] == "long":
            v["shorts"] = [s["titles"][0] if s["titles"] else s["id"] for s in videos if s["kind"] == "short" and s.get("parent") == v["id"]]
    done = {d.name.split("-")[0].zfill(2) for d in vdirs}
    upcoming = []
    sq = cdir / "shorts_ideas.json"  # Shorts-only channels (2026-12-15): the queue is the Shorts idea bank, not long-video ideas
    if sq.exists():
        made = {d.name.split("-", 1)[1] for d in sdirs if "-" in d.name}
        upcoming = [{"title": i["title"], "note": i.get("note", "Shorts fikri"), "kind": "short"}
                    for i in json.loads(sq.read_text())["ideas"] if i.get("slug") not in made]
    for p in (sorted((cdir / "ideas").glob("*.md")) if (cdir / "ideas").exists() and not sq.exists() else []):
        n = p.stem.split("_")[0].zfill(2)
        if n in done:
            continue
        head = p.read_text().splitlines()[0]
        upcoming.append({"title": re.sub(r"^#\s*(Video\s*\d+:\s*)?", "", head).strip(), "note": "fikir aşamasında"})
    if (cdir / "upcoming.json").exists():  # planned items without an idea file yet (Shorts, next topics)
        upcoming += json.loads((cdir / "upcoming.json").read_text())
    for u in upcoming:
        u.setdefault("kind", "short" if u["title"].lower().startswith("short") else "long")
    return {"slug": cdir.name, "name": name, "theme": theme, "colors": COLORS[theme],
            "handle": hm.group(1) if hm else "", "handle_note": re.sub(r"[`*]|\(bkz\. sohbet\):?", "", status.group(1)).strip(" :") if status else "",
            "about": code_block(find(secs, "Açıklama")), "brand": brand, "videos": videos,
            "upcoming": upcoming}


def schedule(chans):
    """Assign every not-yet-uploaded long video (and its Shorts) to upcoming slots; times in US Eastern, shown in Turkey time."""
    from datetime import date, time as dtime, timedelta
    from zoneinfo import ZoneInfo
    f = ROOT / "channels" / "schedule.json"
    if not f.exists():
        return {}
    cfg = json.loads(f.read_text())
    ny, tr = ZoneInfo("America/New_York"), ZoneInfo("Europe/Istanbul")
    start = max(date.fromisoformat(cfg["start"]), date.today() + timedelta(days=1))

    def at(d, hhmm):
        h, m = map(int, hhmm.split(":"))
        x = datetime.combine(d, dtime(h, m), ny)
        return {"tr": x.astimezone(tr).isoformat(), "et": x.strftime("%a %b %d, %H:%M ET")}

    events, rules = [], []
    for c in chans:
        r = cfg["channels"].get(c["slug"])
        if not r:
            continue
        hold = set(r.get("hold", []))  # ids of paused Shorts: they stay in the panel but get no calendar slot
        pend = lambda v: v["status"] != "uploaded" and v["id"] not in hold
        longs = [v for v in c["videos"] if v["kind"] == "long" and pend(v)]
        wds = r["long_weekdays"] if "long_weekdays" in r else [r["long_weekday"]]  # [] = Shorts-only channel
        cstart = max(start, date.fromisoformat(r["start"])) if r.get("start") else start  # a channel can launch later
        slots, d = [], cstart
        while len(slots) < len(longs):  # next free long-video days, in order
            if d.weekday() in wds:
                slots.append(d)
            d += timedelta(days=1)
        placed, used = set(), set()

        swd = r.get("short_weekdays", list(range(7)))  # Short days (default every day)

        def free_day(d):  # one Short per day, only on Short days, never on a long-video day
            while d.weekday() in wds or d in used or d.weekday() not in swd:
                d += timedelta(days=1)
            used.add(d); return d
        for v, d in zip(longs, slots):
            v["plan"] = at(d, r["long_et"]); placed.add(v["id"])
            events.append({"ch": c["slug"], "name": c["name"], "uid": v["uid"], "kind": "long", "title": v["titles"][0] if v["titles"] else v["id"], **v["plan"]})
            shorts = [s_ for s_ in c["videos"] if s_["kind"] == "short" and pend(s_) and s_.get("parent") == v["id"]]
            for s_ in shorts:
                s_["plan"] = at(free_day(d + timedelta(days=1)), r["short_et"])
                events.append({"ch": c["slug"], "name": c["name"], "uid": s_["uid"], "kind": "short", "title": s_["titles"][0] if s_["titles"] else s_["id"], **s_["plan"]})
        # Shorts whose long video is already uploaded: next short slots from the start date
        pin = r.get("pin", {})  # {"<short id>": "YYYY-MM-DD"}: fixed US date, whatever its place in the queue
        used.update(date.fromisoformat(x) for x in pin.values())
        orphan = [s_ for s_ in c["videos"] if s_["kind"] == "short" and pend(s_) and s_.get("parent") not in placed]
        for j, s_ in enumerate(orphan):
            s_["plan"] = at(date.fromisoformat(pin[s_["id"]]) if s_["id"] in pin else free_day(cstart), r["short_et"])
            events.append({"ch": c["slug"], "name": c["name"], "uid": s_["uid"], "kind": "short", "title": s_["titles"][0] if s_["titles"] else s_["id"], **s_["plan"]})
        days = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
        rules.append({"name": c["name"], "long_day": " ve ".join(days[w] for w in wds) or ("yok (yalnız Shorts, haftada %d Short: %s)" % (len(swd), ", ".join(days[w] for w in swd)) if len(swd) < 7 else "yok (yalnız Shorts, her gün 1 Short)"), "long_et": r["long_et"], "short_et": r["short_et"],
                      "long_tr_winter": at(date(2027, 1, 5), r["long_et"])["tr"][11:16], "long_tr_summer": at(date(2027, 6, 1), r["long_et"])["tr"][11:16],
                      "short_tr_winter": at(date(2027, 1, 5), r["short_et"])["tr"][11:16], "short_tr_summer": at(date(2027, 6, 1), r["short_et"])["tr"][11:16]})
    events.sort(key=lambda e: e["tr"])
    return {"events": events, "rules": rules, "why": cfg.get("why", []), "dst": "ABD yaz saati 14 Mart 2027'de başlar, 7 Kasım 2027'de biter; bu tarihler arasında TR saatleri 1 saat erkene kayar."}


BUDGET = 245_000_000  # bytes on disk (base64); the artifact may hold 256 MiB in all
DOWNLOADED = Path(__file__).parent / "downloaded.json"  # uids marked "İndirildi" in the panel: their video file is dropped


def fit_videos(chans, V):
    """Add video files in upload order (soonest first) until the panel is full; the rest get a note instead."""
    done = set(json.loads(DOWNLOADED.read_text())) if DOWNLOADED.exists() else set()
    vids = [v for c in chans for v in c["videos"] if any("pending" in f for f in v["files"])]
    vids.sort(key=lambda v: (v["status"] == "uploaded", v.get("plan", {}).get("tr", "9999")))
    used = sum(len(b) for b in V.blobs.values()) * 4 // 3 + 200_000
    for v in vids:
        f = next(f for f in v["files"] if "pending" in f)
        size = Path(f["pending"]).stat().st_size
        if v["uid"] in done or v["status"] == "uploaded":
            v["files"].remove(f); v["video_note"] = "Video dosyası indirildiği için panelden kaldırıldı (yer açmak için). Tekrar lazım olursa söyle."
        elif used + size * 4 // 3 + 64 > BUDGET:
            v["files"].remove(f); v["video_note"] = "Video dosyası panele sığmadı (256 MB sınırı). Önceki videoları indirip “İndirildi” olunca bir sonraki yenilemede eklenecek."
        else:
            f["file"] = V.add(Path(f.pop("pending")).read_bytes(), f.pop("name")); used += size * 4 // 3 + 64
            v["files"].insert(0, v["files"].pop(v["files"].index(f)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new-password", action="store_true")
    a = ap.parse_args()
    if a.new_password:
        abc = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        pw = "-".join("".join(secrets.choice(abc) for _ in range(4)) for _ in range(4))
        PWFILE.write_text(pw + "\n")
        print("new password saved to .panel_password")
    pw = os.environ.get("PANEL_PASSWORD") or (PWFILE.read_text().strip() if PWFILE.exists() else "")
    if not pw:
        raise SystemExit("set PANEL_PASSWORD or run with --new-password")
    V = Vault(pw)
    chans = [channel_entry(ROOT / "channels" / s, V) for s in CHANNEL_ORDER if (ROOT / "channels" / s).exists()]
    sched = schedule(chans)
    fit_videos(chans, V)
    manifest = {"generated": datetime.now().strftime("%Y-%m-%d %H:%M"), "channels": chans, "schedule": sched}
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "d").mkdir(parents=True)
    for pid, data in V.blobs.items():
        (OUT / "d" / f"{pid}.txt").write_bytes(base64.b64encode(data))
    (OUT / "d" / "m.txt").write_bytes(base64.b64encode(V.enc(json.dumps(manifest).encode())))
    html = (Path(__file__).parent / "index.html").read_text()
    html = html.replace("__SALT__", V.salt.hex()).replace("__ITER__", str(ITER))
    (OUT / "index.html").write_text(html)
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"{OUT}: {len(V.blobs) + 1} blobs, {total / 1e6:.1f} MB")
    for p in sorted((OUT / "d").iterdir(), key=lambda p: -p.stat().st_size)[:6]:
        print(f"  {p.name} {p.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
