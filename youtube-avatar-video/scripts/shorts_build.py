"""Build a vertical Short (1080x1920) from a finished long-form video project.
Run from a shorts work folder that holds spec.json and overlay.html (copied from assets/shorts/).
usage: python3 shorts_build.py <short id> [--stills t1,t2]
spec.json item: {"id","v": long-video folder (relative to SHORTS_ROOT, default ..),"title" (html, <em> = accent),
                 "ranges": [[start,end],...] in long-video seconds,"delay": avatar delay used for that video,"cap": optional}
"""
import json, os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from words import words
from playwright.sync_api import sync_playwright
CHROME = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}

FPS, SR = 30, 48000
W, H, MID_Y = 1080, 1920, 360          # middle square 1080x1080 at y=360
TAIL = 1.2                             # hold after last word for the CTA
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS)]

def run(cmd): subprocess.run(cmd, check=True)

spec = {s['id']: s for s in json.load(open('spec.json'))}[sys.argv[1]]
V = os.path.join(os.environ.get('SHORTS_ROOT', '..'), spec['v'])
segs = json.load(open(V + '/timeline.json'))
segs = segs['segments'] if isinstance(segs, dict) else segs
W_all = words(V)

# ---- padded ranges on word boundaries
ranges = []
for a, b in spec['ranges']:
    idx = [i for i, x in enumerate(W_all) if x[1] >= a - 0.05 and x[2] <= b + 0.05]
    i0, i1 = idx[0], idx[-1]
    s = W_all[i0][1] - 0.06
    if i0 > 0: s = max(s, W_all[i0 - 1][2] + 0.01)
    e = W_all[i1][2] + 0.15
    if i1 + 1 < len(W_all): e = min(e, W_all[i1 + 1][1] - 0.02)
    ranges.append((max(0, s), e, i0, i1))

# ---- short timeline: words + pieces
cap_words, pieces, t = [], [], 0.0
for s, e, i0, i1 in ranges:
    for i in range(i0, i1 + 1):
        w, ws, we = W_all[i]
        cap_words.append([w, ws - s + t, we - s + t])
    # split range by source segments
    for g in segs:
        g_end = g['start'] + g['dur']
        a, b = max(s, g['start']), min(e, g_end)
        if b - a > 1e-3:
            pieces.append(dict(g=g, src=a, dur=b - a, at=t + a - s))
    t += e - s
speech_end = t
total = t + TAIL
if spec.get('cap'): cap_words[0][0] = cap_words[0][0][0].upper() + cap_words[0][0][1:]

# frame-exact piece boundaries
bounds = [round(p['at'] * FPS) for p in pieces] + [round(speech_end * FPS)]
NF = round(total * FPS)

def decode(src, ss, n, w, h):
    """yield n frames (h,w,3) uint8 from src starting at ss; repeats the last frame if the source runs out"""
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', f'{ss:.3f}', '-i', src, '-vf', f'fps={FPS},scale={w}:{h}',
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        b = pr.stdout.read(w * h * 3)
        if len(b) == w * h * 3: last = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        yield last
    pr.stdout.close(); pr.wait()

def follow_cut(src, ss, n, out):
    """Virtual camera for a 16:9 cutaway: always frames everything currently on screen (nothing cut off),
    centred in a 1080x1080 square, zooming in when there is little on screen and easing out as elements appear."""
    from PIL import Image
    lw, lh, k = 480, 270, 4
    tg = []
    prev = (560, 1360, 240, 840)
    for f in decode(src, ss, n, lw, lh):
        c = f.mean(2) < 238
        xs = np.where(c.sum(0) >= 2)[0]; ys = np.where(c.sum(1) >= 2)[0]
        if len(xs) > 3 and len(ys) > 3: prev = (xs.min() * k, xs.max() * k + k, ys.min() * k, ys.max() * k + k)
        x0, x1, y0, y1 = prev
        tg.append(((x0 + x1) / 2, (y0 + y1) / 2, min(1920, max(900, x1 - x0 + 150, y1 - y0 + 150))))
    cx, cy, w = tg[0]; sm = []
    for tc, ty, tw in tg:
        cx += (tc - cx) * 0.09; cy += (ty - cy) * 0.09; w += (tw - w) * 0.09
        sm.append((cx, cy, max(w, tw if tw > w else w)))      # never let content slip outside the frame
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1080', '-r', str(FPS),
                           '-i', '-', *ENC, out], stdin=subprocess.PIPE)
    for i, f in enumerate(decode(src, ss, n, 1920, 1080)):
        cx, cy, w = sm[i]; w = int(round(w))
        x = int(round(min(max(cx - w / 2, 0), 1920 - w)))
        canvas = Image.new('RGB', (w, w), 'white')
        oy = int(round(w / 2 - cy))                          # put content centre in the middle of the square
        canvas.paste(Image.fromarray(f[:, x:x + w]), (0, oy))
        ff.stdin.write(canvas.resize((1080, 1080), Image.LANCZOS).tobytes())
    ff.stdin.close()
    if ff.wait(): sys.exit('ffmpeg failed')

