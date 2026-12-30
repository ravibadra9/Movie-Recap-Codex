import urllib.request as u,json,os,sys,hashlib,concurrent.futures as cf,time
os.makedirs('vo',exist_ok=True)
def speak(pair):
 i,s=pair
 dst='vo/'+hashlib.sha256(s.encode()).hexdigest()[:16]+'.mp3'
 if os.path.exists(dst):return dst
 data=dict(provider="elevenlabs",model_id="eleven_v4",voice_id=os.environ.get('ELEVENCHIME_VOICE_ID') or '6889b623662160e2caad5daf',text=s,stability=([.56,.31,.39,.28,.36,.27][i] if i<6 else .43),similarity_boost=.8,style=(.64 if i<6 else .52),speed=([1.02,.94,1.05,.95,1.08,.91][i] if i<6 else 1.02))
 req=u.Request('https://elevenchimetts.com/api/tts',json.dumps(data).encode(),{'x-api-key':os.environ['ELEVENCHIME_API_KEY'],'Content-Type':'application/json'})
 try:
  d=json.load(u.urlopen(req,timeout=240))
  if not d.get('success'):print(str(d.get('msg'))[:120]);return
  u.urlretrieve(d['audio_url'],dst+'.tmp');os.replace(dst+'.tmp',dst)
  open('credits.txt','a').write(str(d.get('cost',0))+'\n')
  print(i,dst,d.get('cost'),flush=True);return dst
 except Exception as e:print(type(e).__name__,getattr(e,'code',''),flush=True)
if __name__=='__main__':
 lines=[l.split('|')[-1].strip() for l in open('final.txt',encoding='utf-8-sig') if '|' in l]
 with cf.ThreadPoolExecutor(3) as pool:list(pool.map(speak,[(i,t) for i,t in enumerate(lines) if i>=int(sys.argv[1])]))


