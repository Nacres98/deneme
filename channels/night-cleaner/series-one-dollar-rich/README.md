# "One Dollar Rich" (working title): serial cartoon, format agreed 2027-01-01; drawings approved; episode 1 made, waiting for the user to watch it
User 2027-01-01: wants the premise that already works (prices change overnight, he is suddenly rich) because it is easy to continue. English, flat 2D cartoon drawn by our own code (no Higgsfield credits).
The broad premise is shared: @sinematikstudios (research note) and an iQiyi drama, "Everything Is Cheap, Except My Money" (https://www.iqiyi.com/a_ebkyrl7bh1.html, listing read through search only). Therefore own rule, cast, cause, mystery, scenes, lines and look. Never theirs (accident, bank withdrawal, 1,000 TL, mansion, watch shop scenes in their form).

## Format (user agreed 2027-01-01)
- Length about 1:30 (user 2027-01-02; episode 1 was 2:16), always under 3:00: YouTube counts vertical videos up to 3 minutes as Shorts (https://support.google.com/youtube/answer/15424877). Over 1 minute, any active copyright claim blocks the Short worldwide: no catalogue songs, only Audio Library music if any.
- Every 5 episodes also become one 12-14 minute long video: keep scenes usable for wide framing.
- Opening: 0-5 s the strongest moment of the episode, cut at its peak -> about 2 s logo door with series name, episode number and title (voice or sound keeps running) -> "12 hours earlier" and the episode from the start.
- A new number or a new shock every 20-25 s. If most viewers leave in the first minute of episode 1, episode 2 becomes 75-90 s.
- Drawing kit: `tools/toon/kit.js` (cast, hands, faces), samples: `node tools/toon/stills.js <outdir>`.

## Price rule (never break it: wrong prices are the main complaint in the reference's comments)
Every price is divided by 1,000. Old balances stay. Smallest coin is 1 cent = $10 of the old world; cheaper things are sold in bundles.
Rent $2,100 -> $2.10. Car $30,000 -> $30. House $400,000 -> $400. Sandwich $6 -> two for a penny. Salaries fall too: $4,000 a month -> $4.
Eli has $2,140, so he feels like a man with 2.14 million: rich, but it can run out. Show the balance at the end of every episode and keep a ledger here.

## Cast
Eli Brooks (29, delivery driver), Ruth (his mother), Mr. Grant (landlord), Chase (car salesman), the woman in the red coat (remembers the old prices).

## Long question
Someone else remembers. The prices change back on day 30, and then every debt comes back at the old size. So: who does he help before that?

## Episode 1 "Keep the Change" (about 2:40)
Hook at the dealership -> title -> store at night -> midnight, water for $1 -> landlord, a year of rent -> breakfast for the whole diner -> boss ("three dollars a month"), he quits -> mother crosses meat off her list -> dealership in full -> woman in the red coat.
DONE 2027-01-01, 2:16 (third version, new voices): `episodes/odr-01-keep-the-change/` (script.py, voice.py, timeline.py, ep.js, render.js, sound.py, youtube_upload.md). Everyone else's pay and savings shrank with the prices; only Eli's and Vera's did not.
Ledger: 2,140.00 - 1.00 - 25.20 - 0.31 - 40.00 = 2,073.49. Day 1 ends with "29 days left".
Open for episode 2+: he told the boss he will be back to buy the company; his mother gets the car; Vera: everything bought is owed at the real price on day 30.

## Episode 2 "Don't Sign" (1:26, made 2027-01-02): `episodes/odr-02-dont-sign/`
User 2027-01-02: episodes are about 1:30 from now on (episode 1 was watched 1:09 of 2:16 = 51 %); percentage watched comes first.
Lessons applied: no flash-forward, one straight line from the first frame; title card 1.3 s; new picture or fact every 10-12 s; the premise said in one sentence for new viewers.
Yacht for $900 -> Vera stops his pen -> the bill of day 1 ($55,520) -> rule: what you BUY you owe, what you GIVE is free -> mother's loan, a gift of $50 -> everybody at the door -> Mr. Hale has bought the whole street except her house: "On day thirty, everyone owes ME."
Ledger: 2,073.49 - 50.00 = 2,023.49. Debt on day 30: $55,520. Ends with "28 days left".
New cast: Gail (yacht seller), Mr. Hale (remembers the old prices, buys everything).
Open for episode 3+: why everyone will owe Hale; he wants the one house he could not buy; Vera has not said what happened "last time".

## Voices and sound (user 2027-01-01)
- First version REJECTED: "like talking into a microphone, no warmth, no emotion, flat reading, not fluent". Cause: one isolated request per line plus heavy processing. Never again.
- Chosen: cast A; car salesman Chase = "Brock" (UXrpoYalpW5MpGiFHq3z, user picked sample 3), the other voices approved. Every SCENE is one ElevenLabs dialogue request (`voice.py`, `/v1/text-to-dialogue/with-timestamps`, eleven_v3, stability 0) and is split into lines afterwards. Voices from the shared library work by id without using a slot (all 10 are full). Cast in `script.py`.
- No filler sounds (uh, um, oh, long sighs): the user finds them boring. Emotion comes from the delivery tag, the sentence is said straight. Pauses inside a line are cut to 0.17 s (0.26 s in slow scenes).
- Keep effects between the lines: steps, doors, money, crowd, room sound per place. No hiss: low-pass every raised effect.
- Mix: fixed gain and a gentle compressor only; whispers stay softer and shouts louder.
- Transcribe key words before rendering ("change back" was heard as "change big" and had to be redone).
