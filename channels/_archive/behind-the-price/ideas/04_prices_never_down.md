# Video 04: Prices Never Come Back Down: Here's Why

Status: **in production as `videos/04-prices-never-down` (user asked 2026-12-07: start with the most-watched current topic)** · pick score 24/25 · Format: long-form 16:9, 4.5–6 min, fully animated, ElevenLabs narration
Research: `../research/outliers_2026-12-06.md`, `../research/picks_2026-12-06.md` · Workflow: `../../research_workflow.md` · Retention: `../../retention_playbook.md`

Reference videos are demand/style evidence only: no copying of script, title, thumbnail, footage or beat order.
Every *(verify)* number must be sourced in `../facts.md` (official link first) before the script is written.

**Reference:** It's Complicated, H2Z-FQtezCc (5:56). Rewatch peaks at 0:24, 5:31, 2:36; intro hold 0.29 (they lose people after the hook).

**Gap list (what it didn't answer / is outdated):**
1. 2026 numbers: the oil shock this year pushed prices up again. Viewers want to know why the *new* spike happened, not 2022's.
2. "Inflation is down" vs "prices are high": the difference between the inflation **rate** and the price **level**. That's our core visual.
3. Why *your* basket feels worse than the official number: you notice what you buy weekly (gas, groceries) and not what got cheaper (TVs).

**Our angle:** one staircase visual. Prices climb a step, inflation "slowing" only means the next step is smaller, never a step down.
Then: which items *did* come down (gas, eggs after their spike, TVs) and why sticky ones (rent, insurance, restaurant meals) don't.
Ties into BTP03 (gas) and BTP02 (popcorn) as on-screen callbacks.

**Hook (draft, ours):** "Inflation is 'down'. So why is your grocery bill still higher than ever? Because down never meant back."
**Titles:** A: Prices Never Come Back Down: Here's Why · B: "Inflation Is Down." So Why Isn't Anything Cheaper? · C: The Price Staircase Nobody Explains
**Thumbnail:** a staircase of price tags going up; one tiny step labelled "inflation slowed" still going up; Tag shrugging. Text: "DOWN ≠ BACK".
**Facts to source:** BLS CPI all-items index level 2020 vs 2026; CPI rate 2022 peak vs 2026; CPI components (rent/shelter, motor insurance, food away from home, TVs) *(verify all, BLS)*.
**Shorts from it:** "The TV that got cheaper" · "Why your rent never drops" · "Inflation rate vs price level in 30 s".

## Production checklist
- [ ] Facts sourced in facts.md (confirmed / reported / our math)
- [ ] Script: hook reaches a concrete number in < 10 s; a reveal every 45–60 s; sentences ≤ 28 words
- [ ] edit.json: no visual type > 25%, no 3 in a row, a new visual for the core mechanism
- [ ] Draft render, check stills; final render; `python3 -m tools.explainer.qa` with 0 FAIL
- [ ] Thumbnail A/B/C, youtube_upload.md (title, description with sources, chapters, tags)
- [ ] Upload calendar + panel refresh
