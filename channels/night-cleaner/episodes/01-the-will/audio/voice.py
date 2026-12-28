import subprocess,json,concurrent.futures as cf
V=dict(mia='cgSgspJ2msm6clMCkdW9',hale='pqHfZKP75CvOlQylNhV4',victor='pNInz6obpgDQGcFmaJgB',news='XrExE9yKIg1WjnnlVkGX')
A='https://api.elevenlabs.io/v1/'
def sts(n,clip,a,b,who):
    subprocess.run(f'ffmpeg -v error -y -ss {a} -to {b} -i {clip} -vn -ac 1 -ar 44100 au/in_{n}.wav',shell=True,check=True)
    r=subprocess.run(['curl','-s','-m','60','-w','%{http_code}','-o',f'au/{n}.mp3',A+f'speech-to-speech/{V[who]}?output_format=mp3_44100_128','-F',f'audio=@au/in_{n}.wav','-F','model_id=eleven_multilingual_sts_v2','-F','remove_background_noise=true','-F','voice_settings={"stability":0.5,"similarity_boost":0.8}'],capture_output=True,text=True); return n,r.stdout
def tts(n,text,who,st=.45,style=.2,speed=1.0):
    r=subprocess.run(['curl','-s','-m','60','-w','%{http_code}','-o',f'au/{n}.mp3',A+f'text-to-speech/{V[who]}?output_format=mp3_44100_128','-H','Content-Type: application/json','-d',json.dumps(dict(text=text,model_id='eleven_multilingual_v2',voice_settings=dict(stability=st,similarity_boost=.8,style=style,speed=speed)))],capture_output=True,text=True); return n,r.stdout
J=[(sts,('02','v02.mp4',0,3.2,'hale')),(sts,('04','v04.mp4',0,3.2,'mia')),(sts,('05','v05.mp4',0,1.8,'mia')),(sts,('08','v08.mp4',0,1.95,'victor')),
(sts,('09a','v09.mp4',0,6.1,'hale')),(sts,('09b','v09.mp4',6.1,7.0,'mia')),(sts,('09c','v09.mp4',7.0,8.8,'hale')),(sts,('10a','v10.mp4',0,1.9,'mia')),(sts,('10b','v10.mp4',1.9,4.2,'hale')),
(tts,('01','Clean it.','victor',.5,.3,.9)),(tts,('06','Billionaire Arthur Vale was found dead last night.','news',.6,.1,1.05)),(tts,('07',"That's not a billionaire. That's my friend.",'mia',.35,.4,.92))]
with cf.ThreadPoolExecutor(3) as e:
    for r in e.map(lambda j:j[0](*j[1]),J): print(r)
