"""Word timestamps from a HeyGen TTS result (speech_raw.txt holds the JSON the TTS call returned).

usage as a tool:  python3 words.py <project dir>      -> prints one sentence per line with start-end seconds
usage as a lib:   from words import words; words('<project dir>') -> [(word, start, end), ...]
Use the printed sentence times to pick segment boundaries, overlay timings and Short ranges.
"""
import json, os, re, sys

def words(proj='.'):
    d = json.load(open(os.path.join(proj, 'speech_raw.txt')))
    if not d.get('original_characters'):   # word list only (may lack punctuation)
        return [(w['text'].strip(), w['start_time'], w['end_time']) for w in d['original_words'] if w['text'].strip()]
    out, cur, st, en = [], '', None, None
    for c in d['original_characters']:
        if c['text'].isspace():
            if cur: out.append((cur, st, en)); cur = ''
        else:
            if not cur: st = c['start_time']
            cur += c['text']; en = c['end_time']
    if cur: out.append((cur, st, en))
    return out

if __name__ == '__main__':
    buf = []
    for w in words(sys.argv[1] if len(sys.argv) > 1 else '.'):
        buf.append(w)
        if re.search(r'[.?!]["”]?$', w[0]):
            print(f"{buf[0][1]:7.2f}-{buf[-1][2]:7.2f} " + ' '.join(x[0] for x in buf)[:120]); buf = []
    if buf: print(f"{buf[0][1]:7.2f}-{buf[-1][2]:7.2f} " + ' '.join(x[0] for x in buf)[:120])
