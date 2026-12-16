---
name: short-research
description: Find and score the next Shorts ideas for a channel (Anchor Logic, Runway Logic, Plot Twist You). Use when the user asks for new Short ideas, topics, "what next", or before making a new Short when shorts_ideas.json has no unused, scored idea.
---

# Short research (step 1 of 2)

Goal: 3–5 scored ideas for one channel, written to `channels/<slug>/shorts_ideas.json`, each with a ready hook.

1. Read `channels/shorts_playbook.md` (§1 hooks, §2 formats) and the channel's `shorts_ideas.json` (skip used ideas).
2. Proven demand first (story engine): `python3 -m tools.research.story_engine scan channels/<slug>` (competitor Shorts for the
   questions in `research/story_queries.txt`), then collect this week's news with web search (official/primary links) into a
   JSON list and run `... story_engine news channels/<slug> news.json`. Long-form check: `tools.research.outliers`.
   Take topics that already worked for other channels, then find **our own angle** (format, question, payoff).
   Never copy another creator's script, title, thumbnail, characters or footage.
3. Pick the format per idea:
   - **"Can we…?" backfire** (20–30 s): one naive question, someone tries it, a single fact makes it backfire,
     then the plain answer and a loop line (no object-quote punchlines). Best for one-fact topics.
   - **Setup-fails** (30–40 s): the usual setup, its failure, fix, next failure… Best for "how is X built / priced".
   - Plot Twist You: "What if YOU…" story with a twist and a loop ending.
4. Facts: every claim needs an official or primary link. Add new facts to `channels/<slug>/facts.md` with a label
   (confirmed / reported / our math / illustrative) before the idea is marked ready. No source → drop the idea.
5. Score each idea 1–5 on: curiosity of the question, visual payoff (can we *show* it?), fact strength, US relevance.
   Keep ideas scoring ≥ 15/20.
6. Write one story card per idea in `channels/<slug>/stories/<id>.json` (schema in `tools/research/story_engine.py`) and run
   `python3 -m tools.research.story_engine check channels/<slug>`; fix every FAIL. Also list it in `shorts_ideas.json`: title (≤ 60 chars, correction/trigger word), hook line, format, facts used, score.
7. Report to the user in Turkish: the ideas, scores, sources (markdown links), which one you'd make first.
