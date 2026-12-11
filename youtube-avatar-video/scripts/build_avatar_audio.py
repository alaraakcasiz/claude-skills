"""Concatenate the narration audio of every avatar (A) segment into avatar_audio.wav and record a_off.

The avatar video is generated only for the A segments, so HeyGen renders fewer minutes.
a_off = where that segment starts inside avatar_audio.wav / avatar.mp4. assemble.py uses it to find
the right avatar frames for each A segment. Run after timeline.py and before generating the avatar.
usage: python3 build_avatar_audio.py   (in the project folder: narration.wav + timeline.json)
"""
import json, subprocess, wave
import numpy as np

t = json.load(open('timeline.json'))
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', 'narration.wav', '-f', 's16le', '-ac', '1', '-ar', '48000', '-'],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.int16); SR = 48000
segs = t['segments']
parts, off = [], 0.0
for s in segs:
    if s['type'] != 'A': continue
    i0, i1 = int(round(s['start'] * SR)), int(round(s['end'] * SR))
    s['a_off'] = round(off, 3)
    parts.append(a[i0:i1]); off += (i1 - i0) / SR
out = np.concatenate(parts)
with wave.open('avatar_audio.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
json.dump(t, open('timeline.json', 'w'), indent=1)
print(f'avatar_audio.wav {off:.2f}s from {len(parts)} avatar segments')
