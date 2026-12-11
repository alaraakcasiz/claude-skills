"""English captions (SRT) straight from the TTS word timestamps: lines of <= 42 characters, broken at sentence ends.
usage: python3 make_srt.py <out.srt>   (in the project folder)
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from words import words

def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'

W = words('.'); cues, cur = [], []
for w in W:
    if cur and len(' '.join(x[0] for x in cur + [w])) > 42:
        cues.append(cur); cur = []
    cur.append(w)
    if re.search(r'[.?!]["”]?$', w[0]): cues.append(cur); cur = []
if cur: cues.append(cur)
with open(sys.argv[1] if len(sys.argv) > 1 else 'captions.srt', 'w') as f:
    for i, c in enumerate(cues, 1):
        end = c[-1][2]
        if i < len(cues): end = min(end, cues[i][0][1] - 0.02)
        f.write(f"{i}\n{ts(c[0][1])} --> {ts(max(end, c[0][1] + 0.3))}\n{' '.join(x[0] for x in c)}\n\n")
print(len(cues), 'cues')
