"""Render a time-driven HTML scene to MP4.

usage: python3 render.py scenes/s10.html out/s10.mp4 [duration_override] [--stills t1,t2,...]
"""
import os, subprocess, sys
from playwright.sync_api import sync_playwright
CHROME = {'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}

FPS = 30
W, H = 1920, 1080

def main():
    src, out = sys.argv[1], sys.argv[2]
    rest = sys.argv[3:]
    dur_override = None
    stills = None
    if rest and not rest[0].startswith('--'):
        dur_override = float(rest.pop(0))
    if rest and rest[0] == '--stills':
        stills = [float(x) for x in rest[1].split(',')]

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/google-chrome',
                                    args=['--disable-gpu', '--font-render-hinting=none'])
        page = browser.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        page.goto('file://' + os.path.abspath(src))
        page.wait_for_function('typeof window.draw === "function"')
        page.evaluate('document.fonts.ready')
        if dur_override:
            page.evaluate(f'window.setDuration && window.setDuration({dur_override})')
        dur = dur_override or page.evaluate('window.DURATION')

        if stills:
            base = os.path.splitext(out)[0]
            for t in stills:
                page.evaluate(f'window.seek({t})')
                page.screenshot(path=f'{base}_t{t:.1f}.jpg', type='jpeg', quality=92)
            browser.close()
            return

        n = int(round(dur * FPS))
        tmp = out[:-4] + '.part.mp4'
        ff = subprocess.Popen([
            'ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS),
            '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
            '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
        for i in range(n):
            page.evaluate(f'window.seek({i / FPS})')
            ff.stdin.write(page.screenshot(type='jpeg', quality=92))
        ff.stdin.close()
        code = ff.wait()
        browser.close()
        if code != 0:
            sys.exit(f'ffmpeg failed ({code})')
        os.replace(tmp, out)
        print(f'{out}: {n} frames, {dur:.2f}s')

if __name__ == '__main__':
    main()
