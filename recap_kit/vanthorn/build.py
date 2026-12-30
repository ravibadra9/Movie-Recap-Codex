"""Vanthorn recap renderer (RECAP_RULES.md section Z).

  python recap_kit/vanthorn/build.py projects/<name>            full render
  python recap_kit/vanthorn/build.py projects/<name> --cards    voice + held character frames only

projects/<name>/project.py holds everything film-specific (start from project_template.py).
Male narrator voice and model are fixed below (Z9); the key comes from ELEVENCHIME_API_KEY. Lines are cached by text.
"""
import hashlib, importlib.util, json, os, re, subprocess, sys, time, wave
import urllib.request as ur
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

KIT = Path(__file__).resolve().parent
ROOT = KIT.parents[1]
sys.path[:0] = [str(KIT), str(KIT / "design")]
from music import bed as music_bed

PROJECT = Path(sys.argv[1]).resolve(strict=True)
CARDS_ONLY = "--cards" in sys.argv
spec = importlib.util.spec_from_file_location("project", PROJECT / "project.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)


def cfg(name, default=None):
    return getattr(P, name, default)


# Narrator: male voice only (RECAP_RULES.md Z9)
MODEL_ID, VOICE_ID = "eleven_v4", "6889b623662160e2caad5daf"
W, H, FPS, SR = 1920, 1080, 25, 48000
PH, BAR = 804, 138                                  # every film picture: same height, equal black bars
OUT, VO = PROJECT / "build", PROJECT / "voiceover"
OUT.mkdir(exist_ok=True)
VO.mkdir(exist_ok=True)
SRC = {"m": cfg("MOVIE")}
if cfg("TRAILER"):
    SRC["t"] = cfg("TRAILER")
for path in SRC.values():
    if not Path(path).is_file():
        sys.exit(f"Source not found: {path}")
GENRE, CHANNEL = cfg("GENRE", 0), cfg("CHANNEL", "Romance Recap Room")
INTRO = ROOT / "recap_kit" / "branding" / "production.mp4"
FONT_DIR = Path("C:/Windows/Fonts")


def font(names, size):
    for n in names:
        for f in (FONT_DIR / n, Path("/usr/share/fonts/truetype/dejavu") / n):
            if f.is_file():
                return ImageFont.truetype(str(f), size)
    return ImageFont.load_default(size)


SERIF = ("georgiai.ttf", "DejaVuSerif-Italic.ttf", "DejaVuSerif.ttf")
SANS, BOLD = ("segoeui.ttf", "DejaVuSans.ttf"), ("segoeuib.ttf", "DejaVuSans-Bold.ttf")


def run(*args):
    return subprocess.check_output(["ffmpeg", "-loglevel", "error", *map(str, args)])


def audio(path, af="anull"):
    return np.frombuffer(run("-i", path, "-af", af, "-f", "f32le", "-ar", SR, "-ac", "1", "-"), np.float32)


TRIM = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"


def tts(text):
    path = VO / (hashlib.sha1(text.encode()).hexdigest()[:12] + ".mp3")
    if path.exists():
        return path, 0
    key, voice = os.getenv("ELEVENCHIME_API_KEY"), os.getenv("ELEVENCHIME_VOICE_ID") or VOICE_ID
    if not key:
        sys.exit("Set ELEVENCHIME_API_KEY in the environment")
    time.sleep(3)
    body = dict(provider="elevenlabs", model_id=MODEL_ID, voice_id=voice, text=text, stability=.52, similarity_boost=.8, style=.45, speed=1.0)
    req = ur.Request("https://elevenchimetts.com/api/tts", json.dumps(body).encode(), {"x-api-key": key, "Content-Type": "application/json"})
    for attempt in range(8):
        try:
            d = json.load(ur.urlopen(req, timeout=300))
            break
        except ur.HTTPError as e:
            if e.code != 429 or attempt == 7:
                raise
            time.sleep(20 + 10 * attempt)
    if not d.get("success"):
        sys.exit("Voice failed: " + str(d.get("msg"))[:200])
    ur.urlretrieve(d["audio_url"], path)
    return path, d.get("cost") or 0


HOOK, STORY, OPEN = P.HOOK, P.STORY, P.OPEN
SPOILER = cfg("SPOILER", "Spoilers ahead. Let's begin.")
SUBSCRIBE = cfg("SUBSCRIBE", f"Subscribe to {CHANNEL} for more stories like this.")
DISCLAIMER = cfg("DISCLAIMER", "This video is a movie recap with our own narration and commentary. All film footage, characters and music "
                 "belong to their respective owners. We do not claim ownership of the original film. Please support the official release.")
lines = [h[0] for h in HOOK] + [s[0] for s in STORY]
voiced = []
for n, text in enumerate(lines):
    voiced.append(tts(text))
    if n % 20 == 19:
        print(f"voice {n + 1}/{len(lines)}", flush=True)
print("voice credits", sum(c for _, c in voiced), flush=True)
clips_audio = [audio(p, TRIM) for p, _ in voiced]


# ---------- source picture area ----------
def picture_area(path):
    """Active picture (no black bars), minus a bottom watermark strip, centre-cut to the 1920x804 shape."""
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                               "stream=width,height:format=duration", "-of", "json", path]))
    sw, sh, total = info["streams"][0]["width"], info["streams"][0]["height"], float(info["format"]["duration"])
    found = []
    for k in range(1, 9):
        log = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(total * k / 10), "-i", path, "-t", "1", "-vf", "cropdetect=24:2:0", "-f", "null", "-"],
                             capture_output=True, text=True, errors="replace").stderr
        m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", log)
        if m:
            found.append(tuple(map(int, m[-1])))
    w, h, x, y = max(found, key=lambda c: c[0] * c[1]) if found else (sw, sh, 0, 0)
    h = int(h * (1 - cfg("WATERMARK", 0.07))) // 2 * 2
    cw = min(w, int(h * W / PH) // 2 * 2)
    ch = min(h, int(cw * PH / W) // 2 * 2)
    return x, y, w, cw, ch


AREA = {k: picture_area(v) for k, v in SRC.items()}
faces = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def luma_gamma(src, at):
    x, y, w, cw, ch = AREA[src]
    raw = run("-ss", at, "-i", SRC[src], "-frames:v", "1", "-vf", f"crop={w}:{ch}:{x}:{y}", "-f", "rawvideo", "-pix_fmt", "gray", "-")
    g = np.frombuffer(raw, np.uint8).reshape(ch, w)
    mean = g.mean()
    return g, 1.0 if mean > 60 else min(1.55, 1.0 + (60 - mean) / 70)


def vf(cw, ch, x, y, gamma):
    return (f"crop={cw}:{ch}:{x}:{y},fps={FPS},scale={W}:{PH}:flags=lanczos,eq=gamma={gamma:.2f}:saturation=1.05,"
            f"pad={W}:{H}:0:{BAR}")


def footage(src, at, dur):
    x, y, w, cw, ch = AREA[src]
    g, gamma = luma_gamma(src, at + dur / 2)
    found = faces.detectMultiScale(cv2.equalizeHist(g), 1.1, 5, minSize=(60, 60))
    cx = w / 2
    if len(found):
        fx, _, fw, _ = max(found, key=lambda f: f[2])
        cx = fx + fw / 2
    left = x + int(min(max(cx - cw / 2, 0), w - cw))
    raw = run("-ss", at, "-i", SRC[src], "-frames:v", int(round(dur * FPS)) + 2, "-vf", vf(cw, ch, left, y, gamma), "-f", "rawvideo", "-pix_fmt", "rgb24", "-")
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def original(lo, hi):
    """Film cut with its own sound."""
    x, y, w, cw, ch = AREA["m"]
    d = hi - lo
    _, gamma = luma_gamma("m", lo + d / 2)
    raw = run("-ss", lo, "-t", d, "-i", SRC["m"], "-an", "-vf", vf(cw, ch, x + (w - cw) // 2, y, gamma), "-f", "rawvideo", "-pix_fmt", "rgb24", "-")
    sig = run("-ss", lo, "-t", d, "-i", SRC["m"], "-vn", "-af", f"afade=t=in:d=0.1,afade=t=out:st={d - 0.15:.2f}:d=0.15", "-f", "f32le", "-ar", SR, "-ac", "1", "-")
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3), np.frombuffer(sig, np.float32)


# ---------- design screens ----------
still = OUT / "still.jpg"
still_src, still_at = cfg("STILL", ("m", OPEN[0][1][0][0] + 1))
x0_, y0_, w_, cw_, ch_ = AREA[still_src]
run("-y", "-ss", still_at, "-i", SRC[still_src], "-frames:v", "1", "-vf",
    f"crop={cw_}:{ch_}:{x0_ + (w_ - cw_) // 2}:{y0_},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", still)
import press

FILM = cfg("TITLE", "Untitled")
press.page.evaluate("a=>Object.assign(genres[a.g],{film:a.film,channel:a.channel})", dict(g=GENRE, film=FILM, channel=CHANNEL))


def render(design, name, js=None, alpha=False):
    path = str(OUT / f"ov_{name}.png")
    press.paint(f"""'<div style="transform-origin:0 0;transform:scale(1.2)">'+{design}(genres[{GENRE}])+'</div>'""", W, H, path.replace(".png", ".jpg"))
    press.page.evaluate("u=>document.querySelectorAll('.film').forEach(e=>e.style.backgroundImage=`url(${u})`)", still.as_uri())
    if js:
        press.page.evaluate(js)
    if alpha:
        press.page.evaluate("""()=>{for(const e of [document.documentElement,document.body,document.querySelector('section')]){e.style.background='transparent'}
document.querySelectorAll('.film,.grain').forEach(e=>e.remove())}""")
    press.page.wait_for_timeout(250)
    press.page.screenshot(path=path, type="png", omit_background=alpha)
    return Image.open(path).convert("RGBA" if alpha else "RGB")


def box(sel):
    r = press.page.evaluate("s=>{const q=document.querySelector(s).getBoundingClientRect();return [q.x,q.y,q.right,q.bottom]}", sel)
    return tuple(int(round(v)) for v in r)


def setter(pairs):
    return "()=>{for(const [s,h] of " + json.dumps(pairs) + "){const e=document.querySelector(s); if(e) e.innerHTML=h;}}"


def lift(img):
    moved = Image.new("RGBA", (W, H))
    moved.paste(img, (0, -130))
    return moved


screens = {}
menu = render("design[7]", "menu", setter([[".menutitle", "IN THIS CHANNEL"]]))
screens["menu"] = screens["open"] = (menu, box(".movie"))
tags = sorted({r[2] for r in STORY if r[2]})
for n, (tag, text) in enumerate(cfg("PANELS", {}).items()):
    shot = render("design[2]", f"panel{n}", setter([[".kicker", text["kicker"]], [".subject", text["subject"]], [".explain", text["explain"]],
                                                   [".network span", cfg("NETWORK", "RECAP  /  COMMENTARY")]]))
    screens[tag] = (shot, box(".screen"))
words_ = FILM.split()
title_html = cfg("TITLE_HTML", f"<span>{' '.join(words_[:-1]) or FILM}</span><em>{words_[-1] if len(words_) > 1 else ''}</em>")
ending = render("design[9]", "ending", setter([[".questionEnd", cfg("END_QUESTION", "What would you have done?")]]))
spoiler = render("design[0]", "spoiler", setter([[".warning", "Let&rsquo;s begin."]]))
overlays = {
    "title": render("design[1]", "title", setter([[".headline", title_html], [".tag", cfg("TAGLINE", "A MOVIE RECAP")]]), alpha=True),
    "logo": render("design[4]", "logo", "()=>document.querySelectorAll('.loc,.fade').forEach(e=>e.remove())", alpha=True),
}
for n, tag in enumerate(t for t in tags if t.startswith("ch:")):
    head, title = tag[3:].split("|")
    overlays[tag] = lift(render("design[4]", f"ch{n}", "()=>{document.querySelectorAll('.id').forEach(e=>e.remove());document.querySelector('.pre').textContent="
                                + json.dumps(head) + ";document.querySelector('.where').textContent=" + json.dumps(title) + "}", alpha=True))
disc, words = [], DISCLAIMER.split()
for i in range(25):
    n = round(len(words) * i / 24)
    html = "<span>" + " ".join(words[:n]) + "</span> <span style='opacity:.3'>" + " ".join(words[n:]) + "</span>"
    disc.append(render("design[0]", f"disc{i:02d}", "()=>{document.querySelector('.warn').textContent='Disclaimer';document.querySelector('.eyebrow').textContent='PLEASE NOTE';"
                       "const e=document.querySelector('.warning');e.style.maxWidth='1100px';e.style.margin='0 auto';e.innerHTML=" + json.dumps(html) + "}"))
press.finish()

pill_sub = Image.new("RGBA", (W, H))
_d = ImageDraw.Draw(pill_sub)
_label = f"Subscribe  -  {CHANNEL}"
_f = font(BOLD, 28)
_width = int(_f.getlength(_label)) + 80
_d.rounded_rectangle([1860 - _width, BAR + PH - 140, 1860, BAR + PH - 50], 45, fill=(255, 231, 219, 240))
_d.text((1860 - _width // 2, BAR + PH - 95), _label, font=_f, fill=(40, 16, 30), anchor="mm")

# ---------- timeline ----------
dfast = OUT / "disclaimer_3x.wav"
run("-y", "-i", tts(DISCLAIMER)[0], "-af", TRIM + ",atempo=3.0,apad=pad_dur=0.4", "-ar", SR, "-ac", "2", dfast)
D = len(audio(dfast)) / SR
shots, voices, scene = [], [], []      # shots: (start, dur, kind, data, tag)
t = D


def narrate(idx, sources, tag):
    global t
    sig = clips_audio[idx]
    dur = len(sig) / SR + 0.28
    voices.append((t + 0.1, sig))
    if tag and tag.startswith("freeze:"):
        shots.append((t, dur, "freeze", sources[0], tag[7:]))
    else:
        n = max(1, int(np.ceil(dur / 2.9)))
        n = max(n, min(len(sources), int(dur / 1.3)))
        for k in range(n):
            src, at = sources[k % len(sources)]
            at += 3.2 * (k // len(sources))
            shots.append((t + dur * k / n, dur / n, "clip", (src, at), tag))
    t += dur


def card(kind, dur, data=None, tag=None):
    global t
    shots.append((t, dur, kind, data, tag))
    t += dur


open_at = t
for kind, items in OPEN:
    if kind == "voice":
        for i in items:
            narrate(i, HOOK[i][1], None)
        continue
    for lo, hi in items:
        video, sig = original(lo, hi)
        scene.append((t, video, sig))
        card("scene", len(video) / FPS, len(scene) - 1)
spoiler_sig = audio(tts(SPOILER)[0], TRIM)
spoiler_at = t
card("spoiler", len(spoiler_sig) / SR + 1.0)
intro_at = t
intro = np.frombuffer(run("-i", INTRO, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"), np.uint8).reshape(-1, H, W, 3)
card("intro", len(intro) / FPS)
INTRO_END = t
card("clip", 3.0, cfg("TITLE_SHOT", ("m", OPEN[0][1][0][0])), "title")
for i, (_, sources, tag) in enumerate(STORY):
    narrate(len(HOOK) + i, sources, tag or "logo")
card("ending", 8.0)
TOTAL = t
DIPS = (spoiler_at, intro_at, INTRO_END, INTRO_END + 3.0)
print("total", round(TOTAL, 1), "seconds,", len(shots), "shots", flush=True)

spans = {}
for start, dur, kind, data, tag in shots:
    if tag and kind == "clip":
        a, b = spans.get(tag, (start, start + dur))
        spans[tag] = (min(a, start), max(b, start + dur))


def ease(v):
    v = min(max(v, 0.0), 1.0)
    return v * v * (3 - 2 * v)


def zoom(im, z):
    z = max(z, 1.0)
    cw, ch = W / z, H / z
    x, y = (W - cw) / 2, (H - ch) * 0.4
    return im.resize((W, H), Image.BICUBIC, box=(x, y, x + cw, y + ch))


def zoom_picture(im, z):
    z = max(z, 1.0)
    cw, ch = W / z, PH / z
    x, y = (W - cw) / 2, BAR + (PH - ch) * 0.4
    out = Image.new("RGB", (W, H))
    out.paste(im.resize((W, PH), Image.BICUBIC, box=(x, y, x + cw, y + ch)), (0, BAR))
    return out


def over(base, ov, a):
    if a <= 0:
        return base
    layer = ov.copy()
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    out = base.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB")


def layout(name, frame, local, span):
    """Film shrinks into the design window while the left menu and bottom bar slide in, then expands back."""
    screen, b = screens[name]
    k = min(ease(local / 0.7), ease((span - local) / 0.6))
    if k <= 0.001:
        return frame
    im = screen.copy()
    if k < 0.999:
        im = Image.blend(Image.new("RGB", (W, H), screen.getpixel((W - 4, 4))), screen.filter(ImageFilter.GaussianBlur(26)), 0.25)
        x0, y0, x1, y1 = b
        left = ease((local - 0.15) / 0.6) * ease((span - local) / 0.5)
        low = ease((local - 0.3) / 0.6) * ease((span - local) / 0.5)
        im.paste(screen.crop((0, 0, x0, y1)), (int(-(1 - left) * x0), 0))
        im.paste(screen.crop((0, y1, W, H)), (0, y1 + int((1 - low) * (H - y1))))
    mix_ = lambda p, q: [int(u + (v - u) * k) for u, v in zip(p, q)]
    cur = mix_((0, BAR, W, BAR + PH), b)
    side = (W - PH * (b[2] - b[0]) / (b[3] - b[1])) / 2
    source = mix_((0, BAR, W, BAR + PH), (side, BAR, W - side, BAR + PH))
    if k < 0.3:
        im.paste((0, 0, 0), (0, 0, W, BAR))
        im.paste((0, 0, 0), (0, BAR + PH, W, H))
    im.paste(frame.crop(tuple(source)).resize((cur[2] - cur[0], cur[3] - cur[1]), Image.BICUBIC), (cur[0], cur[1]))
    return im


def intro_card(src, at, label):
    """Held frame with name and role beside the face. FACE_BOXES={second:(x,y,w,h)} overrides the face finder."""
    base = Image.fromarray(footage(src, at, 0.2)[0])
    found = faces.detectMultiScale(cv2.cvtColor(np.array(base), cv2.COLOR_RGB2GRAY), 1.1, 5, minSize=(150, 150))
    fx, fy, fw, fh = max(found, key=lambda f: f[2]) if len(found) else (760, 250, 400, 400)
    fx, fy, fw, fh = cfg("FACE_BOXES", {}).get(at, (fx, fy, fw, fh))
    name, role = label.split("|")
    big, small = font(SERIF, 72), font(SANS, 34)
    width = int(max(big.getlength(name), small.getlength(role)))
    right = W - (fx + fw) > width + 200
    tx = fx + fw + 130 if right else max(80, fx - 130 - width)
    ty = int(min(max(fy + fh * 0.2, BAR + 110), BAR + PH - 130))
    shade = Image.new("RGBA", (W, H))
    ImageDraw.Draw(shade).rounded_rectangle([tx - 40, ty - 70, tx + width + 40, ty + 100], 24, fill=(14, 8, 12, 150))
    card_ = base.convert("RGBA")
    card_.alpha_composite(shade.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(card_)
    start = (fx + fw - 10, fy + fh // 2) if right else (fx + 10, fy + fh // 2)
    end = (tx - 24, ty) if right else (tx + width + 24, ty)
    d.line([start, end], fill=(255, 211, 196), width=3)
    d.ellipse([start[0] - 7, start[1] - 7, start[0] + 7, start[1] + 7], fill=(255, 211, 196))
    d.text((tx, ty - 8), name, font=big, fill="white", anchor="ls")
    d.text((tx, ty + 30), role, font=small, fill=(255, 211, 196), anchor="ls")
    return over(card_.convert("RGB"), overlays["logo"], 1.0)


if CARDS_ONLY:
    held = [s for s in shots if s[2] == "freeze"]
    grid = Image.new("RGB", (1920, 360 * max(1, (len(held) + 2) // 3)))
    for n, s_ in enumerate(held):
        grid.paste(intro_card(*s_[3], s_[4]).resize((640, 360)), ((n % 3) * 640, (n // 3) * 360))
    grid.save(OUT / "intro_cards.jpg")
    sys.exit(0)


def frames():
    for start, dur, kind, data, tag in shots:
        first, last = int(round(start * FPS)), int(round((start + dur) * FPS))
        clip = footage(*data, dur) if kind == "clip" else None
        held = intro_card(*data, tag) if kind == "freeze" else None
        for i in range(first, last):
            now = i / FPS
            local = now - start
            if kind == "freeze":
                im = zoom_picture(held, 1 + 0.02 * local / dur)
            elif kind == "spoiler":
                im = zoom(spoiler, 1 + 0.03 * local / dur)
            elif kind == "intro":
                im = Image.fromarray(intro[min(i - first, len(intro) - 1)])
            elif kind == "ending":
                im = Image.blend(Image.new("RGB", (W, H)), zoom(ending, 1 + 0.03 * local / dur), min(ease(local / 0.4), ease((dur - local) / 0.7)))
            elif kind == "scene":
                video = scene[data][1]
                im = over(Image.fromarray(video[min(i - first, len(video) - 1)]), overlays["logo"], 1.0)
                if now - open_at < 7.0:
                    im = layout("open", im, now - open_at, 7.0)
            else:
                im = zoom_picture(Image.fromarray(clip[min(i - first, len(clip) - 1)]), 1 + 0.045 * local / dur)
                if tag in screens:
                    a, b = spans[tag]
                    im = layout(tag, im, now - a, b - a)
                elif tag == "title":
                    im = over(im, overlays["title"], min(ease(local / 0.5), ease((dur - local) / 0.3)))
                    pen = ImageDraw.Draw(im)
                    pen.rectangle([0, 0, W, BAR - 1], fill=(0, 0, 0))
                    pen.rectangle([0, BAR + PH, W, H], fill=(0, 0, 0))
                    im = over(im, overlays["logo"], 1.0)
                elif tag:
                    im = over(im, overlays["logo"], 1.0)
                    if tag.startswith("ch:"):
                        a = spans[tag][0]
                        im = over(im, overlays[tag], min(ease((now - a) / 0.4), ease((a + 3.5 - now) / 0.4)))
                    elif tag == "subscribe":
                        a = spans[tag][0]
                        im = over(im, pill_sub, min(ease((now - a - 0.4) / 0.3), ease((a + 3.2 - now) / 0.3)))
            gap = min(abs(now - b) for b in DIPS)
            if gap < 0.5:
                im = Image.blend(Image.new("RGB", (W, H)), im, ease(gap / 0.5))
            yield im


def disclaimer_frames():
    for i in range(int(round(D * FPS))):
        now = i / FPS
        im = disc[min(24, int(24 * now / max(D - 0.4, 0.1)))]
        yield Image.blend(Image.new("RGB", (W, H)), im, min(ease(now / 0.2), ease((D - now) / 0.2)))


# ---------- sound ----------
mix = np.zeros(int(TOTAL * SR) + SR)


def add(sig, at, gain=1.0):
    k = int(at * SR)
    n = min(len(sig), len(mix) - k)
    mix[k:k + n] += sig[:n] * gain


add(audio(dfast), 0)
for at, sig in voices:
    add(sig, at, 0.92 / max(0.3, np.abs(sig).max()))
for at, video, sig in scene:
    add(sig, at, 0.75 / max(0.12, np.abs(sig).max()))
add(spoiler_sig, spoiler_at + 0.4, 0.92 / max(0.3, np.abs(spoiler_sig).max()))
mix[int(intro_at * SR):int(INTRO_END * SR)] = 0
sub = audio(tts(SUBSCRIBE)[0], TRIM)
ident = audio(INTRO)
duck = np.ones(len(ident))
duck[int(1.6 * SR):int(1.6 * SR) + len(sub)] = 0.35
add(ident * np.convolve(duck, np.ones(4800) / 4800, mode="same"), intro_at)
add(sub, intro_at + 1.6, 0.92 / max(0.3, np.abs(sub).max()))
level = np.full(len(mix), 0.20)


def quieten(start, end, value):
    a_, b_ = max(0, int((start - 0.2) * SR)), min(len(level), int((end + 0.2) * SR))
    level[a_:b_] = np.minimum(level[a_:b_], value)


quieten(0, D, 0.07)
for at, sig in voices:
    quieten(at, at + len(sig) / SR, 0.085)
for at, video, sig in scene:
    quieten(at, at + len(video) / FPS, 0.06)
quieten(spoiler_at, intro_at, 0.08)
quieten(intro_at, INTRO_END, 0.0)
level = np.convolve(level, np.ones(12000) / 12000, mode="same")
when = np.arange(len(level)) / SR
level *= np.where(when < intro_at, np.clip((intro_at - when) / 1.5, 0, 1), np.clip((when - INTRO_END + 0.2) / 2.0, 0, 1))
loop = music_bed(64.0, cfg("MUSIC", "romance"))
track = np.tile(loop, int(len(mix) / len(loop)) + 1)[:len(mix)]
mix += track * level * np.clip(when / 1.5, 0, 1) * np.clip((TOTAL - when) / 3, 0, 1)
mix = np.clip(mix[:int(TOTAL * SR)], -0.98, 0.98)
with wave.open(str(OUT / "mix.wav"), "wb") as out_wav:
    out_wav.setnchannels(1)
    out_wav.setsampwidth(2)
    out_wav.setframerate(SR)
    out_wav.writeframes((mix * 32767).astype(np.int16).tobytes())

# ---------- encode ----------
final = PROJECT / cfg("OUTPUT", "recap.mp4")
nvenc = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=640x360:d=0.2", "-c:v", "h264_nvenc", "-f", "null", "-"], capture_output=True).returncode == 0
codec = ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "21", "-b:v", "0"] if nvenc else ["-c:v", "libx264", "-preset", "medium", "-crf", "20"]
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", str(OUT / "mix.wav"), "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", *codec, "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2", "-shortest", "-movflags", "+faststart", str(final)], stdin=subprocess.PIPE)
done = 0
for gen in (disclaimer_frames(), frames()):
    for im in gen:
        enc.stdin.write(im.tobytes())
        done += 1
        if done % 1500 == 0:
            print(f"render {100 * done / (TOTAL * FPS):.0f}%", flush=True)
enc.stdin.close()
if enc.wait():
    sys.exit("Encoding failed")

# ---------- audit sheets: one frame per shot (not a substitute for the reviews in sections R and S) ----------
mids = [("disc", D * 0.6)] + [(s[2] + (f":{s[3][1]}" if s[2] in ("clip", "freeze") else ""), s[0] + s[1] * 0.6) for s in shots]
for page_no in range((len(mids) + 95) // 96):
    part = mids[page_no * 96:(page_no + 1) * 96]
    sheet = Image.new("RGB", (1920, 180 * ((len(part) + 5) // 6)))
    for n, (label, at) in enumerate(part):
        raw = run("-ss", f"{at:.2f}", "-i", final, "-frames:v", "1", "-vf", "scale=320:180", "-f", "rawvideo", "-pix_fmt", "rgb24", "-")
        im = Image.frombytes("RGB", (320, 180), raw)
        ImageDraw.Draw(im).text((4, 2), f"{int(at // 60)}:{at % 60:04.1f} {label}", fill="yellow")
        sheet.paste(im, ((n % 6) * 320, (n // 6) * 180))
    sheet.save(OUT / f"audit{page_no + 1}.jpg", quality=88)
(OUT / "plan.json").write_text(json.dumps([[round(s[0], 2), round(s[1], 2), s[2], s[3], s[4]] for s in shots]))
print("done", final, flush=True)
