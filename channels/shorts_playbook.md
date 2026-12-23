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
- **Volume and consistency**: his finance/business Shorts channel reportedly passed 235,000 subscribers in 100 days with steady daily posting. We post 4 Shorts a week per channel (see §5).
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
- **Motion, not slides (user feedback 2026-12-15):** every scene moves the whole time. Explain with an animated diagram, not a
  sequence of still pictures:
  - make props `live` and animate them with `anim` (panes slide apart, air flows, cracks grow, flakes settle, planes fly);
  - move the camera with a `cam.keys` path (fly into the detail, then pull back out of the next scene: match cuts);
  - keep the same diagram across scenes and continue its state, so the cut feels like one continuous shot;
  - people are `live` (they breathe).
  Reference: `runway-logic/shorts/09-window-hole/edit.json`.
- **Escalation story format (user feedback 2026-12-15, ref `knowledge/videos/finleyfinn_secure_bank.md`):** tell the
  explainer as "You are building X": problem → your fix → a new problem (or a rival's smarter trick) → better fix, 4–6 rounds,
  then the payoff line that loops back to the first shot. Each fix is one sourced fact. Rules:
  - a new shot every ~2 s (one scene per clause; `pad` ≤ 0.08); same world, new camera angle, camera always moving;
  - narration fast and deadpan (target 190–215 wpm), 2nd person from the first word;
  - a narrator character is optional (user feedback 2026-12-16): in the full-bleed format Max/Juno are left out, because the
    subject (window, sign, product) needs the whole frame and the story is told in 2nd person; use a character only when it is
    the protagonist of the story (PTY's Kai) or does something the plot needs;
  - only tiny labels/counters on screen; the props carry the information.
- **Setup-fails format (user feedback 2026-12-16, ref `knowledge/videos/blueprintoon_channel.md`):** the escalation story is told as
  "the usual setup fails, then we fix it": show the common setup, its concrete failure, one fix (a sourced fact), the next failure,
  the next fix, until the finished setup. On screen:
  - `"layout": "full"` (art fills the 9:16 frame; the headline shows only in the first 1.5 s and as the cover);
  - `"sub_style": "word"` (small white one-word captions, low at y 1600 so they never cover faces; `"sub_y"` overrides — user feedback 2026-12-16);
  - time chips per scene `"skip": "days later"` / `"skip": "rewind: 1930s"` (⏩/⏪ top-left);
  - in-world item labels (label style `"item"`, angle via `"rot"`), named after the part that was just added;
  - cover/first frame: 2 big words, yellow + white, over the subject;
  - past scenes: `"tint": "sepia"` (works on live/camera scenes too);
  - story-engine (PTY) shots in full layout: character `"scale"` ≈ 0.68, two characters at x 0.405 / 0.595, cam zoom ≤ 1.2;
  - title: a correction with a trigger word (NEVER / NOT / NEEDS / ACTUALLY) and one specific visual detail.
- **"Can we…?" backfire format (user feedback 2026-12-16, ref `knowledge/videos/twetsfyp_claude_method.md`):** 20–30 s,
  50–80 words, 5–8 scenes. Hook = a naive question ("Can we just…?" / "What happens if you…?"); then "so someone tried it";
  then the backfire (the sourced fact); then the payoff. (The object-quote punchline "the X basically said: …" is dropped,
  user feedback 2026-12-16: it felt silly; see "Flow" below.)
  Objects get faces (`"face"` on a live prop); no narrator character; same full-bleed layout, word captions and chips
  as the setup-fails format. Use it for single-fact topics; keep setup-fails for multi-step "how it's built" topics.
- **Flow (user feedback 2026-12-16: "the story feels silly, the ending isn't smooth, transitions must be good"):**
  - Every line follows from the one before: link beats with **but / so / that's why / because / then**, never a list of
    unrelated "and then" facts. Read the script aloud: if a line could be swapped with its neighbour, rewrite it.
  - The ending is the **answer to the hook**, said plainly, then a last line that naturally leads back into the first
    (loop). No joke quotes from objects, no random gags, no "fine, I'll go hit a tree".
  - Faces on objects only show feeling (worried, surprised, relieved); they never "talk".
  - Visual continuity: stay in one world and move the camera (pan, zoom, dive) instead of jumping between unrelated
    sets; at most one set change per 3 scenes, and the last scene matches the first scene's picture so the loop is seamless.
  - `story_engine check` flags lines without connectors and object-quote endings.
- **Stake → question → twist → steps (user rule 2026-12-16, ref `knowledge/videos/ig_dopamin_reel.md`):** every Short uses
  this skeleton on top of the Flow rule.
  1. **Stake** in the first 3 s: a thing, a risk, now ("Lightning is about to hit your plane.").
  2. **Big question** right after: a scene with `"ask": "WILL IT …?"` (orange card, impact SFX). Keep it to 3–4 words.
  3. **Expectation A, then twist B**: say what you'd think, then what really happens ("You'd think no… But the ship floats").
  4. **Three numbered steps** for the mechanism: lines start "First / Then / And" (never a bare "One:" / "Two:": the TTS swallows it and captions mishear it),
     scenes carry `"step": 1, "step_label": "hollow"` (yellow chip top-left, pop SFX). Story topics may skip steps.
  5. **Re-hook** every ~8–10 s: a "but / here's the catch" line that opens the next small question.
  6. **Persistent element**: `"progress": true` (top bar) and a `"meter": "WAVE HEIGHT"` chip; scenes set `"meter": "40 ft"`
     when the story moves (the value carries forward and pops on change). Values must come from facts.md.
  7. **Loop ending** as in Flow. No CTA begging.
- **No outro**, no "subscribe" at the end; subscribing goes in the pinned comment. The last frame cuts straight into the first.
- **Captions** are big and centred low. On-screen text is at most 6 words at a time.
- **Series names** make each channel recognisable:
  - Runway Logic: **"Plane Secrets"**
  - Boxhead Buddy: **"Buddy vs Grump"** (wordless skits; replaced Anchor Logic 2026-12-16, see §Skits)
  - Anchor Logic: **"Sea Secrets"** (paused 2026-12-16: files kept, nothing produced; Behind The Price archived)
  - Plot Twist You: **"What If YOU…"**
- **Titles** are ≤ 60 characters: the question itself, plus one hashtag in the description (`#shorts` is not needed).
- **Facts (RL and Anchor Logic):** only from the channel's `facts.md` with an official link, labelled confirmed / reported / our math. Every idea marked *(verify)* is sourced before it is scripted.
- **Production:**
  - render with `python3 -m tools.explainer.short channels/<slug>/shorts/<NN-slug> [--draft] [--still]`;
  - voice: ElevenLabs designed narrators (RL, Anchor Logic; since 2026-12-16), Kokoro af_heart (PTY);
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
| Anchor Logic | "The hidden physics and stories of the ocean and the ships on it." | Sea Secrets | US viewers 18–45 curious about the sea; not made for kids |
| Plot Twist You | "A 45-second story where YOU are the main character, with a twist at the end." | What If YOU… | children and families; **made for kids decision is the user's** (see `plot-twist-you/channel_setup.md`) |

The idea banks are in `channels/<slug>/shorts_ideas.json`. The panel's "Sırada" list reads them.

## 5. Posting frequency (researched 2026-12-15)
- **YouTube's own line (reported from a Creator Insider interview with the Shorts product lead):** the number of Shorts posted is not what makes one take off; quality comes first. Posting a lot does not hurt the other Shorts either.
- **Third-party data (correlation, not proof):** vidIQ's study of 10.2 million channels finds growth rises with upload frequency; a sample of 168 breakout channels found Shorts-first channels posting about 5 a week, and only about 1 in 10 posting more than daily.
- **Our plan:**
  - **Now:** 4 Shorts a week per channel, Mon / Wed / Fri / Sun, at the staggered US lunch times (`schedule.json` → `short_weekdays`). Every Short has to clear the 12/15 idea score and QA; we never ship a weaker Short just to fill a day.
  - **Step up to 5, then 7 a week** only when both hold: at least one week of finished Shorts in the buffer, and the channel's *viewed vs swiped away* share holds steady for two weeks.
  - **Step down** if quality slips (QA fails, weaker hooks).
- Sources:
  - [vidIQ upload frequency study](https://vidiq.com/research/youtube-upload-frequency-study/)
  - [vidIQ first 10 videos study](https://vidiq.com/research/youtube-first-10-videos-study/)
  - [OverseerOS breakout channels](https://www.overseeros.com/blog/youtube-upload-frequency)
  - [Benzinga on the Shorts lead's comments](https://benzinga.com/z/34020532)
  - [TechCrunch: YouTube demystifies the Shorts algorithm](https://techcrunch.com/2023/08/25/youtube-demystifies-the-shorts-algorithm-views-and-answers-other-creator-questions/)
  - [AIR Media-Tech on Shorts frequency](https://air.io/en/youtube-hacks/how-often-should-you-post-shorts-to-grow-faster)

## Sources (method, reported)
- [LADbible on Jack Craig's Shorts channel](https://ladbible.com/entertainment/youtube/jack-craig-youtube-shorts-earnings-409207-20250115)
- [Review of "I BLEW UP a YouTube Channel in 24 Hours with AI"](https://income-reality-check.pages.dev/a/i-blew-up-a-youtube-channel-in-24-hours-with-ai/)
- [Modern Creator summary: "I Blew Up a Beginner's YouTube Channel in 7 Days"](https://moderncreator.app/2026-09-04-jack-craig-i-blew-up-a-beginner-s-youtube-channel-in-7-days) (summary text only)


## Skits (Boxhead Buddy, user choice 2026-12-16, style reference: @capybluh, studied only)
- **Wordless** 10–20 s comedy: no narration, the joke is in poses, faces, timing and SFX. **Except comparison beats** (user rule
  2026-12-16): an announcer says each rung ("One dollar… One MILLION dollars!") via scene `say` (ElevenLabs, channel.json `voice`). Renderer `tools/skit/` (skit.json).
- **Own characters only:** Buddy (cube head, orange hoodie, navy pants) and Grump (blocky green frog). Never Roblox's Noob,
  Minecraft's Steve, GTA or any game's characters, logos or names; no "GTA 6" bait titles. Never copy another channel's skit;
  use common formats ($1 vs $1M, expectation vs reality, kid vs adult, then vs now) with our own jokes.
- **Each rung = say → try → goes wrong** (user rule 2026-12-16, ref Steak $1 vs $1M): the announcer says the price, Buddy
  tries to eat/use it, it goes wrong in a funny way (falls, brain freeze, hits gold, Grump steals it), with eating SFX behind
  (slurp, chomp, munch, crunch, gulp, clank, brrr, burp, sad trombone) and a comic SFX word (PLOP, CHOMP, CLANK!).
- **Montage** (panel reference 2026-12-16 "When I'm Lucky", studied only): one fixed caption on top (spec `caption`),
  4 moments × 3 hard-cut shots (wide action 1.3 s → close-up of the thing 0.9–1.1 s → face close-up 1.3–1.9 s, slow push-in);
  light `soft_swish` on cuts inside a moment, `soft_whoosh`+`soft_swish` into each new moment, diegetic SFX.
  Faces: `lucky` (half-lidded smirk, one brow up), `whistle` (+ `notes` emote). First: `03-lucky` (v2 follows the reference
  moments: vending double drop, upright bottle flip, bin basket, found bill; throws use real ballistic `traj` arcs).
- **Reality vs imagination** (panel reference 2026-12-17): caption swaps on every cut ("How parents see it" / "How I see it"),
  ~2 s per shot; reality = eye level with Mom reacting, imagination = epic wide shot with Buddy small, slow push-in; a chase gets
  4–5 punch-in cuts of 0.2–0.4 s (`tr: []`, motion continuous across them); end on the biggest one (run at the camera). First: `04-parents-see`.
- **Clean SFX, no sizzle** (user rule 2026-12-17, "kulak yorucu cızırdama olmasın"): the skit mix is written with ONE fixed gain
  (`audio.write_wav_linear`: gentle compressor, target -16 LUFS, peak -1 dB) instead of dynamic loudnorm, which pumped up noisy SFX
  tails. Noise SFX are band-limited to ~1.3–1.8 kHz with rounded grains, every SFX has a click-free fade in/out, the announcer is
  de-essed (above 4.5 kHz -9 dB). Check after every render: >4 kHz share under 2 %, 2–4 kHz under 6 %, no clipping.
- **Activity list + cheer voices** (panel reference 2026-12-23 "What do you do for fun on Christmas?"): one title on top
  (spec `caption`) and the activity under it in channel green (scene `sub`, pops in on the cut); 2–3.5 s per activity with a
  second angle (`tr` light swish) inside the longer ones; end on a still, quiet contrast (phones). Characters cheer in their
  OWN voices (user rule: "karakterin kendine özgün sevinme sesleri … ağız yapısı ile orantılı"): scene `cheer`:
  `[t, word, actor, gain_db, pitch, formant_shift]` with words yay / woohoo / wheee / yippee / hehe / ooh / wow / yeah / oof / hmm
  from `tools/skit/cheer.py` (additive formant synth, harmonics below 3.6 kHz); the mouth is lip-synced from the same track
  (opens with loudness, "ee" wide with teeth, "oo" small and round, "ah" tall with tongue). Buddy 340 Hz / 1.12, Pip 262 Hz / 1.03.
  Pair a cheer with `cheer_up()` (arms up + hop) and the `joy` face (^^ eyes). First: `05-christmas-fun`.
- **3D look** (user rule 2026-12-23, after #05 v1: "referans videoda modelden çıktı alınmış efekti var… karakterler küçük… saçmalama"):
  Boxhead Buddy skits that follow a 3D reference are rendered in 3D: `tools/skit3d/` (Blender `bpy` in `/root/.venvs/bpy`, Cycles CPU,
  50 % res + denoise, upscaled to 1080x1920; ~10 s a frame). Characters are jointed block rigs (`kit.Char`: arms with elbows, legs
  with knees, spine lean/twist, painted face texture with lip sync), sets with soft sun shadows, lumpy-leaf trees, lattice fence,
  snow-on-grass ground. Camera at the characters' eye level, characters fill about half the frame height. Motion: anticipation
  before every action (crouch before a jump, wind-up before a throw), follow-through after, real gravity for everything that flies.
  Workflow: `scene3d.py <shot> --still t1,t2 --pct 30 --samples 8` previews -> `render_all.sh` -> `compose.py` (captions + mix).
- **Character voices and SFX = ElevenLabs sound-effects model** (user rule 2026-12-23: the synth voice/SFX "berbat"): our own
  prompts per clip in `audio/prompts.json`, `tools/skit3d/sfxgen.py` caches them; every clip is band-tamed (bright clips -> 4.5 kHz
  shelf), click-free fades, fixed-gain mix at -16 LUFS. Lip sync from the clip (`tools/skit3d/lipsync.py`). Keep Buddy's voice prompt
  ("cute cartoon kid character…") and Grump's ("goofy cartoon character with a slightly deeper friendly voice…"; Grump = `kit.Frog`, the 3D sidekick like the reference's animal mascot) the same in every Short.
- **No background music in skits** (user rule 2026-12-17: "o hep kalan müzik kulak yoruyor"): `music.on: false`;
  SFX + transition sounds only. Applies to Boxhead Buddy skits unless the user asks again.
- **Sound = clear but calm** (user rule 2026-12-16, after Chips v1 "crunch was tiring"): SFX are band-limited (`_band`,
  ~150–3000 Hz; <10 % energy above 4 kHz), no piercing crackle or hiss; transitions use `soft_whoosh`/`soft_swish` and are
  clearly audible (no bed now) so they are noticed, not harsh. Check with the >4 kHz share per SFX before sending.
- **Shape:** a ladder or contrast the eye reads in 1 s (top caption ticks, the current one big and green) → each beat escalates
  → the last beat flips it (Grump wins, or the cheap one was better) → hard cut back to beat 1 (loop).
- **Timing:** 2–3 s per beat, a reaction (face + emote + SFX) in every beat, camera punch-in on the payoff.
- **Era ladder** (panel reference 2026-12-16, Oreo 2000/2026/2050, studied only): ticks are years (2000 green → 2026 yellow →
  2050 red), the announcer says each year, Buddy opens the SAME snack each time and gets less (2000 overflows, 2026 mostly air,
  2050 one crumb, Grump steals it). Invented brands only (CRUNCHOS). Props: `bag` (puff, open, rot), `chip`; items can
  `attach` to a hand. First: `boxhead-buddy/shorts/02-chips-years`.
- Upload sheet as usual; no facts needed, but no real brands, no food waste jokes that look like real waste of real products.
