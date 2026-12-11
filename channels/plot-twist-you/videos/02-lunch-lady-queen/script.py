"""Story 02 source: writes edit.json next to this file. Edit the story here, then: python3 script.py
Original story (Plot Twist You). Characters: Kai (you), Ms. Pell (lunch lady), Ollie, Zara, Brick, Principal Hawthorne, Sir Edmund (envoy), Mom.
The kingdom of Valloria, its people and its food are made up.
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


COUNTER = {"kind": "counter", "x": 0.74, "y": 0.86, "s": 1.6, "w": 9, "front": True}
NOSEC = {"kind": "sign", "x": 0.5, "y": 0.14, "s": 1.4, "text": "NO SECONDS!"}
LINE = [COUNTER, NOSEC]


def lunch(chars, **kw):
    """The lunch line: Ms. Pell behind the counter on the right, kids on the left."""
    return S(kw.pop("text"), "cafeteria", chars, props=kw.pop("props", LINE), **kw)


# ---------------------------------------------------------------- hook
lunch([C("pell", 0.74, "angry", "cross")], text="What if the grumpiest lunch lady in your school had never smiled. Not once. Not ever?",
      caption=[["WHAT IF", "w"], ["THE GRUMPY LUNCH LADY", "y"]], cam=dict(zoom=1.1, x=0.7))
S("But every day, she secretly gave extra fries to just one kid. You.",
  "cafeteria", [C("kai", 0.3, "surprised", "hold", hold="tray"), C("pell", 0.74, "normal", "idle", face=-1)], props=LINE,
  caption=[["GAVE EXTRA FRIES", "w"], ["TO ONLY YOU?", "r"]])
S("And then one afternoon, you saw a long black limousine waiting for her behind the school.",
  "street", [C("kai", 0.2, "shock", "up", fx=["exclaim"])], props=[{"kind": "limo", "x": 0.62, "y": 0.9, "s": 2.6}], cam=dict(zoom=1.1, move="snap", at=0), at=["limousine"])
S("So stay until the very end, because the lunch lady is hiding a secret as big as a castle.",
  "schoolfront", [C("kai", 0.5, "determined", "hips")], fx=["sparkle"], cam=dict(zoom=1.1, move="pull"))
CARD("You're Kai. And at Maple Grove Middle, you are about to learn that nobody is only what they seem.",
     [["YOU'RE", "w"], ["KAI", "y"]], char="kai", expr="happy", pose="wave")

# ---------------------------------------------------------------- setup
lunch([C("pell", 0.74, "angry", "cross")], text="This is Ms. Pell. She has run the Maple Grove lunch line for eleven years.",
      title="THE LUNCH LINE · 12:00 PM")
lunch([C("kid1", 0.2, "scared", "hold", hold="tray"), C("pell", 0.74, "angry", "point", face=-1)],
      text="She has one rule, and it's painted on the wall in giant red letters. No seconds. Ever.",
      bubble={"who": 1, "text": "NO SECONDS.", "kind": "shout", "at": 0}, at=["rule"])
S("Kids call her the Iron Ladle. Ollie says she can hear a cookie being stolen from three tables away.",
  "cafeteria", [C("ollie", 0.35, "talk", "point", talk=True), C("kai", 0.66, "normal", face=-1)], bubble={"who": 0, "text": "THE IRON LADLE.", "at": 0})
S("\"She's a former secret agent,\" Ollie whispers. \"Nobody stands that still unless they've been trained.\"",
  "cafeteria", [C("ollie", 0.35, "smirk", "cross", talk=True), C("kai", 0.66, "normal", "facepalm", face=-1)], bubble={"who": 0, "text": "TRAINED.", "at": 0})
lunch([C("kai", 0.3, "happy", "hold", hold="tray"), C("pell", 0.74, "normal", "idle", face=-1)],
      text="But you do one small thing every single day. When she drops the mashed potatoes on your tray, you say, \"Thank you, Ms. Pell.\"",
      bubble={"who": 0, "text": "Thank you, Ms. Pell!", "at": 0}, at=["Thank"])
lunch([C("kai", 0.3, "happy", "hold", hold="tray"), C("pell", 0.74, "normal", "idle", face=-1)],
      text="She never answers. She just grunts. But you keep saying it anyway, because your mom says everybody deserves a thank you.",
      bubble={"who": 1, "text": "Hmph.", "at": 0})
S("Then one Tuesday, you notice something. After lunch, Ms. Pell eats alone, in the empty cafeteria, at the very last table.",
  "cafeteria", [C("pell", 0.6, "sad", "idle")], title="TUESDAY · 1:15 PM", fx=["gloom"], cam=dict(zoom=1.12, x=0.6))
S("Nobody sits with the Iron Ladle. Nobody ever has.",
  "cafeteria", [C("pell", 0.55, "sad", "idle", fx=["gloom"])], cam=dict(zoom=1.2, x=0.55, move="push"))
S("So that night, you draw her a card. A golden crown, because she runs the lunch line like a queen. And you write, \"Thanks for the food. Kai.\"",
  "bedroom", [C("kai", 0.5, "determined", "hold", hold="book")], tint="night", props=[{"kind": "crown", "x": 0.75, "y": 0.5, "s": 1.4}], fx=["sparkle"])
lunch([C("kai", 0.3, "shy", "point"), C("pell", 0.74, "surprised", "idle", face=-1)],
      text="The next day, you slide the card across the counter. Ms. Pell looks at the crown. And her face does something strange.",
      props=LINE + [{"kind": "crown", "x": 0.5, "y": 0.6, "s": 0.8}], cam=dict(zoom=1.15, x=0.6))
lunch([C("pell", 0.74, "shock", "idle")], text="For one second, the Iron Ladle looks like she might cry.",
      cam=dict(zoom=1.3, x=0.74, y=0.42, move="snap", at=0))
lunch([C("pell", 0.74, "angry", "cross")], text="Then she grunts, louder than ever, and points at the line. \"Next!\"",
      bubble={"who": 0, "text": "NEXT!", "kind": "shout", "at": 0})
S("But when you sit down, you look at your tray. And there they are. Extra fries. A whole mountain of extra fries.",
  "cafeteria", [C("kai", 0.5, "shock", "up", hold="tray")], fx=["sparkle"], caption=[["EXTRA FRIES", "y"]], at=["Extra"], cam=dict(zoom=1.15, move="snap", at=0))
S("Ollie gasps. \"Nobody has ever gotten seconds from the Iron Ladle. Kai. She's either adopting you, or poisoning you.\"",
  "cafeteria", [C("ollie", 0.35, "shock", "point", talk=True), C("kai", 0.66, "happy", "hold", hold="tray", face=-1)], bubble={"who": 0, "text": "...or POISONING you.", "at": 0})
S("You eat every single fry. You do not get poisoned. And it happens again the next day. And the next.",
  "cafeteria", [C("kai", 0.5, "happy", "hold", hold="tray")], title="DAY 2 · DAY 3 · DAY 4", fx=["hearts"])

# ---------------------------------------------------------------- the limousine
S("Then, on Thursday, you stay late for art club. When you leave, the parking lot is empty. Except for one thing.",
  "street", [C("kai", 0.2, "normal", "idle")], tint="sunset", title="THURSDAY · 5:40 PM")
S("A long, shiny, black limousine. With a tiny purple flag on the front.",
  "street", [C("kai", 0.15, "surprised")], tint="sunset", props=[{"kind": "limo", "x": 0.6, "y": 0.9, "s": 2.6}], cam=dict(zoom=1.15, x=0.6, move="push"), at=["limousine"])
S("A tall man in a fancy suit steps out. He has a silver mustache, white gloves, and the straightest back you have ever seen.",
  "street", [C("envoy", 0.62, "normal", "idle", face=-1)], tint="sunset", at=["mustache"], cam=dict(zoom=1.2, x=0.62))
S("And walking toward him, still in her apron and her paper hat... is Ms. Pell.",
  "street", [C("pell", 0.35, "worried", "idle", **{"from": 0.05}), C("envoy", 0.7, "normal", "idle", face=-1)], tint="sunset", at=["apron"])
S("You duck behind a trash can. Your heart is pounding.",
  "street", [C("kai", 0.15, "scared", "idle", scale=0.8, dy=0.02)], tint="sunset", fx=["gasp"], cam=dict(zoom=1.3, x=0.2))
S("The man bows. A deep, slow bow. And he says, \"Your Majesty. The kingdom needs you.\"",
  "street", [C("envoy", 0.62, "talk", "think", face=-1, talk=True), C("pell", 0.35, "sad", "idle")], tint="sunset",
  bubble={"who": 0, "text": "Your Majesty.", "at": 0}, at=["Majesty"], cam=dict(zoom=1.15))
S("Your. Majesty.",
  "street", [C("kai", 0.5, "shock", "up", fx=["exclaim"])], tint="sunset", caption=[["YOUR", "w"], ["MAJESTY?!", "y"]], cam=dict(zoom=1.25, move="snap", at=0))
S("Ms. Pell shakes her head. \"I told you, Edmund. That life is over. I make lunch now.\" And she walks away.",
  "street", [C("pell", 0.3, "angry", "cross", talk=True), C("envoy", 0.68, "sad", "idle", face=-1)], tint="sunset",
  bubble={"who": 0, "text": "I make lunch now.", "at": 0})
S("You run all the way home and burst into the kitchen. \"Mom! Is it possible for a lunch lady to be a queen?\"",
  "kitchen", [C("kai", 0.35, "shock", "up", talk=True), C("mom", 0.68, "surprised", "hold", hold="milk", face=-1)], bubble={"who": 0, "text": "Can a lunch lady be a QUEEN?", "at": 0})
S("Mom thinks about it. \"Sweetie, anybody can be anything.\" Then she feels your forehead to check if you have a fever.",
  "kitchen", [C("mom", 0.6, "smirk", "point", face=-1), C("kai", 0.35, "normal")], at=["forehead"])

# ---------------------------------------------------------------- the rumour
S("The next morning, you make a big mistake. You tell Ollie.",
  "hallway", [C("kai", 0.38, "talk", "point", talk=True), C("ollie", 0.66, "shock", face=-1, fx=["exclaim"])], title="FRIDAY · 7:55 AM")
S("Ollie makes a bigger mistake. He tells his lab partner, who tells her cousin, who tells Zara.",
  "hallway", [C("ollie", 0.25, "talk", talk=True), C("kid2", 0.5, "talk", talk=True, face=-1), C("zara", 0.78, "smirk", "hold", hold="phone", face=-1)], fx=["speed"])
S("And Zara knows what to do with a secret. By lunchtime, the whole school has seen her post.",
  "hallway", [C("zara", 0.5, "smirk", "hold", hold="phone")], fx=["sparkle"], caption=[["LUNCH LADY", "w"], ["= SPY??", "r"]])
S("Some kids think she's a spy. Some think she's a jewel thief. One sixth-grader is sure she's a vampire, because she never goes outside.",
  "hallway", [C("kid1", 0.2, "surprised"), C("kid3", 0.5, "scared"), C("kid2", 0.8, "shock", face=-1)], bubble={"who": 2, "text": "VAMPIRE!", "kind": "shout", "at": 0})
lunch([C("kid1", 0.15, "smirk", "point"), C("kid3", 0.32, "smirk"), C("pell", 0.74, "sad", "idle", face=-1)],
      text="At lunch, kids stare at Ms. Pell. They whisper. Someone hums spy music while she scoops the corn.",
      fx=["gloom"])
lunch([C("brick", 0.3, "smirk", "point", talk=True), C("pell", 0.74, "sad", "idle", face=-1)],
      text="Brick holds up his tray and shouts, \"Hey Agent Ladle! Is the corn bugged?\" Half the cafeteria laughs.",
      bubble={"who": 0, "text": "Is the corn BUGGED?", "kind": "shout", "at": 0})
lunch([C("pell", 0.74, "sad", "idle")], text="Ms. Pell doesn't grunt this time. She doesn't say anything at all. She just looks at the floor.",
      cam=dict(zoom=1.3, x=0.74, y=0.42))
lunch([C("kai", 0.3, "sad", "hold", hold="tray"), C("pell", 0.74, "sad", "idle", face=-1)],
      text="And when you get to the front of the line, there are no extra fries. She won't even look at you.",
      fx=["gloom"], at=["fries"])
S("Your stomach drops. She knows. She knows the secret got out because of you.",
  "cafeteria", [C("kai", 0.5, "cry", "idle", fx=["gloom"])], cam=dict(zoom=1.2, y=0.42))

# ---------------------------------------------------------------- the fundraiser problem
S("And as if things couldn't get worse, Principal Hawthorne calls an emergency assembly.",
  "gym", [C("principal", 0.5, "worried", "hips", talk=True)], title="FRIDAY · 2:00 PM")
S("\"Students, the gym roof is leaking. If we don't raise five thousand dollars at the Winter Fair next Saturday, the gym closes until spring.\"",
  "gym", [C("principal", 0.5, "sad", "idle", talk=True)], fx=["rain"], caption=[["$5,000", "y"], ["OR THE GYM CLOSES", "w"]])
S("No gym means no basketball, no dances, and no school talent show. The whole room groans.",
  "gym", [C("kid1", 0.2, "sad"), C("brick", 0.5, "shock"), C("kid2", 0.8, "sad", face=-1)], fx=["gloom"])
S("And then he says, \"Kai, you're in charge of the food stand.\"",
  "gym", [C("principal", 0.65, "happy", "point", face=-1, talk=True), C("kai", 0.3, "shock", "up", fx=["exclaim"])], at=["Kai"], cam=dict(zoom=1.12, move="snap", at=0))
S("You. The kid who once burned a bowl of cereal.",
  "kitchen", [C("kai", 0.5, "sad", "facepalm")], caption=[["BURNED", "w"], ["CEREAL", "r"]], cam=dict(zoom=1.1))

# ---------------------------------------------------------------- the secret
S("After school, you go back to the cafeteria to apologize. The lights are off. Ms. Pell is packing up her things.",
  "cafeteria", [C("pell", 0.65, "sad", "idle")], tint="sunset", title="FRIDAY · 4:10 PM")
S("Something falls out of her bag and rolls across the floor. A golden locket, with a tiny crown on it.",
  "cafeteria", [C("kai", 0.35, "surprised", look=0.5)], tint="sunset", props=[{"kind": "locket", "x": 0.58, "y": 0.86, "s": 3}], at=["locket"], cam=dict(zoom=1.25, x=0.5, y=0.6))
S("You pick it up. Inside is an old photo: a young woman in a crown, standing in front of a castle.",
  "cafeteria", [C("kai", 0.5, "shock", "hold", hold="locket")], tint="sunset", props=[{"kind": "crown", "x": 0.5, "y": 0.32, "s": 2}], fx=["sparkle"])
S("It's Ms. Pell. Forty years younger. And she's smiling.",
  "cafeteria", [C("kai", 0.4, "surprised", "hold", hold="locket"), C("pell", 0.72, "worried", "idle", face=-1)], tint="sunset", at=["smiling"])
S("\"I'm sorry,\" you say. \"I told my friend, and it spread everywhere. It's my fault.\"",
  "cafeteria", [C("kai", 0.38, "cry", "idle", talk=True), C("pell", 0.68, "sad", "idle", face=-1)], tint="sunset", bubble={"who": 0, "text": "It's my fault.", "at": 0})
S("Ms. Pell is quiet for a long time. Then she sits down at the very last table, and pats the seat next to her.",
  "cafeteria", [C("pell", 0.55, "normal", "sit")], tint="sunset", at=["pats"])
S("\"My real name,\" she says, \"is Margarethe. And a long time ago, I was the queen of a very small country called Valloria.\"",
  "night", [C("pell", 0.5, "normal", "idle", talk=True)], props=[{"kind": "crown", "x": 0.5, "y": 0.22, "s": 1.8}], fx=["sparkle"],
  caption=[["QUEEN OF", "w"], ["VALLORIA", "y"]])
S("\"It has one castle, two rivers, and nine hundred people. Most of them are farmers. And every one of them can cook.\"",
  "park", [C("pell", 0.5, "happy", "idle", talk=True)], fx=["sparkle"])
S("\"Being queen meant meetings. Speeches. Waving. So much waving. But the only place I was ever happy was the palace kitchen.\"",
  "kitchen", [C("pell", 0.5, "happy", "hold", hold="pot")], props=[{"kind": "pot", "x": 0.75, "y": 0.75, "s": 2.8}], at=["only"])
S("\"So one day, I gave the crown to my little sister. She loves waving. And I came here, to cook for people who are hungry.\"",
  "night", [C("pell", 0.5, "proud", "idle", talk=True)], props=[{"kind": "crown", "x": 0.25, "y": 0.4, "s": 1.2}])
S("\"Why didn't you tell anyone?\" you ask. She shrugs. \"Because then they would see a queen. I just wanted them to see the food.\"",
  "cafeteria", [C("kai", 0.35, "surprised", "idle", talk=True), C("pell", 0.65, "normal", "shrug", face=-1)], tint="sunset",
  bubble={"who": 1, "text": "I wanted them to see the food.", "at": 0})
S("\"And the extra fries?\" Ms. Pell almost smiles. \"In eleven years, you are the only child who said thank you. Every single day.\"",
  "cafeteria", [C("pell", 0.62, "shy", "idle", face=-1, talk=True), C("kai", 0.35, "shock", blush=True)], tint="sunset",
  bubble={"who": 0, "text": "Every single day.", "at": 0}, fx=["hearts"])
S("Then her face falls. \"But Edmund is right about one thing. Valloria's harvest festival is next Saturday. My sister is sick, and the people want their queen.\"",
  "cafeteria", [C("pell", 0.6, "worried", "idle", talk=True)], tint="sunset")
S("\"And I won't go,\" she says. \"I'm a lunch lady now. A lunch lady who everybody thinks is a spy.\"",
  "cafeteria", [C("pell", 0.6, "sad", "idle", fx=["gloom"])], tint="sunset", cam=dict(zoom=1.2, y=0.45))
S("Next Saturday. The same day as the Winter Fair. You get an idea. Possibly the best idea you have ever had.",
  "cafeteria", [C("kai", 0.45, "determined", "hips")], tint="sunset", fx=["sparkle"], caption=[["NEXT", "w"], ["SATURDAY", "y"]], at=["idea"])
S("\"Ms. Pell,\" you say. \"What if Valloria came to you?\"",
  "cafeteria", [C("kai", 0.38, "smirk", "point", talk=True), C("pell", 0.66, "surprised", face=-1, fx=["question"])], tint="sunset",
  bubble={"who": 0, "text": "What if Valloria came to YOU?", "at": 0})

# ---------------------------------------------------------------- the plan
S("The plan is simple. And completely ridiculous. Ms. Pell will cook her famous Valloria Sunshine Stew for the Winter Fair.",
  "kitchen", [C("pell", 0.6, "determined", "hold", hold="pot"), C("kai", 0.3, "happy", "up")], props=[{"kind": "pot", "x": 0.82, "y": 0.75, "s": 2.8}], title="THE PLAN")
S("All week, after school, you and Ollie chop carrots in the cafeteria kitchen. Ollie cries the whole time, but only because of the onions.",
  "kitchen", [C("ollie", 0.3, "cry", "hold", hold="book"), C("kai", 0.6, "happy", "idle", face=-1)], title="MONDAY TO FRIDAY", props=[{"kind": "pot", "x": 0.85, "y": 0.75, "s": 2.8}])
S("Ms. Pell teaches you three royal rules of cooking. Rule one: taste everything. Rule two: never rush the soup.",
  "kitchen", [C("pell", 0.62, "talk", "point", face=-1, talk=True), C("kai", 0.32, "happy", "hold", hold="milk")], bubble={"who": 0, "text": "Never rush the soup.", "at": 0})
S("\"And rule three?\" you ask. She taps her nose. \"You'll find out.\"",
  "kitchen", [C("pell", 0.6, "smirk", "idle", face=-1, talk=True), C("kai", 0.35, "surprised", fx=["question"])])
S("And every day, she grunts a little less. On Wednesday, she laughs at one of Ollie's jokes. Ollie talks about it for two days.",
  "kitchen", [C("pell", 0.62, "happy", "idle", face=-1), C("ollie", 0.32, "proud", "up", fx=["sparkle"])], fx=["confetti"])
S("But on Thursday night, you send one secret email. To an address on the back of the locket. Valloria Palace.",
  "bedroom", [C("kai", 0.5, "determined", "hold", hold="laptop")], tint="night", fx=["sparkle"], at=["email"])

# ---------------------------------------------------------------- the fair
S("Saturday. The Winter Fair. The gym is packed with parents, kids, teachers, and buckets catching drips from the roof.",
  "gym", [C("kid1", 0.15, "happy"), C("mom", 0.35, "happy"), C("kid2", 0.6, "happy"), C("dad", 0.85, "happy", face=-1)], title="SATURDAY · WINTER FAIR", fx=["confetti"])
S("Brick's dunk tank makes forty dollars. Zara's face painting makes sixty. The giant thermometer on the wall barely moves.",
  "gym", [C("brick", 0.3, "worried"), C("zara", 0.7, "worried", face=-1)], props=[{"kind": "sign", "x": 0.5, "y": 0.22, "s": 1.6, "text": "$100 / $5,000", "fg": (230, 70, 80)}], at=["thermometer"])
S("And your food stand? Empty. Nobody wants stew from the spy lunch lady.",
  "gym", [C("kai", 0.4, "sad", "idle"), C("pell", 0.68, "sad", "idle", face=-1)], props=[{"kind": "pot", "x": 0.55, "y": 0.86, "s": 2.8}], fx=["gloom"])
S("Ms. Pell takes off her apron. \"It was a lovely idea, Kai. But I think I should go.\"",
  "gym", [C("pell", 0.6, "sad", "idle", talk=True, face=-1), C("kai", 0.35, "cry")], bubble={"who": 0, "text": "I should go.", "at": 0})
S("And that's when the gym doors swing open.",
  "gym", [C("kai", 0.5, "shock", "up", fx=["exclaim"])], fx=["gasp"], cam=dict(zoom=1.2, move="snap", at=0), at=["doors"])
S("In walks Sir Edmund, in his fanciest suit. Behind him, a trumpet player. And behind her, twenty people from Valloria, holding baskets of bread and purple flags.",
  "gym", [C("envoy", 0.4, "proud", "idle"), C("kid1", 0.65, "happy", "up"), C("kid3", 0.85, "happy", "up")], fx=["confetti", "sparkle"], at=["Edmund", "trumpet"])
S("Sir Edmund clears his throat, and says loud enough for the whole gym to hear...",
  "gym", [C("envoy", 0.5, "talk", "idle", talk=True)], cam=dict(zoom=1.25, y=0.42))
S("\"Presenting Her Royal Highness, Queen Margarethe of Valloria. Former queen. Current lunch lady. Best cook in two countries.\"",
  "gym", [C("envoy", 0.35, "proud", "point", talk=True), C("pell", 0.68, "shock", "idle", face=-1)], bubble={"who": 0, "text": "Queen Margarethe of Valloria!", "kind": "shout", "at": 0})
S("The gym goes completely silent. Two hundred people turn and stare at Ms. Pell. The thing she was afraid of most.",
  "gym", [C("pell", 0.5, "scared", "idle")], fx=["spot"], cam=dict(zoom=1.3, y=0.42, move="push"))
S("And then you climb on a chair, and you say the only thing you can think of.",
  "gym", [C("kai", 0.5, "determined", "up", dy=-0.05)], cam=dict(zoom=1.15))
S("\"She's not a spy! She's a queen who chose to make our lunch! And her stew is amazing! Five dollars a bowl!\"",
  "gym", [C("kai", 0.5, "determined", "up", talk=True, dy=-0.05)], bubble={"who": 0, "text": "FIVE DOLLARS A BOWL!", "kind": "shout", "at": 0}, fx=["speed"])
S("For one terrible second, nobody moves. Then Brick walks up, puts five dollars on the table, and mumbles, \"One stew. Please. Your Majesty.\"",
  "gym", [C("brick", 0.35, "shy", "idle", talk=True), C("pell", 0.66, "surprised", "idle", face=-1)], props=[{"kind": "pot", "x": 0.52, "y": 0.86, "s": 2.8}],
  bubble={"who": 0, "text": "...Please. Your Majesty.", "at": 0})
S("He takes one bite. His eyes go wide. \"Oh my gosh. This is the best thing I have ever eaten.\"",
  "gym", [C("brick", 0.5, "shock", "up", fx=["sparkle"])], cam=dict(zoom=1.2, move="snap", at=0), bubble={"who": 0, "text": "BEST. THING. EVER.", "kind": "shout", "at": 0})
S("And the line explodes. Parents. Teachers. Principal Hawthorne buys three bowls and hides one in his desk.",
  "gym", [C("kid1", 0.15, "happy", "hold", hold="tray"), C("principal", 0.38, "happy", "hold", hold="tray"), C("kid2", 0.6, "happy"), C("pell", 0.85, "happy", "idle", face=-1)],
  fx=["confetti"], at=["explodes"])
S("The people from Valloria sing old harvest songs while they hand out bread. Zara films everything, and this time, her post says something different.",
  "gym", [C("zara", 0.5, "happy", "hold", hold="phone")], fx=["sparkle", "confetti"], caption=[["OUR LUNCH LADY", "w"], ["IS A QUEEN!", "y"]])
S("By the end of the night, the giant thermometer doesn't just reach five thousand dollars. It goes past it.",
  "gym", [C("kai", 0.3, "happy", "up"), C("ollie", 0.7, "happy", "up", face=-1)], props=[{"kind": "sign", "x": 0.5, "y": 0.22, "s": 1.6, "text": "$6,240 / $5,000", "fg": (40, 160, 90)}],
  fx=["confetti"], at=["thermometer"])
S("Six thousand two hundred and forty dollars. The gym is saved. The roof gets fixed. And the talent show is back on.",
  "gym", [C("kai", 0.5, "proud", "up")], caption=[["$6,240", "y"], ["GYM SAVED!", "w"]], fx=["confetti", "sparkle"])

# ---------------------------------------------------------------- ending
S("When the gym is almost empty, Ms. Pell finds you stacking chairs. And for the first time in eleven years, she smiles.",
  "gym", [C("pell", 0.62, "happy", "idle", face=-1), C("kai", 0.35, "surprised")], tint="sunset", fx=["sparkle"], at=["first"])
S("\"Kneel,\" she says. You kneel. She takes her silver ladle, taps you on one shoulder, then the other.",
  "gym", [C("pell", 0.62, "proud", "point", face=-1, talk=True), C("kai", 0.38, "shy", "idle", dy=0.06, scale=0.85)], tint="sunset", bubble={"who": 0, "text": "Kneel.", "at": 0})
S("\"By the power of Valloria, I name you Kai, Royal Taste Tester. For life.\"",
  "gym", [C("pell", 0.62, "proud", "point", face=-1, talk=True), C("kai", 0.38, "happy", "idle", dy=0.06, scale=0.85)], tint="sunset",
  caption=[["ROYAL", "y"], ["TASTE TESTER", "w"]], fx=["sparkle"])
S("\"Wait,\" you say. \"You never told me rule three.\" Ms. Pell puts her paper hat back on.",
  "gym", [C("kai", 0.35, "surprised", "idle", talk=True), C("pell", 0.65, "smirk", "idle", face=-1)], tint="sunset")
S("\"Rule three: the most important ingredient is the person you're cooking for.\"",
  "night", [C("pell", 0.5, "happy", "idle", talk=True)], fx=["hearts"], bubble={"who": 0, "text": "The person you're cooking for.", "at": 0})
lunch([C("kai", 0.3, "happy", "hold", hold="tray"), C("pell", 0.74, "happy", "idle", face=-1)],
      text="On Monday, there's a new sign in the cafeteria. The old one said, \"No seconds.\" The new one says...",
      props=[COUNTER], title="MONDAY · 12:00 PM")
lunch([C("kai", 0.3, "happy", "up"), C("pell", 0.74, "happy", "idle", face=-1)], text="\"Seconds for anyone who says thank you.\"",
      props=[COUNTER, {"kind": "sign", "x": 0.5, "y": 0.14, "s": 1.0, "text": "SECONDS FOR ANYONE WHO SAYS THANK YOU", "fg": (40, 150, 90)}], fx=["confetti"])
S("And from then on, the Maple Grove lunch line is the most polite place in the whole state. Brick says thank you four times. Just to be safe.",
  "cafeteria", [C("brick", 0.35, "happy", "hold", hold="tray", talk=True), C("ollie", 0.65, "happy", "hold", hold="tray", face=-1)], bubble={"who": 0, "text": "Thank you! Thank you!", "at": 0})
S("But that night, there's one more surprise. A letter on your pillow, sealed with purple wax and a tiny crown.",
  "bedroom", [C("kai", 0.5, "surprised", "hold", hold="letter")], tint="night", props=[{"kind": "crown", "x": 0.72, "y": 0.42, "s": 1.0}], fx=["sparkle"], at=["letter"])
S("\"The Kingdom of Valloria invites its Royal Taste Tester to the summer harvest festival. Bring an appetite. And bring Ollie. Ms. Pell says he chops a good carrot.\"",
  "bedroom", [C("kai", 0.5, "shock", "up", hold="letter", fx=["exclaim"])], tint="night", caption=[["YOU'RE INVITED", "y"], ["TO A KINGDOM", "w"]])
S("So, would YOU have kept the lunch lady's secret? Or would you have told everyone? Tell me in the comments.",
  "schoolfront", [C("kai", 0.38, "happy", "wave"), C("pell", 0.62, "happy", "wave", face=-1)], tint="sunset", fx=["sparkle"],
  caption=[["WOULD YOU", "w"], ["KEEP HER SECRET?", "y"]])
CARD("And subscribe, so you don't miss what happens when Kai and Ollie visit a real castle.",
     [["PLOT TWIST", "y"], ["YOU", "w"], ["SUBSCRIBE", "r"]], char="kai", expr="happy", pose="wave")

SPEC = {
    "title": "What If the Lunch Lady Was Secretly a Queen?",
    "theme": "story", "brand": "PLOT TWIST YOU", "brand_mark": False, "callouts": False, "width": 1920, "height": 1080, "fps": 30,
    "voice_draft": {"engine": "kokoro", "voice": "af_heart", "speed": 1.0},
    "music": {"on": True, "db": -26}, "pad": 0.25, "subtitles": True, "ambient": False, "max_still": 5.0,
    "mascot": {"on": False}, "callouts_numeric": False, "callout_skip": [],
    "sub_fix": {"ali": "Ollie", "alis": "Ollie", "olly": "Ollie", "pel": "Pell", "pells": "Pell's", "margaret": "Margarethe", "margareta": "Margarethe",
                "valorya": "Valloria", "valoria": "Valloria", "valhalla": "Valloria", "edmond": "Edmund", "pal": "Pell", "falloria": "Valloria", "margareth": "Margarethe", "margaretha": "Margarethe",
                "valorias": "Valloria's", "faux dough": "photo"},
    "scenes": SCENES,
    "thumbnail": {"variants": [
        {"layout": "story", "set": "cafeteria", "words": [["THE LUNCH", "w"], ["LADY IS", "w"], ["A QUEEN?!", "y"]], "side": "left",
         "chars": [{"who": "pell", "x": 0.72, "expr": "smirk", "face": -1, "glow": "y", "h": 1.0}, {"who": "kai", "x": 0.92, "expr": "shock", "face": -1, "h": 0.6, "base": 1.3}],
         "badge": "SECRET QUEEN", "badge_col": "y", "badge_xy": (0.72, 0.1)},
        {"layout": "story", "set": "street", "tint": "sunset", "words": [["WHY IS A", "w"], ["LIMO WAITING", "y"], ["FOR HER?", "w"]], "side": "left",
         "chars": [{"who": "pell", "x": 0.74, "expr": "worried", "face": -1, "h": 1.0}], "fx": ["sparkle"]},
        {"layout": "story", "set": "cafeteria", "words": [["SHE ONLY", "w"], ["GIVES ME", "w"], ["EXTRA FRIES", "y"]], "side": "left",
         "chars": [{"who": "kai", "x": 0.72, "expr": "shock", "hold": "tray", "face": -1, "glow": "c", "h": 1.0}]},
    ]},
}
for s in SCENES:
    s["visual"].setdefault("zoom", 1.0)  # the shot does its own camera
    s["visual"]["style"] = "box"
for v in SPEC["thumbnail"]["variants"]:
    v["style"] = "box"
if __name__ == "__main__":
    out = Path(__file__).with_name("edit.json")
    out.write_text(json.dumps(SPEC, indent=1, ensure_ascii=False))
    words = sum(len(s["text"].split()) for s in SCENES)
    print(f"{len(SCENES)} scenes, {words} words, ~{words / 150:.1f} min, {sum(len(s['text']) for s in SCENES)} chars")
