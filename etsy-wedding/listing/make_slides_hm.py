"""Writes listing/slides_hm.html: 10 Etsy listing images for the Honeymoon Planner (render with render_slides.js slides_hm)."""
from make_slides import cover, crosssell, frame, shot, write

H = "../shots_hm/"
B = "Honeymoon Planner"
slides = []

slides.append(cover("Honeymoon<br>Planner", "Budget, bookings, itinerary &amp; packing for two, in any currency.",
                    '<span class="pill p-deep">9 tabs</span><span class="pill p-rose">Multi-currency</span>'
                    '<span class="pill p-sage">Honeymoon fund</span>',
                    H + "a__Dashboard.png", H + "b__Dashboard.png", H + "p__Dashboard.png", B, size=92))

slides.append(frame(2, f"""
<div style="position:absolute;left:80px;top:70px;width:1340px">
  <div class="kicker">Dashboard</div>
  <h2 style="margin-top:10px">Your whole trip at a glance</h2>
</div>
{shot(H + "a__Dashboard.png", 80, 260, 1340)}
<div class="callout" style="left:840px;top:820px;width:540px">Countdown, budget, <b>still to pay</b>, gifts received, packing progress, next payments &amp; prep tasks.</div>
""", brand=B))

slides.append(frame(3, f"""
<div style="position:absolute;left:80px;top:70px;width:1340px">
  <div class="kicker">Bookings</div>
  <h2 style="margin-top:10px">Every booking, balance &amp; cancel-by date</h2>
</div>
{shot(H + "a__Bookings.png", 80, 270, 1340)}
<div style="position:absolute;left:80px;top:850px">
  <span class="pill" style="background:#F5D7D1;color:#A23B2A">OVERDUE</span>
  <span class="pill" style="background:#FBEBC8;color:#8A5A00">DUE SOON</span>
  <span class="pill p-sage">PAID</span>
</div>
<div class="callout" style="left:820px;top:830px;width:560px">Flights, hotels, transfers, tours: confirmation numbers, <b>balance due dates</b> and a highlight when <b>free cancellation</b> is about to end.</div>
""", brand=B))

slides.append(frame(4, f"""
<div style="position:absolute;left:80px;top:70px;width:1340px">
  <div class="kicker">Trip Budget &amp; Expenses</div>
  <h2 style="margin-top:10px">Plan in your currency, spend in theirs</h2>
</div>
{shot(H + "a__Trip_Budget.png", 80, 260, 700, -1.2)}
{shot(H + "a__Expenses.png", 700, 330, 720, 1.5)}
<div class="callout" style="left:760px;top:700px;width:620px">Set up to <b>4 local currencies</b> with your rate. Bookings and expenses convert to your home currency automatically.</div>
""", brand=B))

slides.append(frame(5, f"""
<div style="position:absolute;left:80px;top:70px;width:1340px">
  <div class="kicker">Itinerary</div>
  <h2 style="margin-top:10px">A day-by-day plan that dates itself</h2>
</div>
{shot(H + "a__Itinerary.png", 80, 250, 1340)}
""", brand=B))

slides.append(frame(6, f"""
<div style="position:absolute;left:80px;top:70px;width:1340px">
  <div class="kicker">Packing List &amp; Travel Prep</div>
  <h2 style="margin-top:10px">Pack and prep without forgetting a thing</h2>
</div>
{shot(H + "a__Packing_List.png", 80, 240, 440, -1.2)}
{shot(H + "a__Travel_Prep.png", 560, 260, 860, 1.2)}
<div class="callout" style="left:700px;top:840px;width:680px">36-item packing list for two + 18 prep tasks (passports, entry rules, insurance…) <b>dated back from departure</b>.</div>
""", brand=B))

slides.append(frame(7, f"""
<div style="position:absolute;left:80px;top:70px;width:1340px">
  <div class="kicker">Honeymoon Fund</div>
  <h2 style="margin-top:10px">Track gifts toward your trip</h2>
</div>
{shot(H + "a__Honeymoon_Fund.png", 80, 270, 1340)}
<div class="callout" style="left:780px;top:780px;width:600px">Earmark each gift for an experience and never miss a <b>thank-you card</b>. Totals show on the Dashboard.</div>
""", brand=B))

