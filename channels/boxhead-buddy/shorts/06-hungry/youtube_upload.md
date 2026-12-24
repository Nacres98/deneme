# Short 06-hungry: upload sheet (YouTube Studio / mobile app)
Format: "When I'm hungry:" (title on top), "Mom:" / "Dad:" / "Grandma:" under it; three answers that escalate.
Idea: our own, from proven demand: family comparisons ("With mom vs With dad") are the top format of a big kids' 3D Shorts
channel the user pointed to (5-72 M views each, checked 2026-12-24). We did not copy any of their stories, shots or characters:
one carrot slice (Grump steals it) -> Dad's sandwich tower that topples (bread lands on Buddy's head, Grump catches a tomato)
-> Grandma slides dish after dish across the table, then a giant cake; Grump hugs a cookie, Buddy's stomach growls again (loop).
3D (Blender/Cycles, `tools/skit3d/`, kitchen + food in `sets3.py`, Dad/Grandma added to the kit). Voices and SFX: ElevenLabs
sound-effects model from our own prompts (`audio/prompts.json`), mouths lip-synced. Physics: plate handoff with IK hands, Grump's
hop, tossed slices on ballistic arcs, the tower tips like a rigid stack (theta'' = 3g/2h sin theta) then flies apart, dishes slide
with friction (mu 0.3) and stop, the cake drops the last 6 cm under gravity.
**Music:** none in the file. Add a trending sound in the YouTube app when uploading (Add sound); keep it around 20-30 % so the
voices and SFX still read.

## Title (≤ 60 chars)
- A: When I'm Hungry: Mom vs Dad vs Grandma 😋
- B: Mom vs Dad vs Grandma When I'm Hungry
- C: Asking for a Snack: Mom vs Dad vs Grandma

## Thumbnail
Cover frame: `build/cover.jpg` (pick it in the YouTube app when uploading).

## Description
```
One carrot slice, a sandwich tower, or a whole feast… who feeds YOU the most? 😋🥪🍰
Boxhead Buddy: funny 3D animated Shorts.
Original animation and characters.

#shorts #animation #relatable
```

## Pinned comment
```
Mom, Dad or Grandma: who feeds you the most? 👇
```

## Tags
mom vs dad, mom vs dad vs grandma, when im hungry, grandma food, relatable shorts, funny animation, 3d animation, boxhead buddy

## Settings
- Format: Short (vertical 1080x1920, under 60 s) · Category: Comedy · Language: English (US)
- Captions: none needed (on-screen captions only)
- Altered or synthetic content: No (cartoon animation; no realistic people or events)
- Audience: not made for kids · Comments: on
- Schedule: see the panel "Yükleme takvimi"
- 1–2 h after upload: check "viewed vs swiped away" in Studio; note it at 48 h in analytics/scoreboard.csv
