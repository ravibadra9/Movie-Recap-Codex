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
from recap_kit import recap_tools as rt
print('Encoder tested', rt.ENC[1], 'Low RAM', rt.LOW_RAM)
print('Free workspace GiB', round(shutil.disk_usage(Path(__file__).parent).free / 2**30, 1))
rt._run(['ffmpeg','-v','error','-f','lavfi','-i','color=s=1920x1080:d=0.12',
         '-vf',rt.watermark_vf()+','+rt.disclaimer_vf(),'-frames:v','2','-f','null','-'])
print('Branding and drawtext OK')
if len(sys.argv)>1:
 f=Path(sys.argv[1]).resolve(strict=True)
 result=run(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height:format=duration','-of','json',str(f)])
 if result.returncode:sys.exit(result.stderr)
 print(result.stdout)