tabs = [("Start Here", "dates, budget, currencies"), ("Dashboard", "countdown, KPIs, chart"), ("Trip Budget", "planned vs booked + spent"),
        ("Bookings", "due & cancel-by dates"), ("Itinerary", "up to 30 days"), ("Expenses", "any currency"),
        ("Packing List", "36 starter items"), ("Travel Prep", "18 dated tasks"), ("Honeymoon Fund", "gifts & thank-yous")]
cells = "".join(f'<div style="background:#fff;border-radius:16px;padding:18px 22px;border-left:6px solid '
                f'{["#C48E86", "#8FA48F", "#C7A465"][i % 3]}"><div class="serif" style="font-size:31px;font-weight:600;color:#4B3F46">{t}</div>'
                f'<div style="font-size:19px;color:#8D8487;margin-top:4px">{d}</div></div>' for i, (t, d) in enumerate(tabs))
slides.append(frame(8, f"""
<div style="position:absolute;left:80px;top:70px;width:1340px">
  <div class="kicker">What's included</div>
  <h2 style="margin-top:10px">9 connected tabs + 3 files</h2>
</div>
<div style="position:absolute;left:80px;top:270px;width:900px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px">{cells}</div>
<div style="position:absolute;left:1020px;top:270px;width:400px;background:#4B3F46;border-radius:24px;padding:36px;color:#fff">
  <div style="font-size:20px;letter-spacing:.18em;color:#F3D9A4;font-weight:600">YOU DOWNLOAD</div>
  <div style="font-size:25px;line-height:1.5;margin-top:18px">
  <span class="dot" style="background:#C48E86"></span>Blank planner (.xlsx)<br>
  <span class="dot" style="background:#8FA48F"></span>Sample planner to explore<br>
  <span class="dot" style="background:#C7A465"></span>Quick-start guide (PDF)</div>
  <div style="font-size:20px;letter-spacing:.18em;color:#F3D9A4;font-weight:600;margin-top:34px">WORKS IN</div>
  <div style="font-size:25px;line-height:1.5;margin-top:12px">Microsoft Excel 2016+<br>Excel for Mac<br>Google Sheets (free)</div>
  <div style="font-size:20px;letter-spacing:.18em;color:#F3D9A4;font-weight:600;margin-top:34px">24 CURRENCIES</div>
  <div style="font-size:22px;line-height:1.5;margin-top:12px">$ · € · £ · ¥ · ฿ · and more</div>
</div>
""", sample=False, brand=B))

step = lambda n, t, d, x: (f'<div style="position:absolute;left:{x}px;top:420px;width:400px;background:#fff;border-radius:24px;padding:40px 36px;'
                           f'box-shadow:0 14px 34px rgba(75,63,70,.10)"><div class="serif" style="font-size:90px;color:#C48E86;line-height:1">{n}</div>'
                           f'<div class="serif" style="font-size:42px;font-weight:600;color:#4B3F46;margin-top:10px">{t}</div>'
                           f'<div style="font-size:24px;color:#5E585A;margin-top:12px;line-height:1.4">{d}</div></div>')
slides.append(frame(9, f"""
<div style="position:absolute;left:80px;top:90px;width:1340px">
  <div class="kicker">How it works</div>
  <h2 style="margin-top:14px">Ready in 5 minutes</h2>
  <div class="sub" style="margin-top:14px">Digital download. Nothing is shipped. Files are available right after purchase.</div>
</div>
{step("1", "Download", "Find the files under Purchases &amp; Reviews in your Etsy account.", 80)}
{step("2", "Open", "Open in Excel, or upload to Google Drive and open with Google Sheets.", 550)}
{step("3", "Fill in", "Add your dates, budget and currencies on Start Here. The rest updates itself.", 1020)}
<div style="position:absolute;left:80px;top:850px;width:1340px;font-size:22px;color:#8D8487;line-height:1.5">
Personal use only. Sample names, bookings and amounts are fictional. Exchange rates are typed in by you; check your bank's rate.</div>
""", sample=False, brand=B))

slides.append(crosssell(10, ("Honeymoon Planner", "9 tabs · multi-currency", H + "a__Dashboard.png"),
                        ("Wedding Planner", "14 connected tabs", "a__Dashboard.png"), B))

if __name__ == "__main__":
    write(slides, "slides_hm.html")
