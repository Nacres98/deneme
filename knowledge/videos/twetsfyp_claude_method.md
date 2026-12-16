# Study note: "monetized in 2 weeks with Claude Code" tutorial (X, @twetsfyp, 12 min, ~194k views)

Source: https://x.com/twetsfyp/status/2132866943686201522 · local copy `reference/twetsfyp_claude_method.mp4` (gitignored),
metrics + transcript `reference/analysis/twetsfyp_claude_method/`, frames of the example Short `.../result_sheet.jpg`.
Style reference only: we copy no script, character design, title or footage.

## What the video is
A screen-recorded tutorial selling a private community. The creator's channel figures (monetized in 2 weeks, ~3M views / 48 h,
$27 then $162 per day) are **his own unverified claims** (shown in his Studio, channel not named).

## The system he describes (3 prompts)
1. **Research prompt**: Claude researches ideas (same prompt every time).
2. **Skill prompt**: a long fine-tuned "how to animate" skill, so the first try already looks good.
3. **Make prompt**: idea → assets (image model makes one character in every pose/face, background removed) → mood board
   → code animation (Remotion) → optional SFX/music/voice folder. 20–30 min per Short.

## Format of the example Short (the part we adopt)
- **20–30 s**, one question as the hook: "Can we throw our trash into a volcano?"
- 3 beats: **question → "so someone tried it" → it backfires (the fact) → punchline where the object reacts**
  ("The volcano basically said: no thanks").
- **Objects get faces** (the volcano has angry eyes); one simple mascot with big, readable reactions (shock, sweat drop).
- Full-frame 9:16 drawing, plain sky backgrounds, few props, close-ups on faces, smooth code animation of flat PNG-like parts.
- **Niche method:** take a topic that already proved itself on another channel (e.g. 3D "random fact" Shorts) and retell it
  in a different style (2D). Same as our `tools.research.outliers` + own angle; never copy the script.

## What we already have / what we changed
- Our pipeline already is "Claude Code makes the video" (research → playbook → edit.json → code-drawn animation → QA → panel).
  Instead of a paid image model we draw everything in code (free, consistent, no AI-image look).
- New: `obj_face` in `tools/explainer/anim_illo.py` (any live prop gets `"face": "worried|shock|angry|smug|happy|sleepy"`).
- New: project skills `.claude/skills/short-research` (step 1) and `.claude/skills/make-short` (steps 2–3) that hold our rules.
- New playbook format "Can-we? backfire" (`channels/shorts_playbook.md` §2).
