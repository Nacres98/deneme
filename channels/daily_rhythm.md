# Daily rhythm (user request 2027-01-02)
Uploads go live at 03:00 Turkey time (7 PM New York). YouTube publishes no official "check at hour X" rule; the hours below are the user's 6 / 12 / 18 choice,
and they fit our first data (episode 1 got four pushes of about 300 views in its first 4 hours, then stopped). Retention takes 1-2 days (https://support.google.com/youtube/answer/9314415).

| Turkey time | Age of last night's video | What happens |
|---|---|---|
| 09:07 | 6 h | First signal. Report only, change nothing |
| 15:07 | 12 h | **Decision report**: compare with the earlier videos, choose tonight's video, start making it if none is finished |
| 19:00 | 16 h | Latest start of a new production (2 h of work + 2 h of safety) |
| 21:07 | 18 h | Second report: lessons for the NEXT video, state of tonight's video |
| 22:53 | - | Tonight's video with its Chrome text must be in the chat by 23:00 so the user can schedule it before sleeping. If it cannot be finished safely, say so and skip the night: quality first |

## What to read
1. `python3 -m tools.analytics.pulse`: views and likes of every video, views at the same age (6/12/18/24/48/72 h), speed, RISING / slowing / STOPPED.
2. Compare the newest video with at least the 3 before it on the same channel, always at the same age. One video is noise; a direction needs 3.
3. **Studio data is the heart of the report** (user 2027-01-02): chose to watch %, retention curve, where viewers leave or rewatch, who they are (new / returning, age, countries). Claude Desktop on the user's
   computer reads it at 14:30 and 20:30 and leaves a Gmail draft `STUDIO RAPORU ...` (setup and prompt: `channels/studio_report_prompt.md`). Read the newest draft first; public numbers only fill gaps.
4. Map every drop and every flat or rising part of the retention curve to the scene and line on screen at that second (episode `tl.json`, Boxhead `family/plan.py`). Save the numbers in analytics/scoreboard.csv and the lesson in
   `analytics/lessons.md` (date, video, second, what was on screen, what we change). A lesson seen in 2 or more videos becomes a rule in the playbook.
5. No draft: say that the Studio data is missing and why it matters, give the public numbers, and offer the Chrome text. Do not guess the curve.

## Rules
- Lessons: at most 2 changes per new video, written down in the channel's README or playbook together with the number that caused them, so we can see what worked.
- Chose to watch < 50 % -> change the first second and the title. Good start but watched < 60 % -> shorter and faster. Both good -> keep the format, change only the story.
- Boxhead: the next office video goes out when the last one says STOPPED, or slows clearly (user 2027-01-02).
- Odd Door: One Dollar Rich continues; episodes about 1:30. "The Cleaner" stays paused.
- Made without asking: Boxhead office ideas (approved list). One Dollar Rich: send the scene plan in the 15:07 report; start once the user says yes.
- Never without the user's yes: uploading, publishing, replying to comments, changing a live video, Higgsfield credits.
- ElevenLabs: 10,330 characters left on 2027-01-02, resets 13 January; an episode uses about 1,300-2,000. Say so early if it will not last.
