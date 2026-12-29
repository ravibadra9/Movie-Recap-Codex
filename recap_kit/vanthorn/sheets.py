import subprocess, sys, io
from PIL import Image, ImageDraw
src = sys.argv[1]
def grab(t):
    raw = subprocess.check_output(["ffmpeg","-loglevel","error","-ss",str(t),"-i",src,"-frames:v","1","-vf","scale=320:-1","-f","image2pipe","-vcodec","png","-"])
    return Image.open(io.BytesIO(raw)).convert("RGB")
def sheet(times, out):
    ims=[(t,grab(t)) for t in times]; w,h=ims[0][1].size
    s=Image.new("RGB",(w*6,h*((len(ims)+5)//6))); d=ImageDraw.Draw(s)
    for n,(t,im) in enumerate(ims):
        x,y=(n%6)*w,(n//6)*h; s.paste(im,(x,y)); d.rectangle([x,y,x+52,y+14],fill="black"); d.text((x+3,y+2),str(t),fill="yellow")
    s.save(out,quality=85)
