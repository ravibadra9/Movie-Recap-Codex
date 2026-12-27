"""Rule 8 audit: one frame per clip from final.mp4 -> contact sheets (5x4) + list.txt in <project>/aud.
python audit_frames.py <project_dir> <scene_count>"""
import sys, os, json, subprocess, glob
from recap_tools import FONT, LOW_RAM
from concurrent.futures import ThreadPoolExecutor
proj, n = sys.argv[1], int(sys.argv[2]); os.chdir(proj)
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
plan = json.load(open('plan.json', encoding='utf-8'))
sd = {i: dur(f'work_build/scene_{i:02d}.mp4') for i in range(1, n + 1)}
tt = dur('work_build/title.mp4') if os.path.exists('work_build/title.mp4') else 0
start = {}; t = 0
for i in range(1, n + 1):
    start[i] = t; t += sd[i]
    if i == 1: t += tt
off = {}; items = []
for p in plan:
    s = p['scene']; off.setdefault(s, 0.0)
    items.append((start[s] + off[s] + p['d'] * 0.5, p)); off[s] += p['d']
os.makedirs('aud', exist_ok=True)
for f in glob.glob('aud/*'): os.remove(f)
def fr(j):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{items[j][0]:.2f}', '-i', 'final.mp4', '-frames:v', '1', '-vf',
                    f"scale=384:216,drawtext=fontfile='{FONT}':text='{j+1}':x=5:y=5:fontsize=24:fontcolor=yellow:box=1:boxcolor=black@0.7", f'aud/f{j:03d}.jpg'], check=True)
with ThreadPoolExecutor(1 if LOW_RAM else 4) as ex: list(ex.map(fr, range(len(items))))
fs = sorted(glob.glob('aud/f*.jpg'))
for s in range(0, len(fs), 20):
    g = fs[s:s + 20]
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', x] for x in g], []) + ['-filter_complex', "".join(f"[{q}:v]" for q in range(len(g))) + f"xstack=inputs={len(g)}:layout=" + "|".join(f"{(q%5)*384}_{(q//5)*216}" for q in range(len(g))), f'aud/sheet_{s//20:02d}.jpg'], stderr=subprocess.DEVNULL)
with open('aud/list.txt', 'w', encoding='utf-8') as f:
    for j, (tm, p) in enumerate(items):
        f.write(f"{j+1} S{p['scene']} {p['kind']} {p.get('name','') or p.get('src','')} | {p['text'][:80]}\n")
print(len(items), 'clips', len(glob.glob('aud/sheet_*.jpg')), 'sheets')
