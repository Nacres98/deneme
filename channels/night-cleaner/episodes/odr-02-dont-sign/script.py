"""One Dollar Rich, episode 2 "Don't Sign". Single source for voices, subtitles and timing (format: see episode 1).
Lessons of episode 1 (51 % watched on average): about 90 s, one straight line from the first frame (no flash-forward, no "hours earlier"),
title only 1.2 s, something new to see or learn every 10-12 s, the rule of the story explained by what it costs him."""
V = dict(eli="TX3LPaxmHKxFdv7VOQHJ", ruth="hpp4J3VqNfWAUOO0d1Us", grant="TxWZERZ5Hc6h9dGxVmXa", chase="UXrpoYalpW5MpGiFHq3z",
         vera="esy0r39YPLQjOczyOib8", gail="FGY2WhTYpPnrIDTdsKH5", hale="JBFqnCBsd6RMkjVDRZzb")
SCENES = [
 ("dock", .05, [("a1", "gail", "[bragging, loud] This yacht is NINE HUNDRED dollars! Nobody alive has that kind of money!", 0),
                ("a2", "eli", "[calm, a little smile] I've got two thousand.", 0),
                ("a3", "vera", "[sharp, cold] Sign that, and you're nine hundred THOUSAND in debt.", .35)], .25),
 ("title", 1.3, [], 0),
 ("pier", .1, [("b1", "eli", "[annoyed] You again? Everything's a thousand times cheaper! Why NOT buy a yacht?", 0),
               ("b2", "vera", "[low, serious] Because in twenty-nine days, the old prices come back. And so does every bill.", 0),
               ("b3", "vera", "[dry] One day in, and you already owe fifty-five thousand.", .2),
               ("b4", "eli", "[panicking] Fifty-five THOUSAND?! I bought ONE car!", 0),
               ("b5", "eli", "[worried] So I can't spend any of it?", 0),
               ("b6", "vera", "[low, serious] What you BUY, you owe. [softer] What you GIVE away is free.", .2)], .45),
 ("mom", .35, [("m1", "eli", "[gentle, worried] Mom, what are you hiding?", 0), ("m2", "ruth", "[too cheerful, quick] Nothing, honey! Just the house.", 0),
               ("m3", "eli", "[surprised] You're forty-eight dollars behind?", .3), ("m4", "ruth", "[voice breaking, ashamed] That's a whole year of my pay.", 0),
               ("m5", "eli", "[warm] Then here's fifty. It's a gift.", 0), ("m6", "ruth", "[crying happily] Honey, I could never pay you back!", .3),
               ("m7", "eli", "[smiling, tender] That's the whole point.", 0)], .6),
 ("crowd", .9, [("g1", "grant", "[sickly sweet, loud] Eli! My favorite tenant!", 0), ("g2", "chase", "[fast, pushing in, sweet] Sir! Remember when I offered you my chair?", 0),
                ("g3", "eli", "[baffled] Mom, who did you tell?", 0), ("g4", "ruth", "[guilty, small voice] Only my sister.", 0)], .5),
 ("street", 1.3, [("h1", "hale", "[smooth, calm, amused] You give money away. How sweet. I prefer to buy.", 0), ("h2", "eli", "[uneasy] Buy what?", 0),
                  ("h3", "hale", "[calm, proud] This street. Every house, except your mother's.", 0),
                  ("h4", "eli", "[shocked, tense] But on day thirty, that's MILLIONS in debt!", .2),
                  ("h5", "hale", "[amused] And who do you think sends the bill? [quiet, cold, threatening] On day thirty, everyone owes ME.", .25)], 2.3),
]
