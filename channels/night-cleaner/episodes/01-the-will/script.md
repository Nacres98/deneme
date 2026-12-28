# Episode 1: The Will (about 55 s)
Corner label: DAY 1 OF 10. Small one-line captions. No background music in the file; soft effects only.

| # | s | Picture | Line |
|---|---|---|---|
| 1 | 0-2 | Low angle: coffee pours onto white marble, Victor's shoes, Mia on her knees | VICTOR: Clean it. |
| 2 | 2-5 | Hale kneels to pick up a paper, face close to Mia's ear; her eyes widen | HALE (whisper): Don't react. You own this building. |
| 3 | 5-7 | Night skyline, office tower, one lit floor. Text: 12 HOURS EARLIER | |
| 4 | 7-12 | Mia pours two coffees at a guard desk. Flash of last night: old Artie laughing, same two cups | MIA: Artie? Two sugars, like always. |
| 5 | 12-16 | Empty chair, his cap on the desk, steam from the second cup | MIA: ...Artie? |
| 6 | 16-20 | Morning, staff gather in black in the lobby | NEWS VOICE: Billionaire Arthur Vale was found dead last night. |
| 7 | 20-26 | A black cloth slides off the big portrait. It is Artie. Mia drops her cup | MIA: That's not a billionaire. That's my friend. |
| 8 | 26-31 | Boardroom, coffee on the floor again, now from Mia's side; Hale's whisper; Victor walks out over the wet floor | VICTOR: You missed a spot. |
| 9 | 31-43 | Stairwell, Hale and Mia, folder with the will | HALE: He left you fifty-one percent. Two rules. Tell no one. And find out who killed him. MIA: Killed him? HALE: You have ten days. |
| 10 | 43-46 | Hale hands over a sealed envelope and leaves | MIA: Why me? HALE: Nobody looks at the cleaner. |
| 11 | 46-52 | Supply closet, one bulb; she opens the envelope, close on the handwriting: I WAS POISONED. TRUST NO ONE. | |
| 12 | 52-55 | Behind her the door handle turns. Cut to black on the click | |

Open question for episode 2: who is at the door, and which cup was it?

## Look
Stylised cinematic 3D animated film, adult proportions, real skin, hair and cloth detail, shallow depth of field, warm lamp light for Mia and Artie, cold blue-grey light for the Vales. Original faces: no resemblance to a real person or an existing film character.
## Characters
- **Mia Torres**, 24: warm brown skin, dark curly hair in a loose bun, tired bright brown eyes, teal cleaning uniform, yellow gloves in her pocket, small silver locket (her mother's, pays off in episode 6).
- **Artie / Arthur Vale**, 70: white short beard, round glasses, navy guard jacket, kind eyes. In the portrait: same face, charcoal suit.
- **Victor Vale**, 45: slicked dark hair with grey temples, sharp jaw, charcoal three-piece suit, gold watch.
- **Mr. Hale**, 60: thin, bald on top, grey side hair, long dark coat, brown leather folder.
- **Celeste Vale**, 40 (seen once in shot 6, comforting Mia): chestnut bob, cream coat, soft smile.

## As made (2026-12-28, 50 s)
Time labels are now: TWO NIGHTS EARLIER (3-4), THE NEXT NIGHT (5), THE NEXT MORNING (6-7), then DAY 1 OF 10. Shot 3 plays reversed (windows go dark until one floor glows). Shot 7: no falling cup. Ends on TO BE CONTINUED.
Method that worked: Grok 1.5 Lite, start_image = key frame, the spoken line written in the prompt; its own speech is turned into our voice with ElevenLabs speech-to-speech, so the lips stay in sync.
Voices: Mia = Jessica, Hale = Bill, Victor = Adam, news = Matilda. Keep them for the whole series. `clips/`, `audio/` and `edit.py` (reads the copies in build/hf; names in `clips/` differ: 01_a = v_grok, 05 = v05f, 06 = v06b) rebuild it.
Clip jobs: 2 76a2b6c1, 3 b3bd8e1e, 4 1da44172, 5 46cdd49c (breath cloud removed locally), 6 38a40939 (first take 84cad1ad: cloth opened), 7 3be4cb4e, 8 fa5c77a4, 9 97859db0, 10 588ff908, 11 84ba8d34, 12 713b4b67.

## Second cut (2026-12-28, 57 s, current version)
User notes on the first cut: open on "He left you 51 %", then the channel logo and a transition, then the episode from zero; transitions, emotion and sound were too weak.
Order: hook in the stairwell (new clip) -> logo door, through the light -> tower -> desk -> empty chair -> hall -> portrait -> Mia close-up (new clip) -> coffee pour -> whisper -> "You missed a spot" -> stairwell -> envelope -> letter -> door -> black, "EPISODE 2 IS NEXT". The 51 % line is not repeated later; shot 9 starts at "Two rules".
Transitions: light, push into the lit window, Artie fades from his chair, push into the black cloth, vertical whip on the coffee, dips to black, push into the envelope.
Voices: ElevenLabs eleven_v3 with emotion tags (same voices); the picture is retimed phrase by phrase to follow the voice (`cut.py`, `picture.py`). Sound: `sound.py`, stereo, one room reverb per place, ambience, foley, score cues ducked under speech; it also writes a mix without music.
Rebuild: `python3 picture.py shots`, `python3 picture.py final`, `python3 sound.py 3.4`, then mux. The scripts read build/hf (copies are in clips/, audio/v2/ and branding/logo_intro.*).
Jobs: hook frame a71c113b, clip c7ef1e3d; close-up frame 635bcd5f, clip 90a3ba5a; logo d1adc05c. `edit.py` is the first cut.

## Third cut (2026-12-28, 52.5 s, current version)
User: the look, transitions and sounds are great, the talking was a little slow. Phrases are now up to 22 % faster (`UP`, `CAP`, `GAP` at the top of the timing code in `cut.py`), pauses inside a dialogue 20 % shorter, lips follow. "Artie?" uses take l05_1 at its own speed (clearest name). No credits spent.
For the next episodes: ask for a brisk delivery in the voice takes, and keep the acting pauses short.
