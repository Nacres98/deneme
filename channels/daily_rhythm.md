# Daily rhythm (user request 2027-01-02)
Uploads go live at 03:00 Turkey time (7 PM New York). YouTube publishes no official "check at hour X" rule; the hours below are the user's 6 / 12 / 18 choice,
and they fit our first data (episode 1 got four pushes of about 300 views in its first 4 hours, then stopped). Retention takes 1-2 days (https://support.google.com/youtube/answer/9314415).

| Turkey time | What happens |
|---|---|
| 09:03 | First signal of last night's video (6 h). Report only |
| 13:30 | Claude Desktop on the user's computer reads Studio and leaves a Gmail draft |
| 14:03 | Interim report: direction, what is missing |
| 19:30 | Second Studio draft |
| 20:03 | **Decision report** (user 2027-01-02): per channel, has the last video stopped, does a new one go out tonight; then the scene plan and ALL dialogue of the next video as a draft, for the user's approval |
| after the yes | Voices and drawing. One Dollar Rich (2D): about 1 hour with checks. Boxhead (3D): about 2.5-3 hours, so a yes after 20:00 is for the next night or for stock |
| 22:53 | Last check: tonight's video and its Chrome text in the chat by 23:00. If it cannot be finished safely, skip the night: quality first |

## What to read
1. `python3 -m tools.analytics.pulse`: views and likes of every video, views at the same age (6/12/18/24/48/72 h), speed, RISING / slowing / STOPPED.
2. Compare the newest video with at least the 3 before it on the same channel, always at the same age. One video is noise; a direction needs 3.
3. **Studio data is the heart of the report** (user 2027-01-02): chose to watch %, retention curve, where viewers leave or rewatch, who they are (new / returning, age, countries). Claude Desktop on the user's
   computer reads it at 13:30 and 19:30 and leaves a Gmail draft `STUDIO RAPORU ...` (setup and prompt: `channels/studio_report_prompt.md`). Read the newest draft first; public numbers only fill gaps.
4. Map every drop and every flat or rising part of the retention curve to the scene and line on screen at that second (episode `tl.json`, Boxhead `family/plan.py`). Save the numbers in analytics/scoreboard.csv and the lesson in
   `analytics/lessons.md` (date, video, second, what was on screen, what we change). A lesson seen in 2 or more videos becomes a rule in the playbook.
5. No draft: say that the Studio data is missing and why it matters, give the public numbers, and offer the Chrome text. Do not guess the curve.

## Rules
- Lessons: at most 2 changes per new video, written down in the channel's README or playbook together with the number that caused them, so we can see what worked.
- Chose to watch < 50 % -> change the first second and the title. Good start but watched < 60 % -> shorter and faster. Both good -> keep the format, change only the story.
- Boxhead: the next office video goes out when the last one says STOPPED, or slows clearly (user 2027-01-02).
- Odd Door: One Dollar Rich continues; episodes about 1:30. "The Cleaner" stays paused.
- **Nothing is voiced or drawn before the user has approved the dialogue** (user 2027-01-02), on both channels. Dialogue drafts are English with the Turkish meaning next to it.
- **Scripts are written early, decided late** (user 2027-01-02). Drafts may wait in the repo. Before production, rewrite the draft with the Studio report of the previous video on the same channel (where viewers left or stayed, how many chose to watch); judging the report is Claude's job, the user is not asked to interpret it. Then show the final script once, "this is how I bring it, do you approve?", with one line per change: what the report said, what changed. Only after that yes: voices and drawing.
- No report of the previous video yet: the draft stays a draft, do not ask for approval.
- Never without the user's yes: uploading, publishing, replying to comments, changing a live video, Higgsfield credits.
- ElevenLabs: 10,330 characters left on 2027-01-02, resets 13 January; an episode uses about 1,300-2,000. Say so early if it will not last.
