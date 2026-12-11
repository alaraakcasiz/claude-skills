"""How far the avatar video's audio trails avatar_audio.wav (seconds). Put the result in edit.json "avatar_delay".
HeyGen output is usually 0.00-0.03 s late; a wrong value shows up as lips drifting off the narration.
usage: python3 measure_delay.py avatar.mp4 avatar_audio.wav
"""
import subprocess, sys
import numpy as np
SR = 8000
def load(p, dur=40):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-t', str(dur), '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)
a, b = load(sys.argv[1]), load(sys.argv[2])
n = min(len(a), len(b)); a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
c = np.fft.irfft(np.fft.rfft(a, 2 * n) * np.conj(np.fft.rfft(b, 2 * n)))
lag = int(np.argmax(c[:int(SR * 0.5)]))          # search 0-0.5 s
print(f'avatar delay: {lag / SR:.3f} s')
