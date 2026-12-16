---
name: make-short
description: Turn a researched idea into a finished, QA-passed Short for one of the three channels (script, edit.json, draft, stills review, final, upload sheet, calendar, panel). Use when the user asks to make, remake or produce a Short / video.
---

# Make a Short (step 2 of 2)

Always read first: `CLAUDE.md`, `channels/shorts_playbook.md`, `channels/retention_playbook.md`, the channel's `facts.md`.

## 1. Script (English, US)
- 2nd person, fast and deadpan. One scene per clause (5–8 scenes for "Can we…?", 11–14 for setup-fails).
- Hook in the first 2 s = the question; last line loops into the first.
- **Flow (user rule 2026-12-16):** each line follows from the one before (but / so / that's why / because / then);
  the ending answers the hook plainly and leads back to the first line. No "the X basically said…" jokes, objects
  never talk. Stay in one world and move the camera; at most one set change per 3 scenes; last picture matches the first.
  `python3 -m tools.research.story_engine check channels/<slug>` must pass before rendering.
- **Skeleton (user rule 2026-12-16):** stake (0–3 s) → `ask` card "WILL IT …?" → expectation A → twist B → "First / Then /
  And" `step` scenes → re-hook every ~8–10 s → loop ending. Set `"progress": true` and a sourced `meter`
  (see shorts_playbook.md "Stake → question → twist → steps").
- Every factual scene gets `"source": "<label>: <who>"`; labels exactly as in facts.md.
- Never put number words in `at` anchors; anchor on the first strong word so things appear early.

## 2. edit.json (`channels/<slug>/shorts/<NN-slug>/edit.json`)
- `"layout": "full"`, `"sub_style": "word"` (captions sit low, y 1600), `pad` 0.06–0.08, `max_still` 2.5,
  `headline` = 2 words (yellow + white), `cover_at` 0.6, `voice_final_override {"tempo":1.0,"gap":0.08}` (RL/Anchor Logic).
- No narrator characters (Max/Juno). Characters only when they are in the story (pilot, Kai…).
- The subject fills the frame. Visible width in full layout is about x 0.34–0.66: keep props, faces and labels there.
- Objects can react: live prop + `"face": "worried|shock|angry|smug|happy|sleepy"` (`fdy`, `fr`, `flook`, `ftalk`).
- Labels: style `"item"` (pink, angled with `rot`), max ~3 words. Time jumps: scene `"skip": "days later"` / `"rewind: 1930s"`;
  past scenes `"tint": "sepia"`.
- Plot Twist You (story engine): character `"scale"` ≈ 0.68, two characters at x 0.405 / 0.595, cam zoom ≤ 1.2.

## 3. Check before the expensive render
1. `python3 -m tools.explainer.short <proj> --draft --still` → montage the stills and look at every frame
   (cut-off props, labels over faces, empty frames). Fix and repeat.
2. `python3 -m tools.explainer.short <proj> --draft` + `python3 -m tools.explainer.qa <proj> --draft` → 0 FAIL.
   Misheard caption word → `"sub_fix": {"heard": "meant"}` or rephrase the line.

## 4. Final
- `python3 -m tools.explainer.short <proj>` (RL/Anchor Logic: ElevenLabs voice, a few minutes; ~450 characters of quota a Short),
  then `python3 -m tools.explainer.qa <proj>` → fix every FAIL.
- Write `youtube_upload.md` (3 titles ≤ 60 chars, description with sources, pinned comment, tags, settings).
- The calendar fills itself from folder order (`channels/schedule.json`); verify the date.
- Refresh the panel (`channels/README.md` "Yükleme paneli"), commit + push, send the mp4 to the user, report in Turkish.
