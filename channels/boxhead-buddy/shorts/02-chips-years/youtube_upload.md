# Short 02-chips-years: upload sheet (YouTube Studio / mobile app)
Series: **Buddy vs Grump** · format: era ladder skit (2000 → 2026 → 2050), announcer says each year
Adapted from a reference the user uploaded to the panel (structure only: year label, open the same snack, less inside
every era). Our characters, our invented brand CRUNCHOS, our gags (air hiss, Grump steals the last crumb).
v2 (2026-12-23, user: "remake all Boxhead Buddy Shorts like the 3D Christmas one, check the references for the right proportions"):
rendered in 3D (Blender/Cycles, `tools/skit3d`), framed like the panel reference: one static camera at table height, Buddy big behind a
wooden table, grey wall, blinds, couch. Single big year label on top (2050 in red). Hands placed with IK on the bag and chips; chips and
the last crumb fall under real gravity. New ending: Grump peeks over the table and steals the crumb with his tongue. Voices/SFX:
ElevenLabs sound-effects generations from our prompts (`audio/prompts.json`), the announcer lines are the channel voice. v1 in `v1_2d/`.
Pipeline: `render_all.sh` -> `python3 -m tools.skit3d.compose channels/boxhead-buddy/shorts/02-chips-years`.

## Title (≤ 60 chars)
- A: Chips: 2000 vs 2026 vs 2050
- B: Opening a Bag of Chips in 2000 vs 2050
- C: Chips in 2050 Be Like…

## Thumbnail
Cover frame: `build/cover.jpg` (the giant 2050 bag; pick it in the YouTube app when uploading).

## Description
```
Opening a bag of chips in 2000 vs 2026 vs 2050. The bag keeps getting bigger… 🥔💨
Boxhead Buddy: short comedy skits, new Shorts 4x a week.
Original animation and characters. CRUNCHOS is a made-up brand.

#shorts #animation #funny
```

## Pinned comment
```
Be honest: how many chips were in YOUR last bag? 💨
```

## Tags
2000 vs 2026 vs 2050, chips, shrinkflation, funny shorts, animation, cartoon, then vs now, funny frog, boxhead buddy

## Settings
- Format: Short (vertical 1080x1920, under 60 s) · Category: Comedy · Language: English (US)
- Captions: none needed (the only words are the three years, also shown on screen)
- Altered or synthetic content: No (drawn cartoon animation; no realistic people or events)
- Audience: not made for kids · Comments: on
- Schedule: see the panel "Yükleme takvimi" (4 Shorts a week: Mon, Wed, Fri, Sun; US Eastern 12:00)
- 1–2 h after upload: check "viewed vs swiped away" in Studio; note it at 48 h in analytics/scoreboard.csv

## Referans videolar
Panele yüklediğin referans.
- [Oreo 2000 vs 2026 vs 2050](https://www.youtube.com/shorts/NL4Hrvis-_8) · 285 Mn izlenme · yıl merdiveni, aynı paketi açma
