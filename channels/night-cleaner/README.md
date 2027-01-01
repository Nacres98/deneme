# "Nobody Looks at the Cleaner": rich/poor mystery mini series (series 1 to make; user approved 2026-12-28)
Umbrella cinema channel (see ../../the-wrong-floor/README.md). 10 episodes, 50-55 s (user 2026-12-28: 35-40 s is too short; reach it with more story shots, never with slower talking), 3D cinema animation (tools/film3d), English.
Every episode: 0-7 s the strongest moment of THIS episode (cold open) -> channel logo door 2.5 s (`branding/logo_intro.mp4` + `.mp3`) -> told in order from the start -> new question -> "EPISODE N IS NEXT". Corner label "DAY n OF 10". Emotional voices, linked transitions, room sound and a quiet score (user, 2026-12-28).

## PAUSED (user 2027-01-02)
This series is on hold after episode 1: episodes 2-5 are finished but off the calendar (`hold` in `../schedule.json`), do not plan or make new ones until the user says so. The channel now runs only `series-one-dollar-rich/`.

## User decisions (2026-12-28, keep)
- Start with this series, one pilot first; if it works, continue episode by episode, then more series on the same channel (The Fake Poor Family, Table 9; The Wrong Floor has 3 finished episodes in reserve).
- 3D cinema animation, picture quality as high as possible, easy to watch and to understand.
- Every episode opens with its own critical event as the hook, then tells the whole episode from the start; episodes connect; scenes raise questions.
- Characters more adult and realistic than in The Wrong Floor.

## Episode 1 (about 55 s)
1. 0-5 hook: Victor pours coffee on the floor: "Clean it." Hale kneels beside Mia and whispers: "Don't react. You own this building." (whispered, because nobody may know: fixes the plot hole of saying it to Victor)
2. 3-20 "12 hours earlier": Mia's nightly coffee with old Artie, who she thinks is the night guard. Tonight he is not there.
3. 20-35 morning: the founder is dead. The portrait on the wall is Artie.
4. 35-48 back to the coffee scene; Hale takes Mia aside, tells her the rule. Victor never hears it.
5. 48-55 the envelope: "I was poisoned. Trust no one." Behind her the door handle turns.

## Pictures: Higgsfield (user suggestion 2026-12-28)
- Use the user's Higgsfield connector (https://mcp.higgsfield.ai/mcp) for characters and shots; NEVER go over the plan's credits: read the balance first, state the cost of a step before spending, stop at the limit the user gives.
- Order: 1) one reference sheet per character, 2) key frames as stills with those references, 3) animate only the shots that need it; slow camera moves on stills are done here for free.
- Third-party price seen in search (unverified): about 35 credits for a 5 s 720p clip on one model. Check real costs in the connector.
- Until it is connected nothing is generated; fallback is our own Blender engine.

## Story
Truth: Arthur Vale is alive. He staged his death after someone poisoned his tea. The culprit is not Victor (cruel, but innocent) but Celeste, the only one who is kind to Mia.
Second truth: Mia's late mother founded the company with Arthur and was pushed out by a forged signature. The 51 % is not a gift, it is owed.
Rule: she must find who did it within 10 days and tell nobody she is the heir, or the shares go to the family. She stays a cleaner because nobody looks at the cleaner.

Cast: Mia Torres (24, night cleaner), Victor Vale (45, son, acting CEO), Celeste Vale (40, daughter, warm), Mr. Hale (60, lawyer), Arthur "Artie" (70, she thinks he is the night guard).

1. The Will: the will names "the woman who cleans my office". Artie's face is on the founder's portrait. In the envelope: "I was poisoned. Trust no one."
2. The Cup: she washed the cup that night. The proof is gone, or is it. Someone has searched her locker.
3. Fifty-One Percent: the cup is stolen in the dark. Victor hunts the 51 % owner and sells in one week (day 10). Buyer: ROOM 40 (Arthur himself, a trap). Victor knows the name Torres. (done 2026-12-28, 38 s)
4. Fired: Victor cuts her badge and throws her out ("just like your mother"). Celeste gives her the job back ("I want you close"). The elevator takes her to floor 40 of a 39-floor building. (done 2026-12-28, 38 s)
5. Room 40: a hidden room on floor 40, two warm coffees, a wall of screens showing Mia. The uncut tape: a gloved hand poisons the cup, so it was not her fault. Boots come and go; under the empty cup a photo of her mother with Arthur. (DONE 2026-12-28, 52.8 s; upload sheet `shorts/05-room-40/`)
6. My Mother's Name: a 1998 photo: Arthur, and Mia's mother. The signature is forged.
7. The Wrong Suspect: Victor is caught with the poison bottle. He cries. He did not do it.
8. Dead Man: Artie sits in Room 40. "Took you long enough."
9. The Kind One: Celeste brings Mia tea. Same smell as that cup.
10. Sit Down: boardroom, the coffee spill of episode 1 again, but Mia has the head chair. Last image: a second will.
Works as a 5-episode version: 1, 2, 4, 8+9 merged, 10.

Evidence (search results 2026-12-28; pages themselves not opened, videos not watched): long rich/poor dramas reach millions (qVXG1XlPYcw 19.9 M, uxXNdXg-dKI 4.4 M), but those are long videos with actors, not animated Shorts. Digital i H1 2026 via search: romance 10.3 M streams, betrayal 8.4 M, revenge 7.2 M, billionaire 7th (5 M). Complaint no. 1 of viewers: plot logic (Animatic Media, small Reddit sample). YouTube "Shorts series" (seasons, episodes, "watch series" button): announced September 2026, eligibility unknown.
- Panel copies of episodes: re-encode with `-preset slow -crf 23 -maxrate 6500k` (about 20 MB, SSIM 0.985 against the master) so every channel fits the 245 MB panel budget; full masters stay in `episodes/<id>/out/`.
