"""Reusable branding + editing tools for movie recaps (ffmpeg based).
Usage: import recap_tools as rt ; rt.cut(...), rt.freeze_card(...), rt.title_card(...), rt.annotate(...), rt.xfade_join(...)
All style comes from branding_preset.json (change channel name, colors, grade there).
Rule: run from the project folder so relative paths (textfiles) work.
"""
import json, os, subprocess, tempfile

KIT = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(KIT, 'branding_preset.json'), encoding='utf-8'))
channel = os.environ.get('RECAP_CHANNEL', P['channel_name']).strip()
names = {name.casefold(): name for name in P['channels']}
if channel.casefold() not in names:
    raise ValueError('Unknown RECAP_CHANNEL. Choose from ' + ', '.join(P['channels']))
P['channel_name'] = names[channel.casefold()]
P['watermark']['image'] = P['channels'][P['channel_name']]
W, H, FPS = P['canvas']['w'], P['canvas']['h'], P['canvas']['fps']
FONT = P['fonts']['bold']
ACC = P['colors']['accent']
_tmp = tempfile.mkdtemp(prefix='recap_')


def _encoder():
    """NVIDIA NVENC if it works on this PC, else CPU libx264."""
    nv = ['-c:v', 'h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', '21', '-b:v', '0']
    ok = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc=s=640x360:d=0.2', *nv, '-f', 'null', '-'],
                        capture_output=True).returncode == 0
    return nv if ok else ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20']


ENC = _encoder()


def _run(cmd):
    r = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL)
    if r.returncode:
        raise RuntimeError(r.stderr.decode('utf-8', 'ignore')[-2500:])


def _txt(s):
    p = os.path.join(_tmp, f't{abs(hash(s)) % 10**9}.txt')
    open(p, 'w', encoding='utf-8').write(s)
    return "'" + p.replace('\\', '/').replace(':', '\\:') + "'"


def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


PLACEHOLDER = P['channel_name'].strip().upper() in ('', 'CHANNEL NAME')


def fmt(s):
    # never print the placeholder channel name on a video
    ch = '' if PLACEHOLDER else P['channel_name']
    return s.replace('{CHANNEL}', ch).replace('{HANDLE}', '' if PLACEHOLDER else P['handle'])


# ---------- filters ----------
def grade_vf():
    g = P['grade']; s, h = g['shadows_rgb'], g['highlights_rgb']
    return (f"eq=contrast={g['contrast']}:saturation={g['saturation']}:gamma={g['gamma']},"
            f"colorbalance=rs={s[0]}:gs={s[1]}:bs={s[2]}:rh={h[0]}:gh={h[1]}:bh={h[2]},"
            f"unsharp=5:5:{g['sharpen']},noise=alls={g['grain']}:allf=t,vignette=angle={g['vignette']}")


def disclaimer_vf():
    """Apply once on the complete opening starting at frame zero."""
    cfg = P['disclaimer']
    frames = round(FPS * cfg['source_seconds'] / cfg['speed'])
    return (f"drawtext=fontfile='{FONT}':textfile={_txt(cfg['text'])}:fontsize=38:"
            f"fontcolor=white:box=1:boxcolor=black@0.78:boxborderw=14:"
            f"x=(w-tw)/2:y=h-60-th/2:enable='lt(n,{frames})'")


def watermark_vf():
    if PLACEHOLDER:
        return 'null'
    w = P['watermark']
    if w.get('image'):
        path = os.path.join(KIT, w['image'])
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        path = path.replace(chr(92), '/').replace(':', r'\:').replace("'", r"'\''")
        return (f"null[main];movie=filename='{path}',scale={w['width']}:-2:flags=lanczos,"
                f"format=rgba,lutrgb=r=min(255\\,val*1.35+58):g=min(255\\,val+39):b=min(255\\,val+36),colorchannelmixer=aa={w['opacity']}[mark];"
                f"[main][mark]overlay=W-w-{w['right']}:{w['top']}:eof_action=repeat")
    return (f"drawtext=fontfile='{FONT}':textfile={_txt(fmt(w['text']))}:fontsize={w['size']}:"
            f"fontcolor=white@{w['opacity']}:x={w['x']}:y={w['y']}")