def build_mid():
    files = []
    for k, p in enumerate(pieces):
        n = bounds[k + 1] - bounds[k]
        if n <= 0: continue
        if k == len(pieces) - 1: n += NF - bounds[-1]           # tail frames on the last piece
        out = f"mid/{spec['id']}_{k:02d}.mp4"
        g = p['g']
        if g['type'] == 'A':
            ss = g['a_off'] + (p['src'] - g['start']) + spec.get('delay', 0.0)
            z = [1.0, 1.14][k % 2]                               # alternate framing on every cut
            cw = int(round(1080 / z / 2) * 2)
            x, y = 960 - cw // 2, int((1080 - cw) * 0.25)
            vf = f"fps={FPS},crop={cw}:{cw}:{x}:{y},scale=1080:1080:flags=lanczos,tpad=stop_mode=clone:stop_duration=3"
            src = V + '/avatar.mp4'
        else:
            follow_cut(f"{V}/out/{g['scene']}.mp4", p['src'] - g['start'], n, out)
            files.append(out); continue
        run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{ss:.3f}', '-i', src, '-an', '-vf', vf, *ENC, '-frames:v', str(n), out])
        files.append(out)
    with open(f"mid/{spec['id']}.txt", 'w') as f:
        for x in files: f.write(f"file '{os.path.basename(x)}'\n")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f"mid/{spec['id']}.txt", '-c', 'copy', f"mid/{spec['id']}.mp4"])

def build_overlay(stills=None):
    data = dict(title=spec['title'], words=cap_words, speech_end=speech_end, total=total,
                cuts=[b / FPS for b in bounds[1:-1]])
    open(f"ov/{spec['id']}.js", 'w').write('window.DATA=' + json.dumps(data) + ';')
    with sync_playwright() as pw:
        br = pw.chromium.launch(**CHROME, args=['--disable-gpu', '--font-render-hinting=none'])
        pg = br.new_page(viewport={'width': W, 'height': H})
        pg.goto('file://' + os.path.abspath('overlay.html') + '?id=' + spec['id'])
        pg.wait_for_function('window.ready === true')
        pg.evaluate('document.fonts.ready')
        if stills:
            for x in stills:
                pg.evaluate(f'window.seek({x})')
                pg.screenshot(path=f"ov/{spec['id']}_still_{x}.png", omit_background=True)
            br.close(); return
        tmp = f"ov/{spec['id']}.part.mov"
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'png', '-i', '-',
                               '-c:v', 'qtrle', '-pix_fmt', 'argb', tmp], stdin=subprocess.PIPE)
        for i in range(NF):
            pg.evaluate(f'window.seek({i / FPS})')
            ff.stdin.write(pg.screenshot(type='png', omit_background=True))
        ff.stdin.close(); code = ff.wait(); br.close()
        if code: sys.exit('ffmpeg failed')
        os.replace(tmp, f"ov/{spec['id']}.mov")

def load(p):
    with wave.open(p) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
    return a

def build_audio():
    narr = load(V + '/narration.wav')
    out = np.zeros(int(total * SR) + SR)
    t = 0.0
    for s, e, _, _ in ranges:
        seg = narr[int(s * SR):int(e * SR)].copy()
        f = int(0.012 * SR); r = np.linspace(0, 1, f)
        seg[:f] *= r; seg[-f:] *= r[::-1]
        i = int(t * SR); out[i:i + len(seg)] += seg
        t += e - s
    sfx = os.path.join(HERE, '..', 'assets', 'sfx') + '/'
    wh, pop = load(sfx + 'whoosh.wav'), load(sfx + 'pop.wav')
    def place(snd, at, g):
        i = max(0, int(at * SR)); n = min(len(snd), len(out) - i); out[i:i + n] += snd[:n] * g
    for b in bounds[1:-1]: place(wh, b / FPS - 0.2, 0.16)
    place(pop, 0.15, 0.16)                                  # title pop
    place(pop, speech_end - 2.2, 0.2)                       # CTA pop
    out = out[:int(total * SR)]
    out /= max(1.0, np.abs(out).max() / 0.97)
    with wave.open(f"mid/{spec['id']}.wav", 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    for d in ('mid', 'ov', 'out'): os.makedirs(d, exist_ok=True)
    if len(sys.argv) > 3 and sys.argv[2] == '--stills':
        build_overlay([float(x) for x in sys.argv[3].split(',')]); sys.exit()
    build_mid(); build_audio(); build_overlay()
    final = f"out/{spec['id']}.mp4"; tmp = final[:-4] + '.part.mp4'
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'color=white:s={W}x{H}:r={FPS}:d={total}',
         '-i', f"mid/{spec['id']}.mp4", '-i', f"ov/{spec['id']}.mov", '-i', f"mid/{spec['id']}.wav",
         '-filter_complex', f'[0][1]overlay=0:{MID_Y}[b];[b][2]overlay=0:0,format=yuv420p[v]',
         '-map', '[v]', '-map', '3:a', *ENC, '-c:a', 'aac', '-b:a', '192k', '-frames:v', str(NF), '-movflags', '+faststart', tmp])
    os.replace(tmp, final)
    print(final, round(total, 2), 's')
