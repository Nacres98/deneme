"""Story 01 source: writes edit.json next to this file. Edit the story here, then: python3 script.py
Original story (Plot Twist You). Characters: Kai (you), Mira, Ollie, Brick, Zara, Mom, Principal Hawthorne.
"""
import json
from pathlib import Path

SCENES = []


def C(who, x, expr="normal", pose="idle", **kw):
    d = dict(who=who, x=x, expr=expr, pose=pose); d.update(kw); return d


def S(text, set_, chars=(), **kw):
    v = dict(type="shot", set=set_, chars=list(chars)); v.update(kw)
    SCENES.append(dict(id=f"s{len(SCENES) + 1:02d}", text=text, visual=v))


def CARD(text, lines, **kw):
    v = dict(type="card", lines=lines); v.update(kw)
    SCENES.append(dict(id=f"s{len(SCENES) + 1:02d}", text=text, visual=v))


# ---------------------------------------------------------------- hook
S("What if the quietest girl in your class never said a single word?",
  "classroom", [C("mira", 0.5, "shy", look=-0.6)], caption=[["WHAT IF", "w"], ["THE QUIET GIRL", "y"]], cam=dict(zoom=1.08))
S("But online... she was the most famous gamer in the whole world?",
  "bedroom", [C("mira", 0.42, "determined", "hold", hold="controller")], tint="night", fx=["sparkle"],
  caption=[["WAS SECRETLY", "w"], ["A GAMING LEGEND?", "r"]])
S("And you were the only person who found out.",
  "library", [C("kai", 0.35, "shock", "up", fx=["exclaim"]), C("mira", 0.68, "scared", face=-1)], cam=dict(zoom=1.12, move="snap", at=0, x=0.5), at=["only"])
S("So stay until the very end, because one tiny secret is about to turn your whole school upside down.",
  "schoolfront", [C("kai", 0.5, "determined", "hips")], fx=["sparkle"], cam=dict(zoom=1.1, move="pull"))
CARD("You're Kai. And you are, without a doubt, the worst gamer at Maple Grove Middle.",
     [["YOU'RE", "w"], ["KAI", "y"]], char="kai", expr="happy", pose="wave")

# ---------------------------------------------------------------- setup
S("Every day after school, you play Sky Rush. Every day, you lose.",
  "bedroom", [C("kai", 0.55, "determined", "hold", hold="controller")], title="EVERY. SINGLE. DAY.", at=["lose"],
  bubble={"who": 0, "text": "GAME OVER?! AGAIN?!", "kind": "shout", "at": 0})
S("Your hero is a player called Ghostmoth. The number one Sky Rush player on Earth.",
  "bedroom", [C("kai", 0.3, "love", "hold", hold="phone", fx=["hearts"])], props=[{"kind": "bigscreen", "x": 0.68, "y": 0.42, "s": 1.2}],
  bubble={"text": "GHOSTMOTH · RANK #1", "kind": "say", "at": 0, "size": 42}, at=["Ghostmoth"])
S("Nobody knows Ghostmoth's real name. Nobody has ever seen their face. Ten million fans, and zero photos.",
  "night", [C("kid1", 0.2, "surprised"), C("kid2", 0.5, "love"), C("kid3", 0.8, "surprised", face=-1)], fx=["sparkle"])
S("At school, you sit in front of Mira. Long black hair. Giant white headphones. Always.",
  "classroom", [C("kai", 0.35, "normal", look=0.8), C("mira", 0.7, "normal", face=-1, look=0.5)], title="ROOM 12", cam=dict(zoom=1.12, x=0.65))
S("In three years, you have heard Mira say exactly zero words.",
  "classroom", [C("mira", 0.5, "shy")], caption=[["WORDS SPOKEN:", "w"], ["0", "y"]])
S("Your best friend Ollie has a theory. \"She's a spy,\" he whispers. \"Those headphones are for secret missions.\"",
  "hallway", [C("ollie", 0.35, "talk", "point", talk=True), C("kai", 0.68, "normal", face=-1)], bubble={"who": 0, "text": "She's a SPY.", "at": 0})
S("\"Ollie, she's twelve.\" \"Exactly,\" he says. \"Nobody suspects a twelve-year-old.\"",
  "hallway", [C("ollie", 0.35, "smirk", "cross"), C("kai", 0.68, "normal", "facepalm", face=-1)], bubble={"who": 0, "text": "Exactly.", "at": 0})

