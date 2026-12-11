"""Cut the narration into avatar (A) and infographic cutaway (I) segments.

Input  segments.json: [["A", null, "first words of segment"], ["I", "e01", "first words"], ...]
       The first words must appear verbatim (punctuation ignored) in the narration, in order.
       speech_raw.txt: HeyGen TTS JSON (duration + word/character timestamps).
Output timeline.json: {"total": sec, "segments": [{type, scene, start, end, dur, first}, ...]}
Cut points sit halfway through the pause between two words, so no word is clipped.
"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import words

d = json.load(open('speech_raw.txt')); TOTAL = d['duration']
W = words('.')
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower().replace('’', "'"))
toks = [norm(w[0]) for w in W]
SEG = json.load(open('segments.json'))

def find(ph, after):
    p = [norm(x) for x in ph.split()]
    for i in range(after, len(toks) - len(p) + 1):
        if toks[i:i + len(p)] == p: return i
    sys.exit(f'not found in narration: "{ph}"')

idx, pos = [], 0
for _, _, ph in SEG:
    i = find(ph, pos); idx.append(i); pos = i + 1
out = []
for k, (typ, sc, ph) in enumerate(SEG):
    s = 0.0 if k == 0 else (W[idx[k] - 1][2] + W[idx[k]][1]) / 2
    e = TOTAL if k == len(SEG) - 1 else (W[idx[k + 1] - 1][2] + W[idx[k + 1]][1]) / 2
    out.append({'type': typ, 'scene': sc, 'start': round(s, 3), 'end': round(e, 3), 'dur': round(e - s, 3), 'first': ph})
old = json.load(open('timeline.json')) if os.path.exists('timeline.json') else None
if old:  # keep a_off values if the avatar audio was already built from identical A segments
    prev = {(x['start'], x['end']): x.get('a_off') for x in old['segments']}
    for x in out:
        if prev.get((x['start'], x['end'])) is not None: x['a_off'] = prev[(x['start'], x['end'])]
json.dump({'total': TOTAL, 'segments': out}, open('timeline.json', 'w'), indent=1)
for k, x in enumerate(out): print(k, x['type'], x['scene'] or '', f"{x['start']:7.2f} {x['dur']:6.2f}", x['first'])
print('avatar on screen', round(sum(x['dur'] for x in out if x['type'] == 'A'), 1), 's of', round(TOTAL, 1))
