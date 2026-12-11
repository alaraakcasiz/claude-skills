"""Final assembly: avatar segments (punch-in zooms, split screen, overlays) + rendered cutaways + sound design.

usage: python3 assemble.py avatar.mp4 final.mp4      (in the project folder)
needs: timeline.json (with a_off), out/<scene>.mp4 for every I segment, ov/<k>.mov for every A segment,
       overlays/items.json, narration.wav, edit.json (below). SFX come from the skill's assets/sfx.

edit.json:
{
 "avatar_delay": 0.0,            # seconds the avatar's lips trail its audio; measure with measure_delay.py
 "split": [3],                   # A segment indexes shown as a half-screen avatar with a white text panel (items type "split")
 "punch": [[2.2, 0.12, 0.3], [6.3, -0.12, 0.04]],   # [absolute time, zoom change, ease s]: + = punch in, short - = jump back out
 "pops": [8.5, 12.0],            # extra pop sounds inside cutaways (absolute seconds); overlay items add their own
 "typing": [[64.6, 85.8]]        # keyboard sound under prompt-typing scenes
}
"""
import json, os, subprocess, sys, wave
import numpy as np

FPS, SR = 30, 48000
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
SFX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sfx')
avatar, final = sys.argv[1], sys.argv[2]
t = json.load(open('timeline.json')); segs = t['segments']
items = json.load(open('overlays/items.json'))
E = json.load(open('edit.json')) if os.path.exists('edit.json') else {}
PUNCH, SPLIT = E.get('punch', []), set(E.get('split', []))
DELAY = float(os.environ.get('AVDELAY', E.get('avatar_delay', 0.0)))
os.makedirs('seg2', exist_ok=True)
def run(cmd): subprocess.run(cmd, check=True)

bounds = [round(s['start'] * FPS) for s in segs] + [round(t['total'] * FPS)]
files, a_count = [], 0
for k, s in enumerate(segs):
    n = bounds[k + 1] - bounds[k]
    out = f'seg2/{k:02d}.mp4'; tmp = out[:-4] + '.part.mp4'
    if s['type'] == 'A':
        st = bounds[k] / FPS
        ss = s['a_off'] + (st - s['start']) + DELAY
        if k in SPLIT:
            vchain = f"[0:v]fps={FPS},setpts=PTS-STARTPTS,scale=1920:1080,crop=960:1080:480:0,pad=1920:1080:960:0:white[bg]"
        else:
            z = '1.0' if a_count % 2 == 0 else '1.1'          # alternate framing so consecutive avatar shots read as cuts
            for p, amp, ez in PUNCH:
                if s['start'] <= p < s['end']:
                    c = f"clip((it-{p - st:.3f})/{ez},0,1)"
                    z += f"+({amp})*({c}*{c}*(3-2*{c}))"
            vchain = (f"[0:v]fps={FPS},setpts=PTS-STARTPTS,scale=1920:1080,"
                      f"zoompan=z='{z}':x='(iw-iw/zoom)*0.49':y='(ih-ih/zoom)*0.27':d=1:s=1920x1080:fps={FPS}[bg]")
        fc = vchain + f";[bg][1:v]overlay=format=auto,format=yuv420p,trim=end_frame={n},setpts=PTS-STARTPTS[v]"
        run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{ss:.3f}', '-i', avatar, '-i', f'ov/{k:02d}.mov',
             '-filter_complex', fc, '-map', '[v]', '-an', *ENC, '-frames:v', str(n), tmp])
        a_count += 1
    else:
        vf = f"fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n},setpts=PTS-STARTPTS"
        run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f"out/{s['scene']}.mp4", '-an', '-vf', vf, *ENC, '-frames:v', str(n), tmp])
    os.replace(tmp, out); files.append(out)

open('seg2/list.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in files))
run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'seg2/list.txt', '-c', 'copy', 'seg2/video.mp4'])

def load(p):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
narr = load('narration.wav')
mix = np.zeros(len(narr) + SR, np.float32)
whoosh, pop, typing = (load(os.path.join(SFX, f)) for f in ('whoosh.wav', 'pop.wav', 'typing.wav'))
def place(x, at, gain, length=None):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    if length: x = x[:int(length * SR)] * np.minimum(1, np.linspace(8, 0, min(len(x), int(length * SR))))
    j = min(len(mix), i + len(x)); mix[i:j] += x[:j - i] * gain

for b in bounds[1:-1]: place(whoosh, b / FPS - 0.2, 0.22)     # whoosh peaks right on every cut
pops = list(E.get('pops', []))
for it in items:
    if it['type'] == 'split':
        for l in it['lines']:
            if l.get('type'): place(typing, l['at'], 0.16, len(l['html']) / 24)
            elif l.get('cls') == 'stamp': pops.append(l['at'])
        continue
    pops.append(it['at'])
    pops += [l['at'] for l in it.get('lines', [])] + [c['at'] for c in it.get('items', [])]
for p in pops: place(pop, p, 0.18)
for a, b in E.get('typing', []): place(typing, a, 0.14, b - a)

out = mix[:len(narr)] + narr
out /= max(1.0, np.abs(out).max() / 0.97)
with wave.open('seg2/mix.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
tmp = final[:-4] + '.part.mp4'
run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'seg2/video.mp4', '-i', 'seg2/mix.wav', '-map', '0:v', '-map', '1:a',
     '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp])
os.replace(tmp, final)
print('done', final, len(pops), 'pops')