# ---------------------------------------------------------------- the announcement
S("Then on Monday, Principal Hawthorne makes an announcement that changes everything.",
  "classroom", [C("principal", 0.5, "talk", "hips", talk=True)], title="MONDAY · 8:02 AM", fx=["speed"])
S("\"For the first time ever, Maple Grove will host a Sky Rush tournament! The winners play on the big screen. In front of the whole school!\"",
  "gym", [C("principal", 0.5, "proud", "up", talk=True)], fx=["confetti"], bubble={"who": 0, "text": "SKY RUSH TOURNAMENT!", "kind": "shout", "at": 0}, at=["tournament"])
S("The gym explodes. Everybody cheers. Except you. You feel sick.",
  "gym", [C("kai", 0.5, "worried")], fx=["crowd"], at=["Except"], cam=dict(zoom=1.15, y=0.4))
S("Because it's a team tournament. Two players per team. And nobody wants the worst gamer at Maple Grove.",
  "hallway", [C("kid1", 0.2, "smirk", face=1), C("kai", 0.5, "sad", fx=["gloom"]), C("kid2", 0.8, "smirk", face=-1)])
S("Especially not Brick. Brick is the school's best player, and he never lets you forget it.",
  "hallway", [C("brick", 0.62, "smirk", "cross"), C("kai", 0.3, "worried")], at=["Brick"], cam=dict(zoom=1.12, x=0.6))
S("\"Hey Kai! I saw your score last night. My grandma plays better than that. And she plays with her elbows.\"",
  "hallway", [C("brick", 0.62, "talk", "point", talk=True, face=-1), C("kai", 0.3, "sad")], bubble={"who": 0, "text": "My grandma plays better!", "at": 0})
S("Zara, who knows every secret in school before it even happens, laughs so hard she drops her phone.",
  "hallway", [C("zara", 0.5, "happy", "hold", hold="phone")], fx=["sparkle"])

# ---------------------------------------------------------------- the discovery
S("At lunch, you hide in the library. It's the only place nobody laughs at you.",
  "library", [C("kai", 0.4, "sad", "hold", hold="tray")], title="LUNCH · LIBRARY", cam=dict(zoom=1.08))
S("But today, someone else is there. In the back corner. Mira.",
  "library", [C("mira", 0.7, "determined", "hold", hold="laptop")], at=["Mira"], cam=dict(zoom=1.18, x=0.65, move="push"))
S("She's playing Sky Rush on a laptop. Her fingers are moving so fast they look blurry.",
  "library", [C("mira", 0.6, "determined", "hold", hold="laptop")], fx=["speed"], cam=dict(zoom=1.25, x=0.6, y=0.55))
S("You lean in. Just a little. And you see the name in the corner of her screen.",
  "library", [C("kai", 0.35, "surprised", look=1.0), C("mira", 0.62, "determined", "hold", hold="laptop", face=-1)], cam=dict(zoom=1.15))
S("Ghostmoth.",
  "library", [C("kai", 0.5, "shock", "up")], caption=[["GHOSTMOTH", "y"]], fx=["gasp"], cam=dict(zoom=1.2, move="snap", at=0), at=["Ghostmoth"])
S("You gasp so loudly the librarian shushes you from three rooms away.",
  "library", [C("kai", 0.4, "shock", "up"), C("mira", 0.65, "scared", face=-1, fx=["exclaim"])], cam=dict(zoom=1.1, shake=1, shake_at=0), at=["gasp"])
S("Mira slams the laptop shut. She looks at you. And for the first time ever... she speaks.",
  "library", [C("mira", 0.55, "scared")], cam=dict(zoom=1.25, y=0.42), at=["slams", "speaks"])
S("\"Please. Don't tell anyone.\"",
  "library", [C("mira", 0.55, "worried", talk=True)], bubble={"who": 0, "text": "Please. Don't tell anyone.", "at": 0}, cam=dict(zoom=1.3, y=0.4, move="still"))
S("Her voice is tiny. Like she hasn't used it in a while.",
  "library", [C("mira", 0.6, "shy", look=-0.7), C("kai", 0.3, "surprised")])
S("\"You're... Ghostmoth? THE Ghostmoth?\" She nods. \"If people find out, everyone will stare. I can't do stares.\"",
  "library", [C("kai", 0.35, "surprised", "point", talk=True), C("mira", 0.65, "worried", face=-1)], bubble={"who": 1, "text": "I can't do stares.", "at": 0}, at=["stare"])
