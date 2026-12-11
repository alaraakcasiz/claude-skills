"""Build scenes/<name>.html pages from scenes/src/<name>.js, injecting the scene's start (S0) and length (D0).

Each source file defines window.SCENE = {dur, build?(), tick(t, D)} and may carry /*CSS ... */ and /*HTML ... */ blocks.
Inside tick, R(abs) converts an absolute narration time to scene-local time, so animations land on the spoken word.
Copy assets/scenes/{lib.js,scene.js,base.css} into scenes/ first.
"""
import glob, json, os, re
t = json.load(open('timeline.json'))
seg = {s['scene']: s for s in t['segments'] if s['type'] == 'I'}
TPL = """<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="base.css">
<style>#stage{{position:absolute;inset:0}} #art{{position:absolute;left:0;top:0}} {css}</style></head>
<body><div id="stage"><svg id="art" width="1920" height="1080"></svg>{html}</div><div id="veil"></div>
<script src="lib.js"></script><script>const S0={s0}, D0={d0}; const R=(a)=>a-S0;
{js}
window.SCENE.dur = D0;</script><script src="scene.js"></script></body></html>"""
for src in sorted(glob.glob('scenes/src/*.js')):
    name = os.path.basename(src)[:-3]
    if name not in seg: print('skip (not in timeline):', name); continue
    js = open(src).read()
    css = (re.search(r'/\*CSS(.*?)\*/', js, re.S) or [None, ''])[1]
    html = (re.search(r'/\*HTML(.*?)\*/', js, re.S) or [None, ''])[1]
    s = seg[name]
    open(f'scenes/{name}.html', 'w').write(TPL.format(css=css, html=html, js=js, s0=s['start'], d0=s['dur']))
    print(name, s['start'], s['dur'])
