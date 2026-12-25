import sys, os, shutil, subprocess as sp, json, importlib.util
from pathlib import Path
def run(args):
 return sp.run(args,capture_output=True,text=True,encoding='utf8',errors='replace')
print('Python',sys.version.split()[0])
for mod in ['cv2','numpy','scipy','PIL','faster_whisper','soundfile']:
 print(mod,'found' if importlib.util.find_spec(mod) else 'missing')
print('ELEVENCHIME_API_KEY', 'present' if os.getenv('ELEVENCHIME_API_KEY') else 'missing')
for cmd in ['ffmpeg','ffprobe']:
 if not shutil.which(cmd):sys.exit('Missing '+cmd)
test=run(['ffmpeg','-v','error','-f','lavfi','-i','color=s=640x360','-frames:v','2','-c:v','h264_nvenc','-f','null','-'])
print('Encoder', 'NVENC tested' if test.returncode==0 else 'use CPU fallback')
if len(sys.argv)>1:
 f=Path(sys.argv[1]).resolve(strict=True)
 result=run(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height:format=duration','-of','json',str(f)])
 if result.returncode:sys.exit(result.stderr)
 print(result.stdout)