S("You think about it. This is the biggest secret in the history of Maple Grove. Zara would trade her whole phone for it.",
  "library", [C("kai", 0.5, "think", "think")], fx=["sparkle"], bubble={"who": 0, "text": "Biggest. Secret. Ever.", "kind": "think", "at": 0})
S("And then you hold out your pinky. \"I promise.\"",
  "library", [C("kai", 0.38, "determined", "point"), C("mira", 0.62, "surprised", face=-1)], bubble={"who": 0, "text": "I promise.", "at": 0}, at=["promise"])
S("Mira stares at your pinky like it's a strange bug. Then, very slowly, she hooks it with hers.",
  "library", [C("kai", 0.42, "happy", "point"), C("mira", 0.58, "shy", "point", face=-1, blush=True)], cam=dict(zoom=1.3, y=0.55), at=["hooks"])
S("And then she says the second thing you have ever heard her say.",
  "library", [C("mira", 0.6, "smirk")], cam=dict(zoom=1.15))
S("\"You hold your controller wrong.\"",
  "library", [C("mira", 0.6, "smirk", talk=True), C("kai", 0.3, "shock", fx=["question"])], bubble={"who": 0, "text": "You hold your controller wrong.", "at": 0})

# ---------------------------------------------------------------- training
S("So that's how it starts. Every lunch, in the library, the world's best gamer secretly trains the world's worst one.",
  "library", [C("kai", 0.38, "determined", "hold", hold="controller"), C("mira", 0.64, "normal", "point", face=-1)], title="DAY 1", at=["trains"])
S("Day one: you lose forty times. Mira doesn't say anything. She just writes notes on a tiny pink notebook.",
  "library", [C("kai", 0.38, "cry", "hold", hold="controller"), C("mira", 0.64, "normal", "hold", hold="book", face=-1)], title="DAY 1 · 40 LOSSES")
S("Day five: you lose only twenty times. Mira nods once. Ollie says a nod from her is like a parade from anyone else.",
  "library", [C("kai", 0.35, "happy", "hold", hold="controller"), C("mira", 0.6, "smirk", face=-1), C("ollie", 0.85, "happy", "up", face=-1)], title="DAY 5 · 20 LOSSES")
S("Oh, right. Ollie found out on day two. He climbed in through the library window, because \"spies use windows.\"",
  "library", [C("ollie", 0.5, "proud", "up", fx=["sparkle"])], title="DAY 2", cam=dict(zoom=1.15))
S("Day ten. You play Brick's little brother online. And you win.",
  "bedroom", [C("kai", 0.5, "shock", "up", hold="controller")], title="DAY 10", fx=["confetti"], at=["win"], cam=dict(zoom=1.1, move="snap", at=0))
S("You scream so loudly your mom runs in with a frying pan.",
  "bedroom", [C("kai", 0.35, "happy", "up"), C("mom", 0.7, "shock", "hips", face=-1, fx=["exclaim"])], at=["mom"])
S("And something else happens too. Mira starts talking. Not a lot. But to you.",
  "library", [C("mira", 0.6, "happy", talk=True), C("kai", 0.35, "love", blush=True)], fx=["hearts"])
S("She tells you she started playing when her family moved four times in two years. New schools are scary. But in Sky Rush, the sky is the same everywhere.",
  "night", [C("mira", 0.5, "shy", look=0.5)], fx=["sparkle"])
S("You tell her you're scared of being laughed at. She says, \"Me too.\" And it's the nicest thing anyone's ever said to you.",
  "park", [C("kai", 0.38, "shy", blush=True), C("mira", 0.62, "shy", face=-1, blush=True)], tint="sunset")

# ---------------------------------------------------------------- the problem
S("Then, one week before the tournament, Zara posts something.",
  "hallway", [C("zara", 0.5, "smirk", "hold", hold="phone")], title="ONE WEEK LEFT", cam=dict(zoom=1.12))
S("A blurry photo of you and Mira in the library. With a caption: \"Kai and the silent girl. Secret LOVE?\"",
  "hallway", [C("zara", 0.25, "smirk", "hold", hold="phone"), C("kid1", 0.55, "surprised"), C("kid2", 0.82, "love", face=-1)],
  bubble={"text": "Kai + silent girl = LOVE?", "kind": "shout", "at": 0}, at=["caption"])
S("By lunchtime, the whole school is staring at Mira. Exactly what she was afraid of.",
  "cafeteria", [C("mira", 0.5, "scared")], fx=["crowd"], cam=dict(zoom=1.15, y=0.4))
S("Mira puts her headphones back on. Turns them all the way up. And she stops coming to the library.",
  "library", [C("kai", 0.5, "sad", fx=["gloom"])], tint="night")
