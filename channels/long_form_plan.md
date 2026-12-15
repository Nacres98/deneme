> **Superseded 2026-12-15:** the channels are Shorts-only now (`shorts_playbook.md`). The topics below are raw material for Shorts.

# Long-form plan: Behind The Price + Runway Logic (8–12 min videos)

Decided 2026-12-11. The 06 videos ran about 3.5 min; from now on long videos target **8–12 min**.
ElevenLabs is turned off for now. Both channels' finals use the local Chatterbox clone of their narrator; see `voice_tests/2026-12-11/README.md`.

## Topics (outlier research 2026-12-11, `channels/<slug>/research/outliers_2026-12-11.md`)
Pick score columns: Demand · 2026 angle · Sourceable · Animatable · Fit, each out of 5; the total is out of 25.

| Order | Channel | Idea file | Working title | Proof of demand (views, score = views ÷ subs) | Pick |
|---|---|---|---|---|---|
| 1 | RL | `runway-logic/ideas/09_airlines_banks.md` | Airlines Don't Make Money Flying You | Wendover 7.4M, Dhruv Rathee 11.8M | 23 |
| 2 | BTP | `behind-the-price/ideas/09_grocery_dollar.md` | Where Your $100 Grocery Bill Actually Goes | More Perfect Union 3.9M (13k/day), Wendover 3.6M, Kirkland 5.7M | 24 |
| 3 | RL | `runway-logic/ideas/10_jet_engine.md` | What's Actually Happening Inside a Jet Engine | Safran 8.4M on 86k subs (98), Warped 18M (12), Animagraffs 19.5M (10) | 22 |
| 4 | BTP | `behind-the-price/ideas/10_car_prices.md` | Why a "Cheap" Car Now Costs $50,000 | CNBC 3.7M (4.8k/day), CNBC used cars 3.2M | 22 |
| 5 | RL | `runway-logic/ideas/11_supersonic.md` | Why Concorde Died, and Why Supersonic Is Coming Back | Vox 18M, Mentour 16M, Mustard 7M | 22 |
| 6 | BTP | `behind-the-price/ideas/11_hospital_bill.md` | Follow One $50,000 Hospital Bill | PoliticsJOE 5.4M (7.0), vlogbrothers 7.7M, Vox 6.6M | 22 |
| 7 | RL | `runway-logic/ideas/12_how_airliners_built.md` | How a 300-Ton Airliner Gets Built | Airbus assembly 31.6M (151), BA 787 25.3M (59) | 22 |
| 8 | BTP | `behind-the-price/ideas/12_college_cost.md` | Why College Costs So Much | CNBC 5.6M | 20 |
| 9 | RL | `runway-logic/ideas/13_how_planes_fly.md` | How 400 Tons Stays in the Air at 40,000 Feet | Animagraffs 19.5M, Sabin 6.9M, Bright Side 28M | 21 |

- **Merged ideas:**
  - BTP 07 (store brand) and 08 (eggs) are now chapters of BTP 09.
  - RL 06 (lift) and 08 (40,000 ft) are now RL 13.
  - Their old notes stay as Shorts material.
- **Not picked:**
  - F1 team money (off-promise).
  - Luxury "So Expensive" videos: their channel-size data is broken, and the topic is off-promise.
  - Geopolitics (off-promise).
  - Pilot cockpit videos: they need real footage, which we don't use.

## Format of an 8–12 min video
- **Words:** 1,300–1,900. Our measured pace is about 155–165 words per minute (BTP06: 580 words = 3.5 min).
- **Scenes:** 70–100, at 5–8 s each.
- **Chapters:** 6–8, each 60–120 s. Every chapter:
  - opens with its own mini-question (the chapter pill);
  - ends on a reveal or a number;
  - and its last line pulls into the next chapter ("But that's not where most of the money goes.").
- **Hook (0–25 s):** a concrete number, then a contradiction, then the promise. The first number lands before 10 s.
- **Roadmap (25–45 s):** one sentence on what the viewer will know by the end. It is not a list of chapters.
- **Re-hook at ~45%:** the strongest reveal of the video, or a twist that reframes the first half. Viewers drop most in the middle of long videos.
- **Open loops:** 2–3 questions raised in the first 90 s and paid off later, out loud.
- **Callbacks** to our earlier videos: one on-screen pill per video at most (e.g. "see: Prices Never Come Back Down").
- **Ending:** a one-sentence answer, one practical takeaway, then subscribe. No outro after that.
- **Visuals:**
  - 2–3 new illo sets or boards built for each topic.
  - Every chapter changes set or board kind.
  - Charts and big-number cards are spread out: never two big-number cards in a row.
  - The QA mix warning for illo is expected; QA "repeat" and "late" warnings are not.
- **Facts:** 20–30 per video in `facts.md`, before the script, each labelled confirmed / reported / our math. The description lists all sources.
- **QA:** set `"length_target": [8, 12]` in edit.json, so QA checks the new length.

## Pipeline per video (estimated time on this container)
| Step | What | Time |
|---|---|---|
| 1 | Facts: official sources into facts.md | 1–2 h |
| 2 | Outline (chapters, hook, re-hook) → script → make.py (edit.json) | 2–3 h |
| 3 | New illo sets/boards in `anim_illo.py` | 1–2 h |
| 4 | Draft render with Kokoro + stills review; fix layout | ~30 min |
| 5 | Final voice: Chatterbox, about 4× real time, whisper-checked | ~40–50 min |
| 6 | Final render | ~60–80 min |
| 7 | QA 0 FAIL, contact sheet, thumbnails A/B/C, youtube_upload.md | ~30 min |
| 8 | 3 Shorts from the same research (own scripts) | ~1 h |
| 9 | Panel refresh, calendar, commit | ~15 min |

- **Throughput:** about one long video plus its Shorts per working day. The calendar's 2 long videos per channel per week (4 a week) needs a buffer.
- **Release order:** RL and BTP alternate in the order above.
- **First slots:** the calendar is full of finished videos until 29 Dec. The first long-form slots are RL Thu 31 Dec and BTP Fri 1 Jan (US Eastern 15:00).
- **If production falls behind:** move to 1 long video per channel per week and fill the gaps with Shorts. Never cut quality to keep the cadence (`schedule.json` "why").
- **Panel space:** a 10-min video file is ~3× bigger. The panel's 256 MB limit fits fewer videos, so mark downloaded videos "İndirildi" in the panel.
