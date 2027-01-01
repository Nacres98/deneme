"""One Dollar Rich, episode 1 "Keep the Change". Single source for voices, subtitles and timing.
Line: (key, who, delivery + text, smallest pause before it, needed by the action; 0 = the actors' own rhythm). Scene: (name, lead-in, lines, tail)."""
V = dict(eli="TX3LPaxmHKxFdv7VOQHJ", dev="bIHbv24MWmeRgasZH58o", ruth="hpp4J3VqNfWAUOO0d1Us", grant="TxWZERZ5Hc6h9dGxVmXa", chase="UXrpoYalpW5MpGiFHq3z",
         vera="esy0r39YPLQjOczyOib8", boss="qA5SHJ9UjGlW2QwXWR7w", tess="cgSgspJ2msm6clMCkdW9")
SCENES = [
 # the hook reuses h1 and h2 of the "deal" scene, where they are acted in context
 ("hook", 0.1, [("h1", "chase", "", 0),
                ("h2", "eli", "", 0)], 1.0),
 ("title", 2.3, [], 0),
 ("store", 1.1, [("s1", "eli", "[tired, friendly] How much is the sandwich, man?", 0), ("s2", "dev", "[bored] Six bucks.", 0),
                 ("s3", "eli", "[disappointed] Just the water, then. Rent's due tomorrow.", 0),
                 ("s4", "dev", "[bored] Water's five for a penny.", 2.3), ("s5", "eli", "[confused] A penny? Dude, all I've got is a dollar.", 0),
                 ("s6", "dev", "[shocked] A DOLLAR?! [panicking, fast] Bro, I can't break a DOLLAR! I make three dollars a MONTH!", 0),
                 ("s7", "eli", "[awkward] Then keep the change?", 0), ("s8", "dev", "[crying happily] You're an angel!", 0)], .5),
 ("hall", 1.3, [("g1", "grant", "[yelling through a door] Brooks! Rent! Two dollars and ten cents!", 0), ("g2", "eli", "[baffled] Two dollars?", .25),
                ("g3", "grant", "[annoyed, fast] Don't act shocked. You never held that kind of money in your life!", 0),
                ("g4", "eli", "[curious, playful] How much for a whole year?", 0), ("g5", "grant", "[laughing at him] A YEAR? Twenty-five twenty! Who carries that?", 0),
                ("g6", "eli", "[casual] Me.", .45), ("g7", "grant", "[stunned, small voice] Sir.", 1.1)], .8),
 ("street", 1.0, [("t1", "eli", "[amazed] Four hundred dollars for a HOUSE?", 0), ("t2", "eli", "[realizing, excited] Everything got a thousand times cheaper. [thrilled] Except my money!", 1.0)], .5),
 ("diner", .4, [("d1", "eli", "[happy, shouting to the room] Breakfast for everybody! On me!", 0), ("d2", "tess", "[shocked] Everybody?! Hon, that's thirty-one CENTS!", 0),
                ("d3", "eli", "[cheeky] Got it in coins.", 0)], 1.7),
 ("work", .4, [("w1", "boss", "[yelling] You're late, Brooks! You're lucky I pay you FOUR dollars a month!", 0), ("w2", "eli", "[thoughtful] What does this whole company cost?", 0),
               ("w3", "boss", "[mocking] More than you'll ever see!", 0), ("w4", "eli", "[smiling] Good. Then I quit. [playful] And I'll be back.", 0)], .7),
 ("mom", .9, [("m1", "eli", "[softly] Mom, why'd you cross out the meat?", 0), ("m2", "ruth", "[too cheerful, covering] I don't need it, honey.", 0),
              ("m3", "eli", "[quiet, hurt] You walked home again. Mom, it's pouring out there.", 0), ("m4", "ruth", "[gentle, smiling] Walking's good for me.", 0),
              ("m5", "eli", "[emotional, determined] Not anymore. I'm buying you a car.", 0), ("m6", "ruth", "[laughing warmly] With what money, sweetheart?", 0)], .8),
 ("deal", .7, [("c1", "chase", "[looking down on him, smug] Deliveries go around back.", 0), ("c2", "eli", "[calm] I'm here for the red one.", 0),
               ("h1", "chase", "[mocking, loud] This car is THIRTY dollars! You can't afford that!", 0), ("h2", "eli", "[calm, a little smile] Here's forty. [amused] Keep the change.", 0), ("c3", "chase", "[sneering] Those are FAKE!", .4),
               ("c4", "chase", "[stunned, quiet] They're real.", 1.9), ("c5", "chase", "[panicking, suddenly sweet, fast] Coffee, sir? Tea? My chair?", .5),
               ("c6", "eli", "[amused] Just the keys.", 0)], .9),
 ("vera", 1.2, [("v1", "vera", "[cool, amused] Nice car. [quietly] It used to cost thirty THOUSAND.", 0), ("v2", "eli", "[shocked, whispering] You remember the old prices?", .3),
                ("v3", "vera", "[low, serious] I remember what happens when the prices go BACK.", .2), ("v4", "eli", "[nervous, whispering] When?", 0),
                ("v5", "vera", "[whispering, cold] Thirty days. And then you owe the REAL price. For everything.", .2)], 2.4),
]