S("Day one without her, you lose forty times again. It turns out the controller felt lighter when she was there.",
  "bedroom", [C("kai", 0.5, "cry", "hold", hold="controller")], tint="night", fx=["rain"])
S("Then Brick walks up to your locker with the worst news of all.",
  "hallway", [C("brick", 0.62, "smirk", "cross", face=-1), C("kai", 0.3, "worried")])
S("\"Guess what, loser. Ghostmoth is my cousin. And she's coming to watch ME win the final.\"",
  "hallway", [C("brick", 0.62, "talk", "point", talk=True, face=-1), C("kai", 0.3, "shock")], bubble={"who": 0, "text": "Ghostmoth is my COUSIN.", "at": 0}, at=["cousin"])
S("You almost laugh. Brick's cousin is not Ghostmoth. Ghostmoth is sitting in Room 12, behind you, with headphones on.",
  "classroom", [C("kai", 0.35, "smirk"), C("mira", 0.7, "sad", face=-1)], cam=dict(zoom=1.12, x=0.6))
S("But you promised. So you say nothing.",
  "hallway", [C("kai", 0.5, "determined")], cam=dict(zoom=1.2, y=0.42))

# ---------------------------------------------------------------- the tournament
S("Tournament day. The gym is packed. Two hundred kids. A giant screen. Principal Hawthorne in a sparkly tie.",
  "arena", [C("principal", 0.5, "proud", "up")], fx=["crowd", "confetti"], title="TOURNAMENT DAY", at=["packed"])
S("And you have a problem. Ollie's mom said no gaming until his math grade goes up. So you have no partner.",
  "arena", [C("kai", 0.4, "worried"), C("ollie", 0.7, "cry", face=-1)], fx=["crowd"])
S("\"Kai has no teammate!\" Brick shouts. \"Even the teams don't want him!\" The whole gym laughs.",
  "arena", [C("brick", 0.62, "happy", "point", face=-1, talk=True), C("kai", 0.3, "sad", fx=["gloom"])], fx=["crowd"],
  bubble={"who": 0, "text": "Even the teams don't want him!", "at": 0})
S("Principal Hawthorne sighs. \"Does anyone want to join Kai's team?\"",
  "arena", [C("principal", 0.5, "worried", talk=True)], fx=["crowd"], bubble={"who": 0, "text": "Anyone?", "at": 0})
S("Silence. Somebody coughs. A chair squeaks.",
  "arena", [C("kai", 0.5, "sad")], fx=["crowd", "gloom"], cam=dict(zoom=1.2, y=0.45, move="push"))
S("And then, in the very back row... a hand goes up.",
  "arena", [C("mira", 0.5, "determined", "wave")], fx=["crowd", "spot"], at=["hand"], cam=dict(zoom=1.15, move="snap", at=0))
S("It's Mira.",
  "arena", [C("mira", 0.5, "determined", "wave")], caption=[["IT'S", "w"], ["MIRA", "y"]], fx=["spot"])
S("The whole gym turns around. Two hundred kids. All staring. Exactly what she was afraid of.",
  "arena", [C("mira", 0.5, "scared")], fx=["crowd", "gasp"], cam=dict(zoom=1.2, y=0.45))
S("Her hands are shaking. But she walks down the stairs anyway. One step. Then another. All the way to the stage.",
  "arena", [C("mira", 0.6, "determined", **{"from": 0.15}), C("kai", 0.8, "surprised", face=-1)], fx=["crowd"])
S("She sits down next to you. She takes off her headphones. And she whispers, \"You hold it right now.\"",
  "arena", [C("kai", 0.38, "love", "hold", hold="controller", blush=True), C("mira", 0.62, "smirk", "hold", hold="controller", face=-1)],
  bubble={"who": 1, "text": "You hold it right now.", "at": 0}, at=["whispers"])

# ---------------------------------------------------------------- the final
S("The final starts. You and the silent girl, against Brick and his best friend.",
  "arena", [C("kai", 0.2, "determined", "hold", hold="controller"), C("mira", 0.36, "determined", "hold", hold="controller"),
            C("brick", 0.66, "smirk", "hold", hold="controller", face=-1), C("kid3", 0.82, "smirk", "hold", hold="controller", face=-1)], title="FINAL · ROUND 1")
S("For the first two minutes, Brick wins every fight. The crowd is chanting his name. \"BRICK! BRICK! BRICK!\"",
  "arena", [C("brick", 0.5, "happy", "up")], fx=["crowd", "confetti"], bubble={"who": 0, "text": "BRICK! BRICK!", "kind": "shout", "at": 0})
