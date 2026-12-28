# Episode 5: Room 40 (50-55 s) - scene plan 2026-12-28, approved and produced (52.8 s, 66 credits for clips)
Label: DAY 4 OF 10. Same look, voices, logo and edit code as episode 4. Length rule (user, 2026-12-28): 50-55 s.
Job of the episode: answer "who is on the 40th floor" with a bigger mystery, free Mia from her guilt of episode 2 (she did not poison him), end on her mother.

| # | s | Picture | Line |
|---|---|---|---|
| 1 | 0-6 HOOK | Dark room, a wall of old screens; every screen shows Mia: mopping, crying, in the rain. The middle one is live: her own back, now | MIA: That's me. (she raises her hand, the screen does too) Someone is watching me. |
| 2 | 6-8.5 | Logo door | |
| 3 | 8.5-13 | Exact continuation: the elevator doors are open. A dusty corridor, one door at the end, warm light under it | MIA: This floor doesn't exist. |
| 4 | 13-17 | She pushes the door open: a small warm room, lamp, armchair, desk, two steaming cups of coffee | |
| 5 | 17-21 | Close: her hand at a cup, two sugar cubes on the saucer | MIA: Still warm. (whisper) Two sugars... |
| 6 | 21-25 | Hook moment from the other side: the screens flicker on behind her, she turns, their light on her face | |
| 7 | 25-29 | One screen: the night of the murder. Mia comes closer | MIA: Hale's tape was cut. |
| 8 | 29-33 | Full screen: a black-gloved hand tips a small bottle into the white cup. No face | |
| 9 | 33-37 | Close on Mia, tears, relief and horror together | MIA: It wasn't me. Artie, it wasn't me. |
| 10 | 37-40 | DING. All screens go black. She looks to the door: somebody is coming up | |
| 11 | 40-43 | She hides under the desk, hand over her mouth | |
| 12 | 43-47 | From under the desk: two old boots walk in slowly, stop right in front of her. Above, a cup is lifted | |
| 13 | 47-50 | Silence. She comes out: nobody. The second cup is empty | MIA: Hello? |
| 14 | 50-54 | Under the empty cup an old photo: her mother, young, next to Arthur Vale. Black. EPISODE 6 IS NEXT | MIA: Mom? |

Clues planted: two sugars and guard boots (Arthur is alive, episode 8); the same black glove as in episode 3 (Celeste, episode 9); the photo (episode 6).
Logic check: Hale's tape in episode 2 showed only Mia, because the killer cut it; Arthur has the full recording. He switches the screens off, so Mia still has no proof in her hands. She sees only the boots, never his face. She stays quiet because a killer may be standing there.
Pinned question: Whose boots were those?

Cost estimate: 13 key frames 19.5 + fixes up to 4.5 = at most 24; clips about 60 + retakes up to 10 = at most 70; balance about 676.5 -> about 582.

Production notes: `python3 picture.py shots <names>`, then `final`; `python3 sound.py 3.5`. `repair.py` (run inside `build/hf5`) removes a strange figure from the doorway in shot 10 and keeps the photo in shot 14 a still print, both without credits.
Shot 3 trap: when the legs come into the picture, name the full clothes (long teal trousers, flat white sneakers), otherwise the model draws a skirt and heels. Shot 6 is cut before her legs show for the same reason.
