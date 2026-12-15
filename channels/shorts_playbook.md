# Shorts playbook: all three channels are Shorts-only (since 2026-12-15)

The user's decision (2026-12-15): all three channels move from long videos to Shorts, following the Jack Craig method.
- **Panel:** every earlier video and Short was removed (`tools/panel/deleted.json`); the files stay in the repository. Channel details (name, description, avatar, banner, SEO) stay.
- **Superseded:** the long-form plan (`long_form_plan.md`) is replaced. Its researched topics are kept as raw material for Shorts.

## 1. The method (Jack Craig, as reported)
His own pages could not be opened from this container. These points come from published summaries of his videos (sources at the end), so they are labelled *reported*.
- **Three filters for every idea.** An idea must pass all three; we score each 1–5 and make only ideas totalling ≥ 12 of 15:
  1. **Universal relatability**: almost every viewer has lived it or wondered about it ("why is the window shade up for landing?").
  2. **Completion compulsion**: a looped arc that only makes sense once you reach the end. The last line leads back into the first.
  3. **Open-loop hook**: the first line asks a question and does not answer it until the end.
- **The metric that matters**: how many viewers get past the first ~3 seconds (YouTube Studio → Shorts: *viewed vs swiped away*). Judge a Short on that and on its first hours of push, not on total views.
- **Volume and consistency**: his finance/business Shorts channel reportedly passed 235,000 subscribers in 100 days with steady daily posting. We post one Short a day per channel.
- **What we do not copy**: his AI-imitation experiment (AI clips "in the style of" another viral channel) goes against our rules. Never copy another creator's format, script, title or footage, and never generate fake footage.

## 2. Our Shorts rules (method + our retention rules)
- **Length:** 25–45 s (hard cap 59 s). One idea per Short. Script 70–110 words.
- **Second 0:**
  - the first frame already shows the subject and a 3–6 word question on screen; no logo, no intro;
  - the narrator's first sentence is the open-loop question.
- **Beats:**
  1. hook question (0–3 s)
  2. "here's the thing" twist (3–8 s)
  3. 2–3 fast proof beats, a hard cut every 2–4 s
  4. payoff (the answer)
  5. loop line that leads back into the first frame
- **No outro**, no "subscribe" at the end; subscribing goes in the pinned comment. The last frame cuts straight into the first.
- **Captions** are big and centred low. On-screen text is at most 6 words at a time.
- **Series names** make each channel recognisable:
  - Runway Logic: **"Plane Secrets"**
  - Behind The Price: **"Why It Costs That"**
  - Plot Twist You: **"What If YOU…"**
- **Titles** are ≤ 60 characters: the question itself, plus one hashtag in the description (`#shorts` is not needed).
- **Facts (RL and BTP):** only from the channel's `facts.md` with an official link, labelled confirmed / reported / our math. Every idea marked *(verify)* is sourced before it is scripted.
- **Production:**
  - render with `python3 -m tools.explainer.short channels/<slug>/shorts/<NN-slug> [--draft] [--still]`;
  - voice: Chatterbox clone (RL, BTP), Kokoro af_heart (PTY);
  - QA 0 FAIL, then a contact sheet, then the panel refresh.

## 3. The feedback loop (every day)
- **48 hours after upload:** note *viewed vs swiped away*, average % viewed and views in `analytics/scoreboard.csv`.
- **Weak hook** (viewed share clearly below the channel's average): remake the same idea with a new first second and first line. That is allowed; it is our own Short.
- **A Short far above average:** its *type* of question becomes the next 3 ideas (the series grows from winners).
- **Weekly:** drop the idea types that lose twice; add new ideas to `shorts_ideas.json` from outlier research (`python3 -m tools.research.outliers channels/<slug> --shorts`).

## 4. Channel concepts
| Channel | Promise in one line | Series | Audience |
|---|---|---|---|
| Runway Logic | "The hidden reason behind everything you notice on a plane." | Plane Secrets | US travellers, 18–45; not made for kids |
| Behind The Price | "The real reason everyday things cost what they cost." | Why It Costs That | US shoppers, 18–45; not made for kids |
| Plot Twist You | "A 45-second story where YOU are the main character, with a twist at the end." | What If YOU… | children and families; **made for kids decision is the user's** (see `plot-twist-you/channel_setup.md`) |

The idea banks are in `channels/<slug>/shorts_ideas.json`. The panel's "Sırada" list reads them.

## Sources (method, reported)
- [LADbible on Jack Craig's Shorts channel](https://ladbible.com/entertainment/youtube/jack-craig-youtube-shorts-earnings-409207-20250115)
- [Review of "I BLEW UP a YouTube Channel in 24 Hours with AI"](https://income-reality-check.pages.dev/a/i-blew-up-a-youtube-channel-in-24-hours-with-ai/)
- [Modern Creator summary: "I Blew Up a Beginner's YouTube Channel in 7 Days"](https://moderncreator.app/2026-09-04-jack-craig-i-blew-up-a-beginner-s-youtube-channel-in-7-days) (summary text only)
