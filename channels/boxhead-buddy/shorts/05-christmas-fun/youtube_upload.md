# Short 05-christmas-fun: upload sheet (YouTube Studio / mobile app)
Format: "How do you have fun on Christmas?" (title on top, the activity name under it on every new activity)
v2 (2026-12-23, after user feedback "3D render look, realistic moves, characters bigger, better voices"): rendered in 3D
(Blender/Cycles, our own models built in code: `tools/skit3d/`), camera at the characters' eye level, characters fill half the frame.
Adapted from a reference the user uploaded to the panel (structure and shot rhythm only: tree intro, snowball fight, sledding,
snowman, everyone on their phones). Our own characters (Buddy + Grump, the channel's own frog sidekick, in 3D), our own art, no music.
Voices and SFX: generated for this video with the ElevenLabs sound-effects model from our own text prompts
(`audio/prompts.json`); the mouths are lip-synced from the voice clips (open = loudness, width = brightness).
Extra shot not in the reference: opening presents (toy robot). Physics: real gravity (characters ~1.3 m): snowballs, the hat
tossed onto the snowman, the gift lid, Grump's frog hop and the jumps fly on ballistic arcs.
Pipeline: `render_all.sh` (frames) -> `python3 compose.py` (captions + mix -> build/short.mp4). v1 (flat 2D) kept in `v1_2d/`.

## Title (≤ 60 chars)
- A: How Do You Have Fun on Christmas? 🎄
- B: Christmas Fun Be Like…
- C: Every Kid's Christmas (Until the Phones Come Out)

## Thumbnail
Cover frame: `build/cover.jpg` (pick it in the YouTube app when uploading).

## Description
```
Snowball fights, sledding, a snowman, presents… and then everyone's on their phone. 🎄📱 Which one is YOUR Christmas?
Boxhead Buddy: funny animated Shorts, new ones every day.
Original animation and characters.

#shorts #christmas #animation
```

## Pinned comment
```
Be honest: snowball fight ❄️ or phone 📱?
```

## Tags
christmas, christmas shorts, how do you spend christmas, snowball fight, sledding, snowman, relatable shorts, funny animation, boxhead buddy

## Settings
- Format: Short (vertical 1080x1920, under 60 s) · Category: Comedy · Language: English (US)
- Captions: none needed (on-screen captions only; the cheers are not words that need subtitles)
- Altered or synthetic content: No (drawn cartoon animation; no realistic people or events)
- Audience: not made for kids · Comments: on
- Schedule: see the panel "Yükleme takvimi" (seasonal: best before 25 Dec)
- 1–2 h after upload: check "viewed vs swiped away" in Studio; note it at 48 h in analytics/scoreboard.csv

## Referans videolar
Panele yüklediğin referans.
- [What do you do for fun on Christmas?](https://www.youtube.com/shorts/6m7qa67U5fI) · 246 B izlenme · aktivite sırası ve çekim ritmi