S("Then Mira leans over and says one word. \"Now.\"",
  "arena", [C("mira", 0.55, "determined", talk=True)], bubble={"who": 0, "text": "Now.", "at": 0}, cam=dict(zoom=1.3, y=0.42, move="still"))
S("And her ship does something nobody in the gym has ever seen in real life. A perfect spiral, straight up into the clouds.",
  "arena", [C("mira", 0.5, "determined", "hold", hold="controller")], fx=["speed", "sparkle"], cam=dict(zoom=1.15, move="push"))
S("The Moth Spiral. Ghostmoth's famous move. The one you've watched a thousand times.",
  "arena", [C("kai", 0.5, "shock", "up")], caption=[["THE MOTH", "y"], ["SPIRAL", "y"]], fx=["gasp"])
S("Brick drops his controller. \"No way. That's... that's impossible. Only one person can do that.\"",
  "arena", [C("brick", 0.5, "shock", "up", fx=["exclaim"])], cam=dict(zoom=1.15, shake=1, shake_at=0), bubble={"who": 0, "text": "Only ONE person can do that.", "at": 0})
S("Zara's phone is recording. Her mouth is wide open. For the first time in her life, she is too surprised to post.",
  "arena", [C("zara", 0.5, "shock", "hold", hold="phone")], fx=["crowd"])
S("Now it's your turn. Mira traps Brick in the corner, and gives you the last shot. The winning shot.",
  "arena", [C("kai", 0.4, "determined", "hold", hold="controller"), C("mira", 0.62, "smirk", face=-1)], cam=dict(zoom=1.2))
S("Forty losses on day one. A hundred hours in the library. It all comes down to this.",
  "arena", [C("kai", 0.5, "determined", "hold", hold="controller")], fx=["spot"], cam=dict(zoom=1.3, y=0.45, move="push"))
S("You press the button. And you win.",
  "arena", [C("kai", 0.4, "happy", "up"), C("mira", 0.62, "happy", "up", face=-1)], fx=["confetti", "crowd"], at=["win"], cam=dict(zoom=1.15, move="snap", at=0))
S("The gym goes absolutely bananas. Kids are jumping on the bleachers. Principal Hawthorne's sparkly tie flies into the air.",
  "arena", [C("principal", 0.5, "happy", "up")], fx=["confetti", "crowd"])

# ---------------------------------------------------------------- the reveal
S("Then the gym goes quiet. Because everyone wants to know the same thing.",
  "arena", [C("mira", 0.5, "shy")], fx=["crowd"], cam=dict(zoom=1.2, y=0.42))
S("Zara holds out her phone like a microphone. \"Mira. Are you... Ghostmoth?\"",
  "arena", [C("zara", 0.35, "surprised", "point", hold="phone", talk=True), C("mira", 0.65, "worried", face=-1)], bubble={"who": 0, "text": "Are you... Ghostmoth?", "at": 0})
S("Mira looks at the crowd. Then she looks at you. You don't say a word. You promised.",
  "arena", [C("mira", 0.62, "worried", face=-1, look=-0.8), C("kai", 0.35, "determined")])
S("And then Mira smiles. A real smile. And she says, into the phone, loud enough for everyone to hear...",
  "arena", [C("mira", 0.5, "happy")], cam=dict(zoom=1.3, y=0.42))
S("\"Yeah. But Kai made the winning shot.\"",
  "arena", [C("mira", 0.62, "proud", "point", face=-1, talk=True), C("kai", 0.35, "shock", blush=True)], fx=["confetti"], bubble={"who": 0, "text": "But Kai made the winning shot.", "at": 0})
S("Two hundred kids start chanting a new name. And for the first time ever, it's yours.",
  "arena", [C("kai", 0.5, "happy", "up")], fx=["crowd", "confetti", "sparkle"], bubble={"text": "KAI! KAI! KAI!", "kind": "shout", "at": 0})
S("Brick walks over. You get ready for the worst. Instead he mumbles, \"Can you guys teach me the spiral?\"",
  "arena", [C("brick", 0.62, "shy", face=-1), C("kai", 0.38, "surprised")], bubble={"who": 0, "text": "...Teach me the spiral?", "at": 0})
S("Mira thinks about it. \"Hold your controller right first.\" Brick looks down. He's holding it upside down.",
  "arena", [C("mira", 0.38, "smirk", talk=True), C("brick", 0.66, "shock", "hold", hold="controller", face=-1)])

