# Episode 2: The Cup (41 s) - finished 2026-12-28; key frames in `frames/`
Label: DAY 1 OF 10 (night), then DAY 2 OF 10. Same look, voices, logo intro and edit code as episode 1.
Job of the episode: pay off "who is at the door", make Celeste likeable, turn the clue into Mia's own guilt, end on a new threat.

| # | s | Picture | Line |
|---|---|---|---|
| 1 | 0-6 HOOK | Close-up, night security screen glow on Mia's face; she watches herself on the footage washing a cup | HALE: The poison was in his cup. MIA (breaking): I washed that cup. |
| 2 | 6-8.5 | Logo door | |
| 3 | 8.5-13 | Closet, exact continuation: the handle turns, Mia hides the letter behind her back, the door opens: Celeste, cream coat, warm smile, a paper cup of tea | CELESTE: Oh! There you are. You must be exhausted. |
| 4 | 13-18 | Two-shot in the doorway. Celeste gives her the tea; her eyes drop for a moment to the hand behind Mia's back | CELESTE: He talked about you, you know. MIA: He did? |
| 5 | 18-21 | Celeste walks away down the corridor, back to camera; Mia looks at the letter: TRUST NO ONE. She puts the tea down, untouched | |
| 6 | 21-27 | Stairwell. Hale, low voice | HALE: It was in his drink. Find the cup. |
| 7 | 27-31 | Mia's face freezes. Match cut to the memory: warm lamp light, her hands wash two white mugs, foam runs away | MIA (whisper): Two sugars, like always. |
| 8 | 31-37 | Hook moment from the other side, in the security room: on the screen, small Mia at the sink. Hale turns to her slowly | HALE: On this tape, there is only you. |
| 9 | 37-41 | Mia runs down the locker corridor; the row of grey lockers, one door hangs open: hers | |
| 10 | 41-46 | Locker: clothes thrown out, her photo of her mother on the floor, glass cracked. On the shelf one clean white mug that is not hers | MIA: That's not mine. |
| 11 | 46-50 | Close on the mug: a note inside, same black pen: YOU MISSED A SPOT. | |
| 12 | 50-52 | Behind her the lights go out one by one. Black. EPISODE 3 IS NEXT | |

Clues planted: Celeste carries tea and notices the hidden hand (true culprit, episode 9); "You missed a spot" are Victor's words (false trail, episode 7); mother's photo (episode 6); the tape shows only Mia, so the tape was cut (episode 5).
Logic check: Mia does not tell Celeste anything (rule 1). Hale trusts Mia because Arthur did; he shows the tape to warn her that the police will see the same. The other cup she washed was her own, so she is alive.
Pinned question: Who left the cup: Victor or Celeste?

Cost estimate: 11 key frames 16.5 + 11 clips about 50 + 3-4 retakes about 12 = about 80 credits (balance 886 -> about 806). Logo intro is reused.

## As made (2026-12-28)
- Clips: `build/hf2/v01…v12.mp4` (grok_video_v15_lite, 720p), 49 s = 49 credits, no retakes. Shot 10: the mother in the photo talked along, so the photo was frozen locally (`build/hf2/freeze.py` -> v10f.mp4).
- Celeste's voice: ElevenLabs Bella (hpp4J3VqNfWAUOO0d1Us). Use the same voice in every episode.
- Added two short whispers without lips: "Trust no one." (shot 5) and Victor's "You missed a spot." from episode 1 as an echo over the note (shot 11).
- Edit: `cut.py`, `picture.py shots|final`, `sound.py 3.5`; output `build/ep02/`.
