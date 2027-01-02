# Gaming Shorts Producer: project notes for Claude

- Before writing any script, storyboard or `edit.json`: read `knowledge/style_playbook.md`; take facts only from `knowledge/facts.md`
  (add new ones there with an official link first); pick topics from `knowledge/idea_bank.md`; log uploads in `analytics/scoreboard.csv`.
- When the user sends videos to learn from: follow the study workflow in `knowledge/README.md`
  (analyze_reference.py + the `/watch` skill), write a note per video, and update the playbook.
- Pipeline: `python3 -m tools.shorts.build projects/<slug> [--draft]`; footage index: `tools/index_footage.py`.
- Voice: channel defaults live in `config/channel.json`. Omit `voice` in edit.json and drafts use Kokoro (free), finals use
  the ElevenLabs "Channel Narrator (design_3)" voice. The key is injected by the proxy. Starter plan: max output mp3_44100_128.
  Explainer channels override this in `channels/<slug>/channel.json`: Anchor Logic (ex Behind The Price, renamed 2026-12-16; old
  work in `channels/_archive/behind-the-price`) and Runway Logic finals use their ElevenLabs designed narrators again
  (user choice 2026-12-16: the local voice sounded bad; ~450 characters a Short, check the quota at /v1/user/subscription).
  The Chatterbox clone settings are kept as `voice_final_chatterbox` (fallback only). Plot Twist You uses Kokoro af_heart.
- Facts: every claim gets a source; label confirmed / reported / rumour. Never present speculation as confirmed,
  never pass GTA V footage off as GTA VI, never generate fake gameplay. Other creators' videos are style references only.
- The user writes in Turkish; reply in Turkish. Video narration and on-screen text are English (US audience).
- Shorts (9:16): `python3 -m tools.explainer.short channels/<slug>/shorts/<id> [--draft] [--still]`; write a fresh short script
  (not a cut of the long video), same scene schema + `headline`; hard cuts, no empty frames, under 60 s.
- Upload panel for both channels (encrypted, claude.ai artifact): after every finished video/Short, refresh it as described in `channels/README.md` ("Yükleme paneli");
  every new video/Short must land in the upload calendar (`channels/schedule.json`). Since 2026-12-15 all three channels are
  Shorts-only (4 Shorts a week per channel: Mon/Wed/Fri/Sun, see shorts_playbook.md §5): follow `channels/shorts_playbook.md` and pick ideas from `channels/<slug>/shorts_ideas.json`.
- Explainer videos/Shorts: follow `channels/retention_playbook.md` (consistent script, never boring, no empty frames); run
  `python3 -m tools.explainer.qa <proj>` after every final render and fix every FAIL before sending or publishing.
- New explainer topics start from proven demand: `python3 -m tools.research.outliers channels/<slug>` and
  `channels/research_workflow.md` (score, gap list, own angle). Never copy another creator's script, title, thumbnail or footage.
- yt-* skills (2026-12-16, MIT, github.com/pedrambuilds/youtube-agent-skill, reviewed: local scripts only, no network): in
  `.claude/skills/yt-*`. Their `~/.claude/youtube/` files live in `config/youtube/`; at session start run
  `ln -sfn "$PWD/config/youtube" ~/.claude/youtube`. Our rules win over theirs (facts.md sources, Shorts skeleton, no copying).
  Studio skills (yt-retention, yt-stats, yt-reply, yt-plan, Chrome parts of yt-ideas) need the Chrome connector in the Claude
  desktop app; read-only, and replies post only after the user says yes.
- Mini series channel (2026-12-28, user decision): series 1 is "Nobody Looks at the Cleaner", see `channels/night-cleaner/README.md` (story bible, episode plan, look rules).
- PAUSED (2027-01-02, user): "Nobody Looks at the Cleaner" is on hold after ep. 1; Odd Door runs only "One Dollar Rich" (`channels/night-cleaner/series-one-dollar-rich/README.md`).
- Panel (2026-12-28, user): Odd Door Studios (`channels/night-cleaner`) takes the place of Runway Logic in the panel and calendar; Runway files stay in the repo, make nothing new for it. Episode upload sheets live in `channels/night-cleaner/shorts/<id>/`.
- Daily rhythm (2027-01-02, user): scheduled check-ins at 09:07, 15:07, 21:07 and 22:53 Turkey time follow `channels/daily_rhythm.md`; numbers come from `python3 -m tools.analytics.pulse` (commit `analytics/snapshots.csv` after each run).