def base_vf(crop=True):
    c = P['canvas']['crop_source_watermark']
    pre = f"crop=iw*0.94:ih*{c}:0:0," if crop else ""
    return f"{pre}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"


# ---------- clips ----------
def luma(src, t):
    """Mean brightness (0-255) of the frame at t (direct seek)."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(t,0):.3f}', '-i', src, '-frames:v', '1', '-vf', 'scale=16:16,format=gray', '-f', 'rawvideo', '-'],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    b = r.stdout
    return sum(b) / len(b) if b else 0.0


def find_lit(src, t, d, min_luma=12, max_end=1e9):
    """Rule 7: no black frames. If the clip [t, t+d] is dark at 25%/50%/75%, move it to the nearest lit moment (+/-3,6,9 s)."""
    def dark(x): return sum(luma(src, x + d * f) < min_luma for f in (0.25, 0.5, 0.75)) >= 2
    if not dark(t): return t
    for off in (3, -3, 6, -6, 9, -9, 12):
        x = t + off
        if x >= 0 and x + d <= max_end and not dark(x): return x
    return t



def cut(src, t, d, out, grade=True, wm=True, crop=True):
    """Cut d seconds from src at t (seek is exact), crop source watermark, grade, add channel watermark."""
    lum = luma(src, t + d / 2)
    # night scenes: lift shadows so the shot stays readable after grading
    lift = f",eq=gamma={min(2.0, max(1.0, (60 / max(lum, 6)) ** 0.5)):.2f}" if lum < 50 else ""
    vf = base_vf(crop) + f",fps={FPS}" + lift + ("," + grade_vf() if grade else "") + ("," + watermark_vf() if wm else "")
    _run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-t', f'{d:.3f}', '-i', src, '-an', '-vf', vf,
          *ENC, '-pix_fmt', 'yuv420p', out])


def _still(src, t, png, vf_extra=""):
    _run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-vf', base_vf() + vf_extra, png])


def freeze_card(src, t, d, name, role, out, highlight=None, grade=True):
    """Movie-style character introduction: freeze frame, slow zoom, border, name + role lower-third.
    highlight=(x,y,w,h) in 1920x1080 draws an accent outline around the character (for group shots)."""
    ic = P['intro_card']; png = out + '.png'
    _still(src, t, png)
    nlen, rlen = len(name), len(role)
    boxw = int(min(1780, max(nlen * 46, rlen * 22) + 170))
    vf = (f"zoompan=z='min(1.0+{ic['zoom_per_frame']}*on,{ic['zoom_max']})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          + (grade_vf() + "," if grade else "")
          + f"vignette=angle=PI/4,drawbox=x=34:y=34:w=iw-68:h=ih-68:color=white@0.85:t={ic['border']},")
    if highlight:
        x, y, w, h = highlight
        vf += f"drawbox=x={x}:y={y}:w={w}:h={h}:color={ACC}:t=6,"
    vf += (f"drawbox=x=70:y=ih-270:w={boxw}:h=170:color=black@0.62:t=fill,drawbox=x=70:y=ih-270:w=10:h=170:color={ACC}:t=fill,"
           f"drawtext=fontfile='{FONT}':textfile={_txt(name)}:fontsize={ic['name_size']}:fontcolor=white:x=104:y=h-262,"
           f"drawtext=fontfile='{FONT}':textfile={_txt(role)}:fontsize={ic['role_size']}:fontcolor={ACC}:x=106:y=h-168")
    _run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', png, '-vf', vf,
          *ENC, '-pix_fmt', 'yuv420p', out])
    os.remove(png)


def intro_card(src, t, d, name, role, out, side='left', grade=True):
    """FINAL character intro style (user-approved): freeze frame, slow zoom, Rockwell Extra Bold yellow name, small white role.
    No boxes, borders or annotations. side='left' puts text bottom-left, 'right' bottom-right (use when the face is on the left)."""
    ic = P['intro_card']; png = out + '.png'
    _still(src, t, png)
    nx = 90 if side == 'left' else 'w-tw-90'
    vf = (f"zoompan=z='min(1.0+{ic['zoom_per_frame']}*on,{ic['zoom_max']})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          + (grade_vf() + "," if grade else "") + "vignette=angle=PI/4,"
          f"drawtext=fontfile='{ic['name_font']}':textfile={_txt(name.upper())}:fontsize={ic['name_size']}:fontcolor={ic['name_color']}:x={nx}:y=h-325:shadowcolor=black@0.8:shadowx=6:shadowy=6:alpha='min(1,t/0.45)',"
          f"drawtext=fontfile='{ic['role_font']}':textfile={_txt(role)}:fontsize={ic['role_size']}:fontcolor=white@0.92:x={nx}:y=h-150:shadowcolor=black@0.8:shadowx=3:shadowy=3:alpha='min(1,max(0,t-0.3)/0.45)',"
          f"fade=t=in:st=0:d=0.25,fade=t=out:st={d-0.3}:d=0.3")
    _run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', png, '-vf', vf,
          *ENC, '-pix_fmt', 'yuv420p', out])
    os.remove(png)


def title_card(src, t, movie, year, out, d=None, subtitle=None):
    """Movie name card shown right after the hook."""
    tc = P['title_card']; d = d or tc['duration']; png = out + '.png'
    _still(src, t, png)
    l2 = (subtitle if subtitle else fmt(tc['line2']).replace('{YEAR}', str(year))); l3 = fmt(tc['line3'])
    vf = (f"boxblur={tc['bg_blur']}:2,eq=brightness={tc['bg_darken']},"
          f"zoompan=z='min(1.0+0.0005*on,1.07)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          f"drawbox=x=(iw-420)/2:y=ih/2+30:w=420:h=6:color={ACC}:t=fill,"
          f"drawtext=fontfile='{FONT}':textfile={_txt(fmt(tc['line1']).replace('{MOVIE}', movie.upper()))}:fontsize=140:fontcolor=white:x=(w-tw)/2:y=h/2-190:alpha='min(1,t/0.7)',"
          f"drawtext=fontfile='{FONT}':textfile={_txt(l2)}:fontsize=44:fontcolor={ACC}:x=(w-tw)/2:y=h/2+70:alpha='min(1,max(0,t-0.5)/0.7)',"
          f"drawtext=fontfile='{FONT}':textfile={_txt(l3)}:fontsize=32:fontcolor=white@0.8:x=(w-tw)/2:y=h-120:alpha='min(1,max(0,t-0.9)/0.7)',"
          f"fade=t=in:st=0:d=0.5,fade=t=out:st={d-0.5}:d=0.5")
    _run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', png, '-vf', vf,
          *ENC, '-pix_fmt', 'yuv420p', out])
    os.remove(png)


def end_card(src, t, out, d=None):
    ec = P['end_card']; d = d or ec['duration']; png = out + '.png'
    _still(src, t, png)
    vf = (f"boxblur=22:2,eq=brightness=-0.4,zoompan=z='min(1.0+0.0004*on,1.05)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          f"drawtext=fontfile='{FONT}':textfile={_txt(fmt(ec['line1']))}:fontsize=130:fontcolor=white:x=(w-tw)/2:y=h/2-150,"
          f"drawtext=fontfile='{FONT}':textfile={_txt(fmt(ec['line2']))}:fontsize=46:fontcolor={ACC}:x=(w-tw)/2:y=h/2+20,"
          f"drawtext=fontfile='{FONT}':textfile={_txt(fmt(ec['line3']))}:fontsize=36:fontcolor=white@0.85:x=(w-tw)/2:y=h/2+110,"
          f"fade=t=in:st=0:d=0.5,fade=t=out:st={d-0.6}:d=0.6")
    _run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', png, '-vf', vf,
          *ENC, '-pix_fmt', 'yuv420p', out])
    os.remove(png)


# ---------- annotations ----------
def annotate(inp, out, items):
    """items: dicts. type 'text'/'stat': {text,x,y,start,end}; type 'box': {x,y,w,h,label,start,end}. start/end in seconds of this clip."""
    a = P['annotation']; fx = []
    for it in items:
        en = f"enable='between(t,{it['start']},{it['end']})'"
        if it['type'] in ('text', 'stat'):
            n = len(it['text'])
            fx.append(f"drawbox=x={it['x']-14}:y={it['y']-10}:w={n*19+40}:h={a['label_size']+26}:color={a['label_bg']}:t=fill:{en}")
            fx.append(f"drawbox=x={it['x']-14}:y={it['y']-10}:w=8:h={a['label_size']+26}:color={a['box_color']}:t=fill:{en}")
            fx.append(f"drawtext=fontfile='{FONT}':textfile={_txt(it['text'])}:fontsize={a['label_size']}:fontcolor=white:x={it['x']+8}:y={it['y']}:{en}")
        elif it['type'] == 'box':
            fx.append(f"drawbox=x={it['x']}:y={it['y']}:w={it['w']}:h={it['h']}:color={a['box_color']}:t={a['box_thickness']}:{en}")
            if it.get('label'):
                fx.append(f"drawbox=x={it['x']}:y={it['y']-52}:w={len(it['label'])*22+30}:h=48:color={a['box_color']}:t=fill:{en}")
                fx.append(f"drawtext=fontfile='{FONT}':textfile={_txt(it['label'])}:fontsize=30:fontcolor=black:x={it['x']+14}:y={it['y']-44}:{en}")
    _run(['ffmpeg', '-v', 'error', '-y', '-i', inp, '-vf', ",".join(fx), *ENC, '-pix_fmt', 'yuv420p', '-c:a', 'copy', out])


# ---------- joining ----------
def xfade_join(files, out, kind=None, d=None):
    """Join video-only or video+audio clips with a visible transition (xfade). kinds: fade, wipeleft, slideleft, circleopen, dissolve, fadeblack."""
    kind = kind or P['transition']['type']; d = d or P['transition']['duration']
    durs = [dur(f) for f in files]
    has_a = all(any(s.strip() == 'audio' for s in subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', f]).decode().split()) for f in files)
    inp = sum([['-i', f] for f in files], [])
    vf = []; af = []; prev_v = '[0:v]'; prev_a = '[0:a]'; cum = durs[0]
    for k in range(1, len(files)):
        off = cum - d
        vf.append(f"{prev_v}[{k}:v]xfade=transition={kind}:duration={d}:offset={off:.3f}[v{k}]"); prev_v = f"[v{k}]"
        if has_a:
            af.append(f"{prev_a}[{k}:a]acrossfade=d={d}[a{k}]"); prev_a = f"[a{k}]"
        cum += durs[k] - d
    fc = ";".join(vf + af)
    maps = ['-map', prev_v] + (['-map', prev_a] if has_a else [])
    _run(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', fc] + maps +
         [*ENC, '-pix_fmt', 'yuv420p'] + (['-c:a', 'aac', '-b:a', '192k'] if has_a else []) + [out])


def dip_join(files, out, dip=None):
    """Cheap, robust: each file dips to black at both ends, then concat. Use for 20+ scene files."""
    dip = dip or P['transition']['scene_dip_black']; parts = []
    for i, f in enumerate(files):
        d = dur(f); o = os.path.join(_tmp, f'dip{i:03d}.mp4')
        _run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f"fade=t=in:st=0:d={dip},fade=t=out:st={d-dip}:d={dip}",
              '-af', f"afade=t=in:st=0:d=0.08,afade=t=out:st={d-0.08}:d=0.08", *ENC, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', o])
        parts.append(o)
    lst = os.path.join(_tmp, 'dip.txt'); open(lst, 'w').write(''.join(f"file '{p.replace(chr(92), '/')}'\n" for p in parts))
    _run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out])
