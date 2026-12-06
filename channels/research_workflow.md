# From proven videos to ORIGINAL videos (workflow, both channels)

Goal: start every new video from a topic the audience has already proven it wants (very high views in our niche),
then make a version that is clearly our own: our question, our facts, our story order, our animation, our voice.

## 1. Find proven topics (outliers)
`python3 -m tools.research.outliers channels/<slug> [--top 40] [--shorts]`
- Searches the niche queries in `channels/<slug>/research/queries.txt` (edit them freely), metadata only, no video download.
- Ranks by **score = views ÷ channel subscribers**. A small channel with a huge video = the TOPIC did the work, not the brand.
- Also records **views/day**, the **intro hold** and the **rewatch peaks** from YouTube's "most replayed" heatmap
  (which beats people rewatch = what the audience found most interesting).
- Output: `channels/<slug>/research/outliers_<date>.md` (+ `.json`).

## 2. Pick (score each candidate 1–5 on each line; keep totals ≥ 16 of 25)
- **Proven demand**: high score or several videos on the same question doing well.
- **Fresh angle for 2026**: a new number, event or twist since those videos were made (their data is old = our opening).
- **Officially sourceable**: BLS / EIA / FAA / BTS / company filings can carry every claim (facts.md).
- **Animatable**: the core mechanism can be drawn (a flow, a split, a map, a before/after).
- **Fits the channel promise**: BTP = "what's behind a price"; RL = "the hidden system behind flying".

## 3. Make it original (non-negotiable)
- **Never copy**: no script lines, no title wording, no thumbnail layout, no footage, no music, no structure beat-for-beat.
  Their video is evidence of demand and a style reference only (CLAUDE.md).
- **Own question**: phrase the question our way and answer it with our own research. Read the reference only for what it
  *covers*. Then write a better path: newer data, a clearer mechanism, a counter-intuitive twist they missed.
- **Gap list**: for each reference write 3 things it did NOT answer or got outdated. At least one becomes our hook.
- **Own visuals**: our animation pack and mascot; a new visual for the core mechanism every time.
- **Own title + thumbnail**: built from our hook, tested A/B/C.
- **Different length/format when useful**: their 20-minute video → our 4–6 min version with the one answer.
  Their long video → 2–3 Shorts with our own lines.
- YouTube's reused-content and spam policies reward original commentary and transformation; this workflow is built for that.

## 4. Use the heatmap lesson
- A rewatch peak tells us which *kind* of moment the audience loves (a reveal, a number, a comparison). Plan our video
  so a comparable moment of our own lands every 45–60 s, and put the strongest one right after the hook.
- Low intro hold on a reference = their intro was slow; our hook must reach the first concrete number in < 10 s.

## 5. Record it
- Add the chosen idea to `channels/<slug>/ideas/NN_<topic>.md` with: reference links + scores, our gap list,
  our angle, title options, thumbnail idea, script. Facts go to `facts.md` with official links first.
- Then the normal pipeline + `channels/retention_playbook.md` + `python3 -m tools.explainer.qa`.
