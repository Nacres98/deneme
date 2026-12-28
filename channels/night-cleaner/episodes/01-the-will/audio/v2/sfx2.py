import subprocess,json,concurrent.futures as cf,sys
C=', high quality film sound design, clean recording, no hiss, no voices'
S=dict(
amb_city=('Quiet city at night from high up, faint distant traffic rumble and one far siren'+C,8),
amb_lobby=('Large empty marble lobby at night, very soft low room tone, faint distant elevator hum'+C,14),
amb_hall=('Large marble hall with a small silent crowd at a memorial, soft shuffling feet, one quiet cough, big reverb'+C,12),
amb_office=('Quiet luxury boardroom room tone, faint muffled city far below'+C,14),
amb_stair=('Concrete stairwell ambience, low hollow resonance, one distant door thud far below'+C,16),
amb_closet=('Tiny closet, soft electric bulb buzz flickering, muffled building sounds'+C,10),
sc_tension=('Dark cinematic suspense underscore, deep sustained low strings drone slowly pulsing, minimal thriller film score, no drums',20),
sc_warm=('Tender soft felt piano, slow gentle warm notes, nostalgic intimate film score, quiet',10),
sc_sad=('Sad sparse felt piano with soft sustained cello, heartbreaking film score, slow, quiet',16),
sc_mystery=('Mysterious suspense film underscore, low cello drone with soft ticking pulse and high thin strings, slowly building tension',20),
riser=('Cinematic tension riser building up over three seconds then abrupt stop, dark, smooth, not harsh',3.2),
boom=('Deep cinematic trailer impact, big low boom with long dark reverb tail, smooth, not harsh',4),
whoosh=('Soft fast cinematic whoosh transition, airy low, smooth',1.2),
sting=('Suspense sting, sudden low strings and sub hit, short, dark film score',3),
logo=('Film studio logo sound: soft old wooden door creaks open, then a warm magical golden shimmer swell rising to a gentle deep resonant chord, elegant',5),
heart=('Slow deep muffled heartbeat, close, five beats, tense'+C,6),
gasp=('Young woman sharp frightened gasp, one short breath in, close microphone, clean',1.2),
breath=('Young woman nervous shaky breathing, two trembling breaths, close microphone, clean',3),
sniff=('Young woman quietly sniffles and holds back tears, one soft trembling breath, close microphone, clean',2.2),
tear=('Thick paper envelope with wax seal cracked and torn open, close'+C,1.6),
wring=('Wet cloth wrung out by hand, water drops dripping on marble, close'+C,2.5),
cupdown=('Ceramic coffee mug set down gently on a wooden desk'+C,1),
kneel=('Man in a wool coat kneels down on marble floor, soft fabric rustle, one sheet of paper slides'+C,2),
lever=('Steel door lever handle slowly squeaks down, then a loud firm latch click in a silent room, close, suspense'+C,2.4))
def g(a):
    k,t=a; x,d=S[k]; r=subprocess.run(['curl','-s','-m','110','-w','%{http_code}','-o',f'fx/{k}_{t}.mp3','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128','-H','Content-Type: application/json','-d',json.dumps(dict(text=x,duration_seconds=d,prompt_influence=.5))],capture_output=True,text=True); return k,r.stdout
with cf.ThreadPoolExecutor(4) as e:
    r=list(e.map(g,[(k,0) for k in S])); print([x for x in r if x[1]!='200'] or 'ok',len(r))
