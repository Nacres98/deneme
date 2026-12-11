# Video 06: How Do 400 Tons Stay in the Air?

Status: **merged 2026-12-11 into long-form `13_how_planes_fly.md`; keep this note for Shorts.** Was: idea bank (picked from outlier research 2026-12-06, pick score 21/25)** · Format: long-form 16:9, 4.5–6 min, fully animated, ElevenLabs narration
Research: `../research/outliers_2026-12-06.md`, `../research/picks_2026-12-06.md` · Workflow: `../../research_workflow.md` · Retention: `../../retention_playbook.md`

Reference videos are demand/style evidence only: no copying of script, title, thumbnail, footage or beat order.
Every *(verify)* number must be sourced in `../facts.md` (official link first) before the script is written.

**Reference:** ExhaustTV WAcnkNneHPY (11:45): huge score but **intro hold 0.10** and peak only at 5:52, so their answer comes late.

**Gap list:**
1. Our answer arrives at 0:30, not minute 6.
2. Wrong-but-popular explanations (the "equal transit time" myth) debunked visually. NASA Glenn has an official page on it *(verify)*.
3. A concrete number: the wing pushes a mass of air down every second roughly equal to the plane's weight ÷ downwash speed (our math, labelled).

**Our angle:** "The wing is an air-pushing machine": arrows of air pushed down, a scale showing the plane's weight vs the air's push,
then why big planes need long runways and slats/flaps (speed vs lift).
**Hook:** "A fully loaded jumbo jet weighs as much as 300 cars. And it's held up by air you can't even see."
**Titles:** A: How Do 400 Tons Stay in the Air? · B: The Wing Is Pushing Down 1 Ton of Air Every… · C: The Lift Myth Your Teacher Taught You
**Facts:** 747-8 / 777-300ER max takeoff weights (Boeing pages); NASA Glenn lift pages *(verify)*.

## Production checklist
- [ ] Facts sourced in facts.md (confirmed / reported / our math)
- [ ] Script: hook reaches a concrete number in < 10 s; a reveal every 45–60 s; sentences ≤ 28 words
- [ ] edit.json: no visual type > 25%, no 3 in a row, a new visual for the core mechanism
- [ ] Draft render, check stills; final render; `python3 -m tools.explainer.qa` with 0 FAIL
- [ ] Thumbnail A/B/C, youtube_upload.md (title, description with sources, chapters, tags)
- [ ] Upload calendar + panel refresh
