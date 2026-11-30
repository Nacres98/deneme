"""Ultimate Christmas Printables Bundle: zips, start-here PDF, listing images, video, cross-sell image."""
import glob, os, subprocess, zipfile
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
import lib as L
import mockups as M
from products import P, ROOT

KEY_DIR = os.path.join(ROOT, "07_Ultimate-Christmas-Bundle")
UP = os.path.join(KEY_DIR, "upload_files")
IMG = os.path.join(KEY_DIR, "listing_images")
for d in (UP, IMG):
    os.makedirs(d, exist_ok=True)
PRICES = {"party": "8.99", "bingo": "4.99", "leftright": "3.49", "office": "6.49", "kids": "5.49", "tags": "3.49"}
LABEL = {"party": "21 Party Games", "bingo": "60 Bingo Cards", "leftright": "Left Right Stories",
         "office": "13 Office Games", "kids": "21 Kids Activities", "tags": "68 Gift Tags"}

# zips
for sz in ("US-Letter", "A4"):
    z = os.path.join(UP, f"NexaGlobe_Ultimate-Christmas-Bundle_{sz}.zip")
    if os.path.exists(z):
        os.remove(z)
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for k in P:
            for f in sorted(glob.glob(os.path.join(ROOT, P[k]["dir"], "upload_files", f"*_{sz}.pdf"))):
                zf.write(f, f"{P[k]['dir'][3:]}/{os.path.basename(f)}")
    print(z, os.path.getsize(z) // 1024, "KB")

# start here pdf
for sz, (W, H) in L.SIZES.items():
    path = os.path.join(UP, f"START-HERE_Ultimate-Christmas-Bundle_{sz}.pdf")
    c = canvas.Canvas(path, pagesize=(W, H))
    c.setTitle("Start Here - Ultimate Christmas Printables Bundle")
    c.setAuthor(L.BRAND)
    y = L.page_header(c, W, H, "Start Here", "ultimate christmas printables bundle")
    y -= L.para(c, "Thank you for your order! Your bundle has <b>6 printable products</b>. They are packed in a ZIP file so you can download everything in one go.", 70, y, W - 140, "bodyc") + 18
    steps = ["<b>Download</b> the ZIP for your paper size: <b>US-Letter</b> (USA & Canada) or <b>A4</b> (UK, Europe, Australia & most other countries).",
             "<b>Open the ZIP.</b> On a computer, double-click it (Windows: right-click > Extract All). On iPhone/iPad, tap it in the Files app. On Android, open it with the Files by Google app.",
             "<b>Find a folder for each product</b> inside. Open the PDFs and print at <b>100% / Actual size</b>.",
             "<b>Gift tags:</b> type names into the Editable tags with the free Adobe Acrobat Reader, or use the Print-and-Write version."]
    for i, s in enumerate(steps):
        c.setFillColor(L.BERRY); c.circle(86, y - 9, 11, fill=1, stroke=0)
        c.setFillColor(L.white); c.setFont("Montserrat-Bold", 10); c.drawCentredString(86, y - 12.5, str(i + 1))
        y -= max(L.para(c, s, 110, y, W - 190, "body"), 22) + 14
    y -= 8
    L.rounded_card(c, 80, y - 150, W - 160, 150, L.CREAM, L.CREAM2, 12)
    L.spaced(c, "what's inside", W / 2, y - 24, size=8)
    for i, k in enumerate(P):
        col, r = i % 2, i // 2
        x = 110 + col * (W - 220) / 2
        c.setFont("Playfair-Bold", 11.5); c.setFillColor(L.PINE)
        c.drawString(x, y - 52 - r * 34, P[k]["name"])
        c.setFont("Montserrat-Regular", 8.5); c.setFillColor(L.MUTED)
        c.drawString(x, y - 64 - r * 34, LABEL[k])
    y -= 180
    L.para(c, "Can't open the ZIP? Message us on Etsy and we'll send the files another way. Happy holidays!", 70, y, W - 140, "smallc")
    L.footer(c, W, H, "Ultimate Christmas Printables Bundle")
    c.save()

# images
pg = {k: M.pages(k) for k in P}
covers = {k: pg[k][1] for k in P}
W, H = M.W, M.H

def hero():
    im = M.snow_bg(seed=7); d = ImageDraw.Draw(im)
    M.text_c(d, (W / 2, 200), "Ultimate Christmas Bundle", M.F("Playfair-Black", 150), M.CREAM)
    M.spaced(d, (W / 2, 330), "6 printable products · instant download", M.F("Montserrat-SemiBold", 44), M.GOLD, 12)
    spots = [(560, 1150, 8), (1000, 1100, 4), (1500, 1070, 0), (2000, 1100, -4), (2440, 1150, -8)]
    order = ["kids", "office", "party", "bingo", "tags"]
    for (cx, cy, a), k in zip(spots[:2] + spots[3:] + [spots[2]], order[:2] + order[3:] + ["party"]):
        M.place(im, M.paper(covers[k], 720 if k != "party" else 800), cx, cy, a)
    M.place(im, M.paper(covers["leftright"], 560), 2650, 1650, -12)
    d = ImageDraw.Draw(im)
    d.ellipse([2360, 260 + 120, 2840, 740 + 120], fill=M.BERRY)
    M.text_c(d, (2600, 560), "SAVE", M.F("Montserrat-Bold", 60), M.CREAM)
    M.text_c(d, (2600, 660), "50%+", M.F("Playfair-Black", 120), M.CREAM)
    for i, b in enumerate(["21 GAMES", "60 BINGO CARDS", "KIDS ACTIVITIES", "68 GIFT TAGS"]):
        M.pill(d, 420 + i * 720, 2010, b, M.F("Montserrat-Bold", 44), M.CREAM, M.PINE, h=100)
    return im

def inside():
    im = Image.new("RGB", (W, H), M.CREAM); d = ImageDraw.Draw(im)
    M.holly(d, W / 2, 120, 60)
    M.text_c(d, (W / 2, 240), "Everything in one download", M.F("Playfair-Black", 116), M.PINE)
    M.spaced(d, (W / 2, 340), "6 products · us letter + a4", M.F("Montserrat-SemiBold", 40), M.BERRY, 10)
    for i, k in enumerate(P):
        col, r = i % 3, i // 3
        cx = 560 + col * 940; cy = 820 + r * 860
        M.place(im, M.paper(covers[k], 430), cx - 120, cy, 0, 18)
        d = ImageDraw.Draw(im)
        x = cx + 140
        n = P[k]["name"].replace("The ", "")
        lines = M.wrap(d, n, M.F("Playfair-Black", 62), 340)
        yy = cy - 120
        for ln in lines:
            d.text((x, yy), ln, font=M.F("Playfair-Black", 62), fill=M.PINE, anchor="lm"); yy += 72
        d.text((x, yy + 10), LABEL[k], font=M.F("Montserrat-Medium", 44), fill=M.INK, anchor="lm")
        d.text((x, yy + 80), f"${PRICES[k]} alone", font=M.F("Montserrat-Regular", 40), fill=M.MUTED, anchor="lm")
    return im

def value():
    im = M.snow_bg(seed=8); d = ImageDraw.Draw(im)
    M.text_c(d, (W / 2, 260), "Bundle & save", M.F("Playfair-Black", 150), M.CREAM)
    d.rounded_rectangle([300, 480, 1420, 1900], radius=40, fill=M.CREAM)
    d.rounded_rectangle([1580, 480, 2700, 1900], radius=40, fill=M.CREAM)
    d.rounded_rectangle([1600, 500, 2680, 1880], radius=30, outline=M.GOLD, width=5)
    M.text_c(d, (860, 600), "Bought separately", M.F("Playfair-Bold", 70), M.MUTED)
    y = 760
    for k in P:
        d.text((400, y), P[k]["name"].replace("The ", ""), font=M.F("Montserrat-Medium", 46), fill=M.INK, anchor="lm")
        d.text((1320, y), f"${PRICES[k]}", font=M.F("Montserrat-Medium", 46), fill=M.INK, anchor="rm"); y += 105
    d.line([(400, y), (1320, y)], fill=M.MUTED, width=3)
    tot = sum(float(v) for v in PRICES.values())
    d.text((400, y + 80), "Total", font=M.F("Montserrat-Bold", 52), fill=M.INK, anchor="lm")
    d.text((1320, y + 80), f"${tot:.2f}", font=M.F("Montserrat-Bold", 52), fill=M.BERRY, anchor="rm")
    d.line([(1150, y + 80), (1320, y + 80)], fill=M.BERRY, width=5)
    M.text_c(d, (2140, 600), "The bundle", M.F("Playfair-Bold", 70), M.PINE)
    M.text_c(d, (2140, 900), "All 6", M.F("Playfair-Black", 200), M.PINE)
    M.text_c(d, (2140, 1080), "products", M.F("Playfair-Italic", 90), M.BERRY)
    M.text_c(d, (2140, 1300), "one download", M.F("Montserrat-Medium", 56), M.INK)
    M.pill(d, 2140, 1560, "SAVE OVER 50%", M.F("Montserrat-Bold", 64), M.BERRY, M.CREAM, h=130)
    M.text_c(d, (W / 2, 2060), "Prices shown are regular prices before any shop sale.", M.F("Montserrat-Regular", 42), M.CREAM2)
    return im

cfg = dict(step4=("Unzip & print", "One ZIP per paper size. A Start Here guide is included."),
           details=["6 complete printable products", "Party games, bingo, gift exchange, office games",
                    "Kids activity pages + 68 gift tags", "Answer keys + How-to-Play guides",
                    "US Letter & A4 ZIP files + Start Here PDF", "Instant download, print at home"])
imgs = [("01_main", hero()), ("02_whats-inside", inside()), ("03_value", value()),
        ("04_how-it-works", M.how_it_works(cfg))]
det = M.details(cfg, pg["party"])
imgs.append(("05_details", det))
for f in glob.glob(os.path.join(IMG, "*")):
    os.remove(f)
paths = []
for n, im in imgs:
    p = os.path.join(IMG, n + ".jpg"); im.convert("RGB").save(p, "JPEG", quality=88, optimize=True, progressive=True); paths.append(p)
# extra preview pages from products
for i, (k, pgno) in enumerate([("party", 15), ("bingo", 22), ("tags", 5)]):
    im = M.closeup(cfg, pg[k], pgno, pgno + 1 if k != "tags" else 7, ["All the party games", "Bingo for every age", "Gift tags in 8 designs"][i], P[k]["name"])
    p = os.path.join(IMG, f"{6 + i:02d}_preview.jpg"); im.convert("RGB").save(p, "JPEG", quality=88, optimize=True); paths.append(p)
# video
lst = os.path.join(M.CACHE, "vid_bundle.txt")
seq = paths
with open(lst, "w") as f:
    for p in seq:
        f.write(f"file '{p}'\nduration {10 / len(seq):.3f}\n")
    f.write(f"file '{seq[-1]}'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "scale=1920:1440,fps=30,format=yuv420p",
                "-an", "-c:v", "libx264", "-crf", "22", "-movflags", "+faststart", os.path.join(KEY_DIR, "listing_video.mp4")], check=True)

