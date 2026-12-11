"""Render transparent overlay movies for avatar segments.
usage: python3 render_ov.py <segment index k> [--stills t1,t2]   (k = index in timeline segments)
"""
import json, os, subprocess, sys
from playwright.sync_api import sync_playwright
CHROME = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}

FPS = 30
t = json.load(open('timeline.json'))
items = json.load(open('overlays/items.json'))
open('overlays/items.js', 'w').write('window.ITEMS=' + json.dumps(items) + ';')

def render(k, stills=None):
    s = t['segments'][k]
    b0, b1 = round(s['start'] * FPS), round(s['end'] * FPS)
    if k == len(t['segments']) - 1: b1 = round(t['total'] * FPS)
    n = b1 - b0
    start = b0 / FPS
    out = f'ov/{k:02d}.mov'
    with sync_playwright() as p:
        br = p.chromium.launch(**CHROME, args=['--disable-gpu', '--font-render-hinting=none'])
        pg = br.new_page(viewport={'width': 1920, 'height': 1080})
        pg.goto('file://' + os.path.abspath('overlays/overlay.html'))
        pg.wait_for_function('window.ready === true')
        pg.evaluate('document.fonts.ready')
        pg.evaluate(f'window.SEG_START = {start}')
        if stills:
            for x in stills:
                pg.evaluate(f'window.seek({x - start})')
                pg.screenshot(path=f'ov/still_{k:02d}_{x:.1f}.png', omit_background=True)
            br.close(); return
        tmp = out[:-4] + '.part.mov'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'png', '-i', '-',
                               '-c:v', 'qtrle', '-pix_fmt', 'argb', tmp], stdin=subprocess.PIPE)
        for i in range(n):
            pg.evaluate(f'window.seek({i / FPS})')
            ff.stdin.write(pg.screenshot(type='png', omit_background=True))
        ff.stdin.close(); code = ff.wait(); br.close()
        if code: sys.exit('ffmpeg failed')
        os.replace(tmp, out)
        print(out, n)

os.makedirs('ov', exist_ok=True)
k = int(sys.argv[1])
st = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 and sys.argv[2] == '--stills' else None
render(k, st)
