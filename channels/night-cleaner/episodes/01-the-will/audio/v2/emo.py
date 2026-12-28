import subprocess,json,concurrent.futures as cf,sys
V=dict(mia='cgSgspJ2msm6clMCkdW9',hale='pqHfZKP75CvOlQylNhV4',victor='pNInz6obpgDQGcFmaJgB',news='XrExE9yKIg1WjnnlVkGX',artie='nPczCjzI2devNBz1zQrb')
L=dict(
h01=('victor','[cold, contemptuous] Clean it.'),
h9a=('hale','[whispers intensely] He left you... fifty-one percent. [grave] Of everything.'),
h9b=('mia','[stunned, breathless] Me? [voice shaking] I\'m just the cleaner.'),
l02a=('hale','[urgent whisper] Don\'t react.'),l02b=('hale','[urgent whisper] You own this building.'),
l04=('mia','[warm, playful] Two sugars... like always.'),l04b=('artie','[chuckles warmly]  Heh heh... ah.'),
l05=('mia','[worried, uneasy] Artie?'),
l06=('news','[serious news anchor] Billionaire Arthur Vale was found dead last night.'),
l07a=('mia','[whispering, holding back tears] That\'s not a billionaire.'),l07b=('mia','[voice breaking, crying] That\'s my friend.'),
l08=('victor','[mocking, smug] You missed a spot.'),
l9a=('hale','[low, urgent] He left you fifty-one percent.'),l9b=('hale','[firm, low] Two rules.'),l9c=('hale','[stern whisper] Tell no one.'),l9d=('hale','[grave, ominous] And find out who killed him.'),
l9e=('mia','[gasps] Killed him?!'),l9f=('hale','[ominous] You have ten days.'),
l10a=('mia','[frightened whisper] Why me?'),l10b=('hale','[quiet, knowing] Nobody looks... at the cleaner.'),
b11=('mia','[shaky breath in] [trembling exhale]'),b12=('mia','[sharp frightened gasp]'))
def g(a):
    k,t=a; w,x=L[k]
    r=subprocess.run(['curl','-s','-m','90','-w','%{http_code}','-o',f'v3/{k}_{t}.mp3',f'https://api.elevenlabs.io/v1/text-to-speech/{V[w]}?output_format=mp3_44100_128','-H','Content-Type: application/json','-d',json.dumps(dict(text=x,model_id='eleven_v3',seed=100+t,voice_settings=dict(stability=0.0 if t<2 else .5,similarity_boost=.8)))],capture_output=True,text=True); return k,t,r.stdout
K=sys.argv[1:] or list(L)
with cf.ThreadPoolExecutor(3) as e:
    r=list(e.map(g,[(k,t) for k in K for t in range(3)])); print([x for x in r if x[2]!='200'] or 'all ok',len(r))