# ---------------------------------------------------------------- ending
S("That night, you get a message. From Ghostmoth. To you.",
  "bedroom", [C("kai", 0.5, "surprised", "hold", hold="phone")], tint="night", fx=["sparkle"], at=["Ghostmoth"])
S("It's a voice message. You press play. And you hear yourself. Your own voice, from the library, on the very first day.",
  "bedroom", [C("kai", 0.5, "shy", "hold", hold="phone")], tint="night")
S("\"I promise.\"",
  "night", [C("kai", 0.5, "love", blush=True)], bubble={"text": "I promise.", "at": 0}, fx=["hearts"])
S("Under it, Mira wrote: \"I saved it. Best thing anyone ever said to me. Practice tomorrow? Bring two chocolate milks.\" And next to it... one tiny heart.",
  "bedroom", [C("kai", 0.5, "love", "up", fx=["hearts"])], tint="night", fx=["hearts"], props=[{"kind": "milk", "x": 0.25, "y": 0.82}, {"kind": "milk", "x": 0.3, "y": 0.82}])
S("So, would YOU have kept Mira's secret? Yes or no? Tell me in the comments.",
  "schoolfront", [C("kai", 0.38, "happy", "wave"), C("mira", 0.62, "happy", "wave", face=-1)], tint="sunset", fx=["sparkle"],
  caption=[["WOULD YOU", "w"], ["KEEP THE SECRET?", "y"]])
CARD("And subscribe, so you don't miss what happens when Mira's headphones go missing.",
     [["PLOT TWIST", "y"], ["YOU", "w"], ["SUBSCRIBE", "r"]], char="mira", expr="smirk", pose="wave")

SPEC = {
    "title": "What If the Quiet Girl Was Secretly a Gaming Legend?",
    "theme": "story", "brand": "PLOT TWIST YOU", "brand_mark": False, "callouts": False, "width": 1920, "height": 1080, "fps": 30,
    "voice_draft": {"engine": "kokoro", "voice": "af_heart", "speed": 1.0},
    "music": {"on": True, "db": -26}, "pad": 0.25, "subtitles": True, "ambient": False, "max_still": 5.0,
    "mascot": {"on": False}, "callouts_numeric": False, "callout_skip": [], "sub_fix": {"ru ghost moth": "are you... Ghostmoth", "ghost moths": "Ghostmoth", "ghost moth": "Ghostmoth", "meyer a": "Mira's", "myra": "Mira", "myras": "Mira", "mayra": "Mira", "ali": "Ollie", "alis": "Ollie", "syes": "sighs"},
    "scenes": SCENES,
    "thumbnail": {"variants": [
        {"layout": "story", "set": "arena", "words": [["SHE'S", "w"], ["SECRETLY", "y"], ["#1", "r"]], "side": "left",
         "chars": [{"who": "mira", "x": 0.73, "expr": "smirk", "hold": "controller", "face": -1, "glow": "y", "h": 1.0},
                   {"who": "kai", "x": 0.2, "expr": "shock", "h": 0.62, "base": 1.3}]},
        {"layout": "story", "set": "classroom", "words": [["THE QUIET", "w"], ["GIRL", "w"], ["IS A LEGEND", "y"]], "side": "left",
         "chars": [{"who": "mira", "x": 0.74, "expr": "shy", "face": -1, "glow": "c", "h": 1.0, "blush": True}],
         "badge": "WORLD RANK #1", "badge_col": "y", "badge_xy": (0.74, 0.1)},
        {"layout": "story", "set": "library", "tint": "night", "words": [["NOBODY", "w"], ["KNOWS", "w"], ["HER SECRET", "y"]], "side": "left",
         "chars": [{"who": "mira", "x": 0.7, "expr": "worried", "hold": "phone", "face": -1, "h": 0.95},
                   {"who": "kai", "x": 0.9, "expr": "surprised", "face": -1, "h": 0.8, "base": 1.25}], "fx": ["sparkle"]},
    ]},
}
for s in SCENES:
    s["visual"].setdefault("zoom", 1.0)  # the shot does its own camera
if __name__ == "__main__":
    out = Path(__file__).with_name("edit.json")
    out.write_text(json.dumps(SPEC, indent=1, ensure_ascii=False))
    words = sum(len(s["text"].split()) for s in SCENES)
    print(f"{len(SCENES)} scenes, {words} words, ~{words / 150:.1f} min, {sum(len(s['text']) for s in SCENES)} chars")
