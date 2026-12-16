# Study note: "Dopamin" AI-tool promo reel (Instagram, Turkish, 80 s)

Source: https://www.instagram.com/reel/Dg-hRRHytig/ · metrics, frames, contact sheets and Turkish transcript in
`reference/analysis/ig_Dg-hRRHytig/` (the mp4 itself is gitignored). Style reference only: we copy no script, title,
claims or graphics. Its retention numbers (%18 → %98, +%25 vs +%340) are **unsourced marketing**, never quote them.

## Measured
- 79.9 s, 1080x1920, **0 hard cuts** (one continuous animated canvas), ~123 wpm, 13 SFX hits (one per card change).
- Dark navy background, teal/magenta glows, one centred card that grows in place; yellow keyword captions low on screen.

## Structure (what we transfer)
| Time | Beat | Our version |
|---|---|---|
| 0–4 s | Big claim + a **persistent score badge** (top-right) + top progress bar | `progress: true` bar, `meter` chip that ticks per scene |
| 4–6 s | Name reveal | (our headline cover, first 1.9 s) |
| 6–17 s | The "why" principle: the brain locks onto **uncertainty**, not the reward | Open a question the viewer can't answer yet |
| 17 s | Pivot question: "so what does it actually do?" | `ask` card: big orange **"WILL IT …?"** |
| 17–60 s | **Numbered steps 01 / 02 / 03**, each its own card | `step` + `step_label` chips |
| inside step 2 | Its own recipe: **risk at the start** (character, something to lose, urgency) → **big question** → **twist** (expect A, show B) → **re-hooks** at ~8/18/31 s | our script template below |
| 60–80 s | Setup + CTA (comment a word, save/like/follow) | we skip the CTA beg; the loop ending does that job |

## Our Short template (from 2026-12-16)
1. **Stake** (0–3 s): a thing, a risk, now ("Lightning is about to hit your plane.").
2. **Big question** (~3–6 s): `ask` card, one line ("So can it take the plane down?").
3. **Expectation A** (what you'd think), then **twist B** (what really happens).
4. **Three numbered steps** for the mechanism ("One: … Two: … Three: …"), `step` chips.
5. **Re-hook** every ~8–10 s: a "but"/"here's the catch" line that opens the next small question.
6. **Persistent element**: progress bar + a `meter` that changes when the story moves (40 ft → 84 ft, SINKS → FLOATS).
7. **Loop ending**: the last line lands on the first picture (Flow rule).

Engine: `tools/explainer/short.py` (full layout) draws `progress_bar`, `meter_chip`, `step_chip`, `ask_card`;
`tools/explainer/render.py make_audio` adds an impact on every `ask` scene and a pop on every `step` scene.
