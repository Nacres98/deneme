# Retention playbook: Behind The Price + Runway Logic (living document)

Standing user instruction (2026-12-06): script consistency, a viewer who stays, never boring;
keep the viewer hooked visually and with sound for the whole video. Every rule below is checked before delivery.

## 1. Script (consistency)
- **One question per video**, stated in the title and in the first 10 s. Every part answers a piece of it; cut what doesn't.
- **Hook in 3 beats, under 25 s**:
  1. a concrete number the viewer has felt ($2.98 → $4.56);
  2. a contradiction ("record oil production, yet…");
  3. the promise ("let's follow the gallon").
- **Open loops**: 2–3 questions raised early and paid off later. Say the payoff out loud ("Remember the strait? This is why it matters").
- **Chapters every 30–60 s**, each with a one-line question as its title. The chapter pill shows it.
- **Sentences under 25 words, one idea each.** Spoken English, second person ("you pay", "your ticket").
- **Every number has one job.** Never two new numbers in one sentence unless one is a comparison.
  Round them in narration ("about four fifty-six"), exact on screen ($4.56).
- **Same names everywhere**: if the script says "fare boxes", the screen, thumbnail and description say "fare boxes".
- **Facts**: only from `facts.md`, each labelled confirmed / reported / our math. A label goes on screen as a chip or source line.
- **Ending**: recap the one-sentence answer, then subscribe. No long outro (viewers leave at "thanks for watching").

## 2. Picture (no dead air)
- **The screen changes at least every 2–4 s**: a new element, a count-up, a camera push or a callout. The `max_still` 4.0 setting enforces it.
- **No empty frames, ever.** A visual shows its stage (axes, empty slots, faint paths, "$ -.--") from frame 1.
  Elements reveal on their anchor word. **Index 0 of `at` is usually null**, so the first element is on screen at once.
- **Anchors are early words.** A reveal anchored to the last word of a sentence is wasted. Whisper writes numbers as digits:
  never anchor on a number word.
- **Visual variety**:
  - never the same visual type 3 scenes in a row (change the mode at least);
  - no type more than 25% of the video;
  - mix maps, characters (pump, plane, mascot), charts and big-number cards.
- **One focal point per frame.** Big text at most 6 words. Captions sit low; nothing important behind them.
- **Mascot reacts** (surprised at shocks, shrug at questions, point at answers), at most one expression change per beat.
- **Concrete over abstract**: show the gallon, the tanker, the boarding pass, not a bullet list.
  Lists only with placeholders and at most 3 items.

## 3. Sound
- Narrator: the channel's own narrator voice (channel.json `voice_final`), speed ~1.0, no long pauses (`pad` ≤ 0.5 s except before a twist).
- Music bed at about −27 dB under the voice, ducking automatic. A sound effect on reveals (`sfx_pack`) and a whoosh on chapter changes.
- A short silence (0.6–0.9 s pad) only right before a twist or a big number, as a deliberate beat.

## 4. Length
- Long videos **8–12 min** from 2026-12-11 (`long_form_plan.md`: 6–8 chapters, a re-hook at ~45%, 2–3 open loops; no padding).
  Set `"length_target": [8, 12]` in edit.json. Shorts 30–50 s, a hard cut every 3–6 s, a loopable last line.

## 5. Mandatory QA before delivery (every render)
1. `python3 -m tools.explainer.render <proj> --draft --still` → look at the stills grid; fix layout overlaps.
2. Final render, then **`python3 -m tools.explainer.qa <proj>`**. Every FAIL is fixed:
   - `empty`: a visual needs a stage from frame 1;
   - `late`: move the anchor earlier / make index 0 null;
   - `subs`: add the mishearing to edit.json `"sub_fix"`, e.g. `{"straight": "strait"}`.
   WARNs are reviewed one by one: fix them or know why they are fine.
3. Contact sheet of the final video at 15% and 70% of every scene; read it like a viewer.
4. Only then send the video and refresh the panel.

## 6. Lessons log (add a line whenever QA or analytics teaches something)
- 2026-12-06: reveals anchored to the last word left half-empty scenes (h4, s11, s13, s19 in gas video); fixed with null index 0.
- 2026-12-06: whisper mishears "fares"→"fairs", "hurts"→"Hertz", "IATA"→"AIDA", "strait"→"straight": captions burn in, so check `subs`.
- 2026-12-06: consecutive beats of the same card faded to an empty card in Shorts; daystrip/crowd now hard-cut with content on.
