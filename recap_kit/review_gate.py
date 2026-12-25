import hashlib,json,sys,subprocess
from pathlib import Path
p=Path('review.json')
keys=[k+str(n+1) for k,m in [('P',5),('E',5),('A',4)] for n in range(m)]
def blank():return dict(status='pending',evidence='',note='')
def need(ok,msg):
    if not ok: raise SystemExit('BLOCKED '+msg)
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save():
    p.write_text(json.dumps(r,indent=2),encoding='utf8')
mode=sys.argv[1]
need(mode in ['init','pre','bind','post','final'],'unknown step')
if mode=='init':
    need(not p.exists(),'existing log')
    r=dict(checks={k:blank() for k in keys},issues=[],windows=[])
    save()
    sys.exit()
r=json.loads(p.read_text(encoding='utf-8-sig'))
def check(stage):
    for k in keys:
        if k[0]!=stage:continue
        need(k in r['checks'], k+' requires a new review entry')
        item=r['checks'][k]
        f=Path(item['evidence'])
        need(item['status']=='pass' and len(item['note'].strip())>=20 and not f.is_absolute() and f.resolve().is_relative_to(Path.cwd()) and f.is_file() and f.stat().st_size>0 and f.resolve()!=p.resolve(),k)
check('P')
if mode!='pre':
    path=Path(sys.argv[2])
    h=digest(path)
    if mode=='bind':
        if h!=r.get('sha256'):
            r.update(sha256=h,windows=[])
            for k in keys[5:]:r['checks'][k]=blank()
            save()
        sys.exit()
    need(h==r.get('sha256'),'export changed')
    check('E')
if mode=='final':
    check('A')
    secs=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))
    pos=0
    for w in r['windows']:
        need(0<=w['start']<=pos+0.001 and pos<w['end']<=secs+0.001 and w['end']-w['start']<=60.001 and len(w['note'].strip())>=20,'coverage near '+str(pos))
        pos=w['end']
    need(secs>0 and abs(pos-secs)<0.001,'missing playback')
    for issue in r['issues']:
        need(issue['status']=='fixed' and issue['description'].strip() and len(issue['retest'].strip())>=15,'open issue')
print(mode,'records verified')
