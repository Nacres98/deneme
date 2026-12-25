# The Wrong Floor (pilot, not approved yet)
3D animated mystery mini series for Shorts (50-60 s, English, episode N ends where N+1 begins). User request 2026-12-25: talking
characters (ElevenLabs), film-like camera, score and transitions. Would replace Runway Logic if the user approves the pilot.
- Cast (`cast.py`): Max (teen, presses everything), Zoe (older sister, dry), Mr. Pickett (pizza for floor seven), the elevator voice.
  Voices are premade/own ElevenLabs voices with model eleven_v3 and audio tags; ids in each episode's `script.py`.
- Sets (`sets.py`): the lift and the upside-down hotel hall with faceless guests. Engine: `tools/film3d/` (actor, speech, vo, cut, listen).
- Make an episode: `script.py` -> `python3 -m tools.film3d.vo <ep>` -> `edit.py` (shots, cues, score) -> `shots.py` (blocking, camera, light)
  -> `./stills.sh .5 01 02 ...` -> `shots.py all --part k/4 --pct 20 --samples 2 --step 3 --out anim` (motion draft) -> full render
  `--pct 50 --samples 6` -> `python3 -m tools.film3d.cut <ep>` -> `python3 -m tools.film3d.listen <ep>`.
- Topic references (numbers only, videos not watched): Return to Render "The Backrooms" shorts. We use our own building, never the Backrooms.
