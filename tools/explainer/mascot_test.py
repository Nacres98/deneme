import sys, json, math, subprocess
sys.path.insert(0, '/home/user/deneme')
from pathlib import Path
import numpy as np
from PIL import Image
from tools.explainer import render as r
from tools.explainer.mascot import draw_tag
from tools.shorts import audio

p = Path('/home/user/deneme/channels/behind-the-price/videos/01-costco'); spec = json.load(open(p / 'edit.json'))
vdir = p / 'audio/elevenlabs'
tl, total = r.build_timeline(p, spec, vdir)
T = r.THEMES['economy']; W, H, fps = 1920, 1080, 30
ch = r.Chrome(T, W, H, spec['brand']); amb = r.Ambient(T, W, H)
S = {s['id']: s for s in spec['scenes']}
upto = [x['id'] for x in tl].index('s02') + 1
tl = tl[:upto]; end = tl[-1]['t0'] + 6.0
# mouth envelope from the narration
n = int(end * audio.SR); vo = np.zeros(n, np.float32)
for seg in tl:
    w = audio.load_wav(vdir / f"{seg['id']}.wav"); i = int(seg['voice_at'] * audio.SR); j = min(n, i + len(w)); vo[i:j] += w[:j - i]
hop = audio.SR // fps
env = np.array([np.sqrt(np.mean(vo[k * hop:(k + 1) * hop] ** 2) + 1e-9) for k in range(int(end * fps))])
env = np.convolve(env, np.ones(3) / 3, 'same'); env = np.clip(env / (np.percentile(env, 95) + 1e-9), 0, 1)
cues = {'h1': 'talk', 'h2': 'point', 'h3': 'worried', 'h4': 'surprised', 'h5': 'happy', 's02': 'wave'}
rng = np.random.default_rng(3); blinks = set()
tt = 0.5
while tt < end:
    blinks.add(int(tt * fps)); tt += rng.uniform(2.5, 4.5)
mix = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(p / 'build/mix.wav'), '-t', str(end), '/tmp/claude-0/mtest.wav'])
out = p / 'build/mascot_test.mp4'
ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                       '-i', '/tmp/claude-0/mtest.wav', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', str(out)], stdin=subprocess.PIPE)
for f in range(int(end * fps)):
    gt = f / fps
    seg = [x for x in tl if x['t0'] <= gt][-1]
    frame = r.render_scene_frame(ch, T, W, H, S[seg['id']], seg, gt - seg['t0'], amb, True)
    m = float(env[f]) if seg['t0'] + 0.05 < gt else 0
    bl = 1.0 if any(0 <= f - b < 4 for b in blinks) else 0.0
    expr = cues.get(seg['id'], 'talk')
    if expr in ('talk',) and m < 0.1: expr = 'normal'
    # pop-in at start
    k = r.ease(gt / 0.6)
    tag = draw_tag(expr, m, bl, gt, gaze=(-0.6, 0.1), facing=-1).resize((300, 390), Image.LANCZOS)
    y = int(H - 390 - 20 + (1 - k) * 420 + math.sin(gt * 2) * 3)
    frame.alpha_composite(tag, (W - 300 - 30, y))
    ff.stdin.write(frame.convert('RGB').tobytes())
ff.stdin.close(); ff.wait(); print(out, end)
