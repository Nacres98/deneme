# Gaming Shorts Producer: project notes for Claude

- Before writing any script, storyboard or `edit.json`: read `knowledge/style_playbook.md`; take facts only from `knowledge/facts.md`
  (add new ones there with an official link first); pick topics from `knowledge/idea_bank.md`; log uploads in `analytics/scoreboard.csv`.
- When the user sends videos to learn from: follow the study workflow in `knowledge/README.md`
  (analyze_reference.py + the `/watch` skill), write a note per video, and update the playbook.
- Pipeline: `python3 -m tools.shorts.build projects/<slug> [--draft]`; footage index: `tools/index_footage.py`.
- Voice: channel defaults live in `config/channel.json`. Omit `voice` in edit.json and drafts use Kokoro (free), finals use
  the ElevenLabs "Channel Narrator (design_3)" voice. The key is injected by the proxy. Starter plan: max output mp3_44100_128.
- Facts: every claim gets a source; label confirmed / reported / rumour. Never present speculation as confirmed,
  never pass GTA V footage off as GTA VI, never generate fake gameplay. Other creators' videos are style references only.
- The user writes in Turkish; reply in Turkish. Video narration and on-screen text are English (US audience).

## Skills (`.claude/skills/`)
- Installed skills are always on in this repo: before any task, check whether one fits and follow it. Sources and
  licenses are in each skill's `SOURCE.txt` / `LICENSE`. Add new skills only after reading them in full.
- Order of precedence when they disagree: the user > this CLAUDE.md > `knowledge/style_playbook.md` > a skill's generic advice.
- Replies stay in Turkish whatever a skill's examples show; narration and on-screen text stay English.
- Marketing skills: their "product marketing context" is `.claude/product-marketing.md`.
- ElevenLabs (video-use transcription, ad-creative TTS): the key is injected by the proxy. Never ask the user to paste a key
  or write one to `.env`; if a script insists on a key, run it with `ELEVENLABS_API_KEY=dummy`.
- video-lens: never run `share_report.py` unless the user asks for a share link in this conversation.
- Skills that suggest spawning sub-agents: only do so when the user asks.
- Not installed on purpose: caveman (forces terse English replies), agent-browser (needs a global CLI; Playwright is
  preinstalled, use webapp-testing), duplicates of built-ins (pdf, docx, xlsx, pptx, skill-creator, code-review, claude-api).
