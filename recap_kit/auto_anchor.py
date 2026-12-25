"""Auto-anchor script sentences to an ENGLISH source recap transcript (monotonic DP, same method as reference/align.py).
python auto_anchor.py <project_dir> [source_stt.json]
Reads parsed.json + stt.json; fills sentence['anchor'] (seconds) for sentences without one; writes parsed.json and anchors_report.txt.
Low-confidence sentences (score<0.15) keep anchor=None => builder continues the previous shot (rule 3)."""
import sys, os, json, re, math
proj = sys.argv[1]; os.chdir(proj)
STOP = set("a an the and or but of to in on at for with from by is are was were be been being it its this that these those as he she they them his her their you your we our i me my not no so if then than too very just also into out up down over about after before when while who what why how which there here have has had do does did can could would will should may might one two".split())
def stem(w):
    for suf in ('ing', 'ed', 'es', 's'):
        if len(w) > 4 and w.endswith(suf): return w[:-len(suf)]
    return w
def toks(t): return [stem(w) for w in re.findall(r"[a-z0-9']+", t.lower().replace("'", '')) if w not in STOP and len(w) > 1]
sw = json.load(open(sys.argv[2] if len(sys.argv) > 2 else 'stt.json', encoding='utf-8'))['words']
src = []; cur = []
for w in sw:
    cur.append(w)
    if w['text'][-1] in '.?!':
        src.append(dict(s=cur[0]['startMs'] / 1000, t=' '.join(x['text'] for x in cur))); cur = []
if cur: src.append(dict(s=cur[0]['startMs'] / 1000, t=' '.join(x['text'] for x in cur)))
for s in src: s['k'] = toks(s['t'])
df = {}
for s in src:
    for w in set(s['k']): df[w] = df.get(w, 0) + 1
N = len(src); idf = lambda w: math.log((N + 1) / (df.get(w, 0) + 1)) + 1
parsed = json.load(open('parsed.json', encoding='utf-8'))
items = []   # (scene_idx, sent_idx)
for si, sc in enumerate(parsed):
    if si == 0: continue                       # hook uses manual anchors
    for ji, s in enumerate(sc['sents']):
        if s['intro'] or s['anchor'] is not None: continue
        items.append((si, ji))
def score(mk, j):
    ks = set(mk)
    if not ks: return 0
    best = 0
    for span in (1, 2):
        u = set()
        for q in range(j, min(j + span, N)): u |= set(src[q]['k'])
        inter = sum(idf(w) for w in ks & u)
        den = math.sqrt(sum(idf(w) for w in ks) * sum(idf(w) for w in u) + 1e-9)
        best = max(best, inter / den)
    return best
n = len(items)
sc = [[score(toks(parsed[si]['sents'][ji]['text']), j) for j in range(N)] for si, ji in items]
NEG = -1e9
dp = [[NEG] * N for _ in range(n)]; bp = [[0] * N for _ in range(n)]
for j in range(N): dp[0][j] = sc[0][j]
for a in range(1, n):
    best = NEG; bj = 0      # running best over jp<=j with penalty handled by window
    for j in range(N):
        cand = NEG; cj = 0
        for jp in range(max(0, j - 40), j + 1):
            v = dp[a - 1][jp] - 0.02 * max(0, j - jp - 3)
            if v > cand: cand, cj = v, jp
        dp[a][j] = cand + sc[a][j]; bp[a][j] = cj
j = max(range(N), key=lambda x: dp[n - 1][x]); path = [0] * n
for a in range(n - 1, -1, -1):
    path[a] = j; j = bp[a][j]
rep = []
for a, (si, ji) in enumerate(items):
    s = parsed[si]['sents'][ji]; sr = src[path[a]]; q = sc[a][path[a]]
    s['anchor'] = round(sr['s'], 2) if q >= 0.15 else None
    rep.append(f"S{si+1} [{q:.2f}] {s['text'][:60]} -> {int(sr['s']//60)}:{int(sr['s']%60):02d} {sr['t'][:60]}")
json.dump(parsed, open('parsed.json', 'w', encoding='utf-8'), indent=1)
open('anchors_report.txt', 'w', encoding='utf-8').write('\n'.join(rep))
low = sum(1 for r in rep if float(r.split('[')[1][:4]) < 0.15)
print(n, 'sentences anchored,', low, 'low-confidence kept unanchored')