# cross-sell image for the 6 individual listings
im = M.snow_bg(seed=9); d = ImageDraw.Draw(im)
M.text_c(d, (W / 2, 220), "Want them all?", M.F("Playfair-Black", 150), M.CREAM)
M.spaced(d, (W / 2, 350), "get the ultimate christmas bundle", M.F("Montserrat-SemiBold", 46), M.GOLD, 12)
order = ["kids", "office", "party", "bingo", "tags", "leftright"]
xs = [420, 900, 1380, 1860, 2340]
for x, k in zip(xs, ["kids", "office", "bingo", "tags", "leftright"]):
    M.place(im, M.paper(covers[k], 520), x + 150, 1150, 0, 20)
M.place(im, M.paper(covers["party"], 700), W / 2, 1150, 0, 30)
d = ImageDraw.Draw(im)
M.pill(d, W / 2, 1830, "6 PRODUCTS · SAVE OVER 50%", M.F("Montserrat-Bold", 64), M.BERRY, M.CREAM, h=140)
M.text_c(d, (W / 2, 2040), "Find it in our shop: Ultimate Christmas Printables Bundle", M.F("Montserrat-Medium", 52), M.CREAM2)
cs = os.path.join(ROOT, "09_bundle-offer.jpg")
im.convert("RGB").save(cs, "JPEG", quality=88, optimize=True)
print("done", len(paths), "images")
