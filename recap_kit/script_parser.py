"""Parse a recap script with markers: {@m:ss} source anchor for next sentence, {I:NAME|Role|frame_s} intro freeze for next sentence.
prep(script_md) -> scenes list; writes voiceover.txt (clean text per scene) and parsed.json."""
import re, json, sys

def _sec(x):
    x = x.strip()
    if ':' in x:
        m, s = x.split(':'); return int(m) * 60 + float(s)
    return float(x)

def parse(path):
    t = open(path, encoding='utf-8').read()
    scenes = []
    for m in re.finditer(r'^## (Scene \d+[^\n]*)\nNARRATION: (.+)$', t, re.M):
        raw = m.group(2).strip()
        pieces = re.split(r'(?<=[.?!])\s+|(?<=,)\s+(?=\{)', raw)
        sents = []
        for p in pieces:
            anchor = None; intro = None
            while True:
                mm = re.match(r'\s*\{([^}]*)\}\s*', p)
                if not mm: break
                tag = mm.group(1); p = p[mm.end():]
                if tag.startswith('@'): anchor = _sec(tag[1:])
                elif tag.startswith('I:'):
                    n, r, f = tag[2:].split('|'); intro = dict(name=n.strip(), role=r.strip(), t=_sec(f))
            if p.strip(): sents.append(dict(text=p.strip(), anchor=anchor, intro=intro))
        scenes.append(dict(title=m.group(1), sents=sents))
    return scenes

if __name__ == '__main__':
    path, out = sys.argv[1], sys.argv[2]
    sc = parse(path)
    open(out + '/voiceover.txt', 'w', encoding='utf-8').write('\n\n'.join(' '.join(s['text'] for s in x['sents']) for x in sc))
    json.dump(sc, open(out + '/parsed.json', 'w', encoding='utf-8'), indent=1)
    words = sum(len(s['text'].split()) for x in sc for s in x['sents'])
    print(len(sc), 'scenes', words, 'words', round(words / 165, 1), 'min', sum(len(s['text']) for x in sc for s in x['sents']), 'chars')
