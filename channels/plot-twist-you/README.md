# Plot Twist You: channel bible (channel 3, started 2026-12-08)

Working name "Plot Twist You" (user decides the final name this week; slug `plot-twist-you`). Launch: week of 2026-12-14 (first upload Wed Dec 16), then every Wed + Sat (`../schedule.json`). English narration and on-screen text (US audience).

## Format (modelled on the "What If" POV-story genre; reference study: `../research_whatif_2026-12-08.md`)
- Second-person story: "What if ...? ... You're Kai." 9–12 min, one warm narrator, dialogue in quotes and speech bubbles.
- Hook (first 20–25 s): 2–3 escalating "What if / But / And" lines with a big caption, then "So stay until the very end, because ...".
- Beats: underdog hero + one small brave/kind act → gossip / rival → secret or misunderstanding → low point → big public moment →
  payoff → final cute twist → "Would YOU ...? Yes or no? Tell me in the comments." + subscribe teaser for a sequel.
- A new picture every 4–7 s (one scene per 1–2 sentences), camera push/snap on reveals, no empty frames.
- Sequels ("Part 2") only for stories that beat the channel median.

## What we never copy
The reference channel's name, its protagonist name, characters, plots, titles, thumbnails or art. Our cast, sets and look are our own
(round "bean" kids with real skin tones, drawn in code in `tools/explainer/anim_story.py`). Titles may use the genre's "What If ..." form.

## Fixed hero (every story)
**Kai is the main character ("you") in every video**: same look (yellow hoodie, spiky hair), same personality (kind, a bit unlucky,
brave when it counts), same school (Maple Grove Middle). Only the story changes. Ollie (best friend), Mom and Dad are recurring;
other characters come and go, and Mira / Brick / Zara can return when a story fits. A recognisable hero builds a returning audience.

## Cast (story 01; add new ones to CAST in anim_story.py)
- **Kai** (you): yellow hoodie, spiky hair, kind, bad at games at first.
- **Mira**: quiet girl, white headphones, secretly "Ghostmoth", the world's #1 Sky Rush player.
- **Ollie**: best friend, curly orange hair and glasses, conspiracy theories.
- **Brick**: loud rival in a red jersey; not evil, gets humbled and becomes nicer.
- **Zara**: knows every rumour, phone always in hand.
- **Principal Hawthorne**, **Mom**, **Dad**, background kids kid1–kid3.

## Content rules
- Kid-safe: crushes stay sweet (blushes, notes, chocolate milk), no violence, no meanness without consequence, kindness wins.
- "Made for kids" is decided honestly per upload (the stories are about middle schoolers; if the target is kids, mark it).
- Fiction: no facts to source, but no real brands, real games, real people or real streamers. Games and apps are made up (Sky Rush).

## Pipeline
- Story source: `videos/<NN-slug>/script.py` → writes `edit.json` (scene = narration + `{"type": "shot"|"card", ...}`; schema in anim_story.py).
- Draft/final: `python3 -m tools.explainer.render channels/plot-twist-you/videos/<id> [--draft --still]` (voice: Kokoro af_heart, free,
  set in `channel.json`), then `python3 -m tools.explainer.qa <proj>`.
- Upload calendar & panel as for the other channels (`../README.md`, "Yükleme paneli").
