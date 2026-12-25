# Cinema animation channel (umbrella, ex Runway Logic) and its first series "The Wrong Floor"
User decision 2026-12-25: the plane channel becomes a cinema-style animation channel. It hosts mini series of 5, 10, 15 or 20
episodes; the length depends on the topic and on how the first episodes perform. **The Wrong Floor is series 1.**
Runway Logic itself is not renamed or changed yet: name, avatar, banner and description need the user's OK first.
- Name proposal: **Odd Door Studios** (@OddDoorStudios answered 404 = looked free on 2026-12-25; YouTube only confirms it when it is
  claimed). Idea: every series is a new door. Other handles that looked free: @StrangeReelStudio, @NextFloorFilms, @ToBeContinuedToons.
- Rules for every series: 50-60 s, English, talking characters (ElevenLabs), episode N ends on the question that N+1 opens with,
  one new rule or reveal per episode, title + episode number in the first seconds, one playlist per series.
- Length decision: plan 10 episodes with an ending that also works at 5. After episode 3-4 look at retention and returning viewers:
  weak = finish at 5, solid = 10, strong = 15-20 (more floors).

## The Wrong Floor: story bible (planned 10 episodes)
The truth: the lift brings people the outside world has forgotten to a hotel between two floors. Guests who stay past midnight are
forgotten too, and lose their face piece by piece. Mr. Pickett was the lift operator in 1926. He got out, and forgot everything. The
hotel ordered the pizza to bring him back, because somebody has to work the lift for anyone else to leave.
1. Thirteen and a Half: Max presses a button that was not there. The hall is upside down, and they fall.
2. Hold On to the Floor: faceless guests, a book that writes their names, Pickett's portrait from 1926. "Welcome back."
3. Who Ordered the Pizza?: the box holds his old cap and the lift key. Midnight strikes. Max has no mouth.
4. Say Something, Max: mouths are kept in the hotel's lost and found; Max must steal his back without a word.
5. The Lady from 1931: Rose Adler, in the guest book above them, shares their surname. She has no face but knows Zoe's name.
   (Short version: she shows the way out, Pickett takes the lift, series ends here.)
6. Room Service: every room is the last day a guest remembers. Zoe opens the one with her own name.
7. The Operator: Pickett puts the cap on and remembers why he ran.
8. Nobody Knows Zoe: Max calls home. Mum has one child.
9. Going Up: the lift works, but only with somebody at the lever.
10. Mind the Gap: who stays. Last image: a new button in another building.
Seeds already planted: Rose Adler 1931 in the book (ep. 2), the clock at 11:58 (ep. 2), the empty OUT column, the key (ep. 3).

## Production
- Cast (`cast.py`): Max (teen, presses everything), Zoe (older sister, dry), Mr. Pickett (pizza man), the hotel voice.
  Voices are premade/own ElevenLabs voices with model eleven_v3 and audio tags; ids in each episode's `script.py`.
- Sets (`sets.py`): the lift and the hotel hall. `film.py`: shared crew for episode 2 onwards (cast, props, lights, camera, crowd, run).
  `portrait.py` renders Pickett's 1926 portrait into episode 2's build folder (rerun it if missing). Engine: `tools/film3d/`.
- Make an episode: `script.py` -> `python3 -m tools.film3d.vo <ep>` -> `edit.py` (shots, cues, score) -> `shots.py` (blocking, camera, light)
  -> `EP=<folder> ./stills.sh .5 01 02 ...` -> `shots.py all --part k/4 --pct 20 --samples 2 --step 4 --out anim` (motion draft, always look at
  it: bugs that only appear across shots do not show in single stills) -> `./render_queue.sh <0-3> 0 <folder>` for each core
  -> `python3 -m tools.film3d.cut <ep>` -> `python3 -m tools.film3d.listen <ep>`. Final frames take about 2.5-3 h an episode.
- Props must not hide hands: Pickett holds the box by its sides (user note, 2026-12-25).
- Topic references (numbers only, videos not watched): Return to Render "The Backrooms" shorts. We use our own building, never the Backrooms.
