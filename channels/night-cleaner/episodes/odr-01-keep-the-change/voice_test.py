import base64, json, sys, time, subprocess, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
STORE=[("eli","[tired, quiet] Hey, man... [sniffs] how much is the sandwich?"),("dev","[bored, mumbling] Six bucks."),("eli","[exhales] Six... [half laugh] okay. Nah. Just the water, then. Rent's due tomorrow."),
("dev","[flat, not even looking up] Water's, uh... five for a penny."),("eli","[confused laugh] Wait, what? A penny? Dude, all I've got is a dollar."),("dev","[gasps] A DOLLAR?! [panicking] Bro... bro, I can't break a DOLLAR! [voice cracking] I make three dollars a MONTH!"),
("eli","[awkward] Uh... [nervous chuckle] keep the change?"),("dev","[choking up, crying happily] Oh my god... you're an angel.")]
MOM=[("eli","[softly] Mom? ...Why'd you cross out the meat?"),("ruth","[too cheerful, covering] Oh! Oh, honey, I don't need it. I'm... I'm never that hungry anyway."),("eli","[quiet, hurt] You walked home again. Mom... it's pouring out there."),
("ruth","[gentle little laugh] Walking's good for me."),("eli","[swallows, voice shaking slightly] Yeah, well... not anymore. I'm buying you a car."),("ruth","[laughs warmly] Oh, sweetheart. [softly] With what money?")]
CAST=dict(A=dict(eli="TX3LPaxmHKxFdv7VOQHJ",dev="bIHbv24MWmeRgasZH58o",ruth="hpp4J3VqNfWAUOO0d1Us"),
 B=dict(eli="iP95p4xoKVk53GoZ742B",dev="mrQhZWGbb2k9qWJb5qeA",ruth="vFLqXa8bgbofGarf6fZh"))
def go(j):
    n,sc,c,st=j
    b={"inputs":[{"text":t,"voice_id":CAST[c][w]} for w,t in sc],"model_id":"eleven_v3","settings":{"stability":st},"seed":11}
    q=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128",json.dumps(b).encode(),{"xi-api-key":"x","Content-Type":"application/json"})
    for i in range(6):
        try: r=json.loads(urllib.request.urlopen(q,timeout=170).read()); break
        except urllib.error.HTTPError as e:
            m=e.read()[:400]
            if e.code!=429: return print(n,c,e.code,m)
            time.sleep(4+2*i)
    f=f"{n}_{c}"; open(f+".mp3","wb").write(base64.b64decode(r["audio_base64"])); json.dump({k:v for k,v in r.items() if k!="audio_base64"},open(f+".json","w"))
    print(f,[(s["dialogue_input_index"],round(s["start_time_seconds"],2),round(s["end_time_seconds"],2)) for s in r["voice_segments"]])
with ThreadPoolExecutor(2) as p: list(p.map(go,[("store",STORE,"A",0.0),("mom",MOM,"A",0.0),("store",STORE,"B",0.0),("mom",MOM,"B",0.0)]))
