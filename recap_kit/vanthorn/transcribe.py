import sys, json, time
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
def run(dev, ct):
    m = WhisperModel("medium.en", device=dev, compute_type=ct, local_files_only=True)
    segs, info = m.transcribe(src, vad_filter=True, beam_size=2, condition_on_previous_text=False)
    rows, t0, last = [], time.time(), 0
    for s in segs:
        rows.append([round(s.start, 2), round(s.end, 2), s.text.strip()])
        if s.end - last > 600:
            last = s.end
            print(f"{100*s.end/info.duration:.0f}% after {time.time()-t0:.0f}s on {dev}", flush=True)
    json.dump(rows, open(out, "w", encoding="utf-8"))
    open(out.replace(".json", ".txt"), "w", encoding="utf-8").write("\n".join(f"{int(a//60)}:{a%60:04.1f} {t}" for a, b, t in rows))
    print("done", len(rows), dev)
try:
    run("cuda", "int8_float16")
except Exception as e:
    print("gpu failed:", str(e)[:200], flush=True)
    run("cpu", "int8")
