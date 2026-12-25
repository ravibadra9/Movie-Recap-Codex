"""10 character-introduction presets. Use: intro_presets.render(n, src, t, d, name, role, out, face=(x,y,w,h))
face = rough box around the character's face in 1920x1080 coords (needed by presets 4, 7, 9; others ignore it)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recap_tools as rt
from recap_tools import W, H, FPS, FONT, ACC, _txt

G = "0x3CFF9A"   # HUD green


def _t(txt, size, color, x, y, extra=""):
    return f"drawtext=fontfile='{FONT}':textfile={_txt(txt)}:fontsize={size}:fontcolor={color}:x={x}:y={y}{extra}"


def _zoom(maxz=1.08):
    return f"zoompan=z='min(1.0+0.0006*on,{maxz})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"


def _fade(d):
    return f"fade=t=in:st=0:d=0.25,fade=t=out:st={d-0.3}:d=0.3"


def _chain(n, name, role, face, d):
    fx, fy, fw, fh = face
    cx, cy = fx + fw // 2, fy + fh // 2
    first, _, last = name.partition(' ')
    left_panel = cx > 960            # face on the right -> put panels on the left
    def lab_x(wid):                   # x for a label next to the face that never leaves the frame
        return fx + fw + 50 if fx + fw + 50 + wid <= 1880 else max(40, fx - 50 - wid)
    g = rt.grade_vf()
    if n == 1:      # classic lower third
        bw = int(min(1780, max(len(name) * 46, len(role) * 22) + 170))
        return [_zoom(), g, "vignette=angle=PI/4", "drawbox=x=34:y=34:w=iw-68:h=ih-68:color=white@0.85:t=4",
                f"drawbox=x=70:y=ih-270:w={bw}:h=170:color=black@0.62:t=fill", f"drawbox=x=70:y=ih-270:w=10:h=170:color={ACC}:t=fill",
                _t(name, 74, "white", 104, "h-262"), _t(role, 36, ACC, 106, "h-168")]
    if n == 2:      # centre title on dimmed freeze
        return [_zoom(1.06), g, "eq=saturation=0.45:brightness=-0.18", "drawbox=x=0:y=0:w=iw:h=ih:color=black@0.35:t=fill",
                f"drawbox=x=(iw-500)/2:y=ih/2+20:w=500:h=5:color={ACC}:t=fill",
                _t(name, 130, "white", "(w-tw)/2", "h/2-150", ":alpha='min(1,t/0.5)'"),
                _t(role, 46, ACC, "(w-tw)/2", "h/2+55", ":alpha='min(1,max(0,t-0.4)/0.5)'")]
    if n == 3:      # classified dossier / case file (panel opposite the face)
        px = 0 if left_panel else 1130; tx = px + 55
        bar = px + 784 if left_panel else px
        return [_zoom(1.05), g, f"drawbox=x={px}:y=0:w=790:h=ih:color=black@0.80:t=fill",
                f"drawbox=x={bar}:y=0:w=6:h=ih:color={ACC}:t=fill",
                _t("CASE FILE  #0471", 34, ACC, tx, 90), _t("SUBJECT", 28, "white@0.6", tx, 200), _t(name, 70, "white", tx, 240),
                _t("ROLE", 28, "white@0.6", tx, 380), _t(role, 44, "white", tx, 420),
                _t("STATUS", 28, "white@0.6", tx, 540), _t("ACTIVATED", 44, "0xFF4D4D", tx, 580),
                f"drawbox=x={tx}:y=ih-190:w=420:h=84:color=0xFF4D4D:t=5", _t("CLASSIFIED", 52, "0xFF4D4D", tx + 22, "h-178")]
    if n == 4:      # spotlight on the face
        lx = lab_x(720)
        return [_zoom(1.06), g, "eq=brightness=-0.12", f"vignette=angle=PI/6:x0={cx}:y0={cy}",
                f"drawbox=x={lx}:y={cy-70}:w=720:h=150:color=black@0.55:t=fill", f"drawbox=x={lx}:y={cy-70}:w=8:h=150:color={ACC}:t=fill",
                _t(name, 66, "white", lx + 30, cy - 62), _t(role, 34, ACC, lx + 32, cy + 28)]
    if n == 5:      # pop / comic banner
        return [_zoom(1.07), g, "eq=contrast=1.18:saturation=1.35",
                f"drawbox=x=0:y=ih-330:w=1180:h=150:color={ACC}:t=fill", "drawbox=x=0:y=ih-180:w=1000:h=70:color=black:t=fill",
                _t(name, 96, "black", 60, "h-322"), _t(role, 40, ACC, 62, "h-170"),
                "drawbox=x=1180:y=ih-330:w=40:h=150:color=white:t=fill"]
    if n == 6:      # ID card
        return [_zoom(1.05), g, "vignette=angle=PI/5", "drawbox=x=1230:y=640:w=600:h=320:color=white@0.93:t=fill",
                f"drawbox=x=1230:y=640:w=600:h=70:color={ACC}:t=fill", _t("IDENTITY CARD", 36, "black", 1256, 654),
                _t("NAME", 22, "0x444444", 1256, 730), _t(name, 52, "black", 1256, 756),
                _t("ROLE", 22, "0x444444", 1256, 836), _t(role, 34, "black", 1256, 862), _t("No. 0471-A", 24, "0x888888", 1650, 922)]
    if n == 7:      # surveillance HUD (fits Eagle Eye)
        L = 70; t = 6; lx = lab_x(700)
        br = [f"drawbox=x={fx}:y={fy}:w={L}:h={t}:color={G}:t=fill", f"drawbox=x={fx}:y={fy}:w={t}:h={L}:color={G}:t=fill",
              f"drawbox=x={fx+fw-L}:y={fy}:w={L}:h={t}:color={G}:t=fill", f"drawbox=x={fx+fw-t}:y={fy}:w={t}:h={L}:color={G}:t=fill",
              f"drawbox=x={fx}:y={fy+fh-t}:w={L}:h={t}:color={G}:t=fill", f"drawbox=x={fx}:y={fy+fh-L}:w={t}:h={L}:color={G}:t=fill",
              f"drawbox=x={fx+fw-L}:y={fy+fh-t}:w={L}:h={t}:color={G}:t=fill", f"drawbox=x={fx+fw-t}:y={fy+fh-L}:w={t}:h={L}:color={G}:t=fill",
              f"drawbox=x={cx-2}:y={fy-40}:w=4:h=40:color={G}@0.8:t=fill", f"drawbox=x={cx-2}:y={fy+fh}:w=4:h=40:color={G}@0.8:t=fill"]
        return [_zoom(1.05), g, "colorbalance=gs=0.06:bs=0.04,eq=saturation=0.8", "vignette=angle=PI/4"] + br + [
            _t("TARGET IDENTIFIED", 34, G, 70, 70), _t("MATCH 99.2%", 28, G, 70, 118),
            f"drawbox=x={lx}:y={cy-60}:w=700:h=150:color=black@0.6:t=fill", f"drawbox=x={lx}:y={cy-60}:w=6:h=150:color={G}:t=fill",
            _t(name, 62, "white", lx + 30, cy - 52), _t(role, 32, G, lx + 32, cy + 34)]
    if n == 8:      # split screen (text panel opposite the face)
        px = 0 if left_panel else 1080; tx = px + 70; bar = px + 834 if left_panel else px
        return [_zoom(1.05), g, f"drawbox=x={px}:y=0:w=840:h=ih:color=black:t=fill", f"drawbox=x={bar}:y=0:w=6:h=ih:color={ACC}:t=fill",
                _t(first, 120, "white", tx, 330), _t(last, 120, ACC, tx, 460), f"drawbox=x={tx}:y=620:w=260:h=4:color=white@0.7:t=fill",
                _t(role, 42, "white@0.9", tx, 650)]
    if n == 9:      # leader-line label pointing to the face
        bw = 460; go_left = (fx - 60 - bw) >= 40
        bx = fx - 60 - bw if go_left else fx + fw + 60
        edge = fx if go_left else fx + fw
        x1, x2 = (bx + bw, edge) if go_left else (edge, bx)
        return [_zoom(1.06), g, "vignette=angle=PI/5",
                f"drawbox=x={x1}:y={cy-2}:w={x2-x1}:h=4:color={ACC}:t=fill", f"drawbox=x={edge-14}:y={cy-14}:w=28:h=28:color={ACC}:t=fill",
                f"drawbox=x={bx}:y={cy-50}:w={bw}:h=100:color=black@0.62:t=fill", f"drawbox=x={bx}:y={cy-50}:w=6:h=100:color={ACC}:t=fill",
                _t(name, 44, "white", bx + 26, cy - 40), _t(role, 28, ACC, bx + 28, cy + 12)]
    if n == 10:     # cinematic letterbox poster credit
        sp = "   ".join(" ".join(w) for w in name.split(' '))
        return [_zoom(1.06), g, "drawbox=x=0:y=0:w=iw:h=130:color=black:t=fill", "drawbox=x=0:y=ih-230:w=iw:h=230:color=black:t=fill",
                _t(sp, 70, "white", "(w-tw)/2", "h-205"), f"drawbox=x=(iw-300)/2:y=ih-118:w=300:h=3:color={ACC}:t=fill",
                _t(role.upper(), 32, ACC, "(w-tw)/2", "h-95")]
    raise ValueError(n)


NAMES = {1: "lower_third", 2: "center_title", 3: "case_file", 4: "spotlight", 5: "pop_banner", 6: "id_card", 7: "hud_target", 8: "split_screen", 9: "leader_label", 10: "cinema_credit"}


def render(n, src, t, d, name, role, out, face=(1230, 140, 480, 420)):
    png = out + '.png'
    rt._still(src, t, png)
    vf = ",".join(_chain(n, name, role, face, d) + [_fade(d)])
    rt._run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', png, '-vf', vf,
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out])
    os.remove(png)
