# Video 07: Landing When Pilots Can't See the Runway

Status: **idea bank (picked from outlier research 2026-12-06, pick score 23/25)** · Format: long-form 16:9, 4.5–6 min, fully animated, ElevenLabs narration
Research: `../research/outliers_2026-12-06.md`, `../research/picks_2026-12-06.md` · Workflow: `../../research_workflow.md` · Retention: `../../retention_playbook.md`

Reference videos are demand/style evidence only: no copying of script, title, thumbnail, footage or beat order.
Every *(verify)* number must be sourced in `../facts.md` (official link first) before the script is written.

**Reference:** 737Aviation f546pl8J3Jw: cockpit footage, peaks at 3:13 (the moment the lights appear).

**Gap list:**
1. The footage shows it; nobody explains the invisible beams (ILS localizer + glideslope) simply.
2. CAT I / II / III decision heights as a stair of "how low before you must see the runway" *(verify FAA AIM)*.
3. Why some flights still divert in fog: not every airport/runway/plane/crew is certified for CAT III.

**Our angle:** animated fog scene: two invisible radio "rails" guide the plane down, the decision height counter, the moment of
"runway in sight" (our own reveal, the same kind of moment the audience rewatches), else go-around.
**Hook:** "In thick fog, the pilots may not see the runway until the plane is about 100 feet above it. Here's how it still lands."
**Titles:** A: How Planes Land When Pilots Can't See · B: Landing Blind: The Invisible Rails in the Fog · C: Why Your Flight Diverted in Fog
**Facts:** FAA AIM ILS chapter (CAT I/II/III minima) *(verify)*.
**Shorts:** "The 100-foot decision" · "Why fog cancels some flights but not others".

## Production checklist
- [ ] Facts sourced in facts.md (confirmed / reported / our math)
- [ ] Script: hook reaches a concrete number in < 10 s; a reveal every 45–60 s; sentences ≤ 28 words
- [ ] edit.json: no visual type > 25%, no 3 in a row, a new visual for the core mechanism
- [ ] Draft render, check stills; final render; `python3 -m tools.explainer.qa` with 0 FAIL
- [ ] Thumbnail A/B/C, youtube_upload.md (title, description with sources, chapters, tags)
- [ ] Upload calendar + panel refresh
