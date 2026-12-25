"""Run inside a private job with part-001/clip.mov etc and assembly/review.json."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

gate = Path(__file__).with_name("review_gate.py").resolve()


def require(ok, reason):
    if not ok:
        raise SystemExit("BLOCKED " + reason)


def check(folder, media):
    require((folder / media).is_file() and (folder / "review.json").is_file(),
            f"missing media or review in {folder}")
    result = subprocess.run([sys.executable, gate, "final", media], cwd=folder)
    require(result.returncode == 0, f"review incomplete in {folder}")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def info(path):
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", path]))
    v, a = data["streams"]
    require(v["codec_name"] == "h264" and v["avg_frame_rate"] == "25/1"
            and a["sample_rate"] == "48000", "stream format")
    frames = int(v["nb_frames"])
    require(abs(float(a["duration"]) - frames / 25) < 0.001
            and all(abs(float(s["start_time"])) < 0.001 for s in (v, a)),
            "duration or start offset")
    return frames, (v["width"], v["height"], v["pix_fmt"], v["time_base"],
                    a["channels"], a["codec_name"])


def run():
    mode = sys.argv[1]
    require(mode in ("assemble", "finish"), "use assemble or finish")
    job = json.loads(Path("parts.json").read_text(encoding="utf-8-sig"))
    count = job["count"]
    require(type(count) is int and count > 0, "part count")
    paths = [Path(f"part-{i:03}/clip.mov") for i in range(1, count+1)]
    folder = Path("assembly")
    preview = folder / "review.mp4"
    record = folder / "inputs.json"
    frames = 0
    inputs = {"plan": digest(Path("parts.json"))}
    for path in paths:
        check(path.parent, path.name)
        n, fmt = info(path)
        if frames == 0:
            expected = fmt
        require(fmt == expected and fmt[-1] == "pcm_s16le", "incompatible parts")
        frames += n
        inputs[str(path)] = digest(path)
    require(frames == job["frames"], "timeline length")
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    if mode == "assemble":
        folder.mkdir(exist_ok=True)
        listing = folder / "join.ffconcat"
        listing.write_text("ffconcat version 1.0\n" + "".join(
            f"file '../{p.as_posix()}'\n" for p in paths), encoding="ascii")
        subprocess.run(ff + ["-f", "concat", "-safe", "0", "-i", listing,
                       "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", preview], check=True)
        require(info(preview) == (frames, expected[:-1]+("aac",)), "assembly mismatch")
        inputs["preview"] = digest(preview)
        record.write_text(json.dumps(inputs, indent=2))
        return
    inputs["preview"] = digest(preview)
    require(inputs == json.loads(record.read_text()), "assembly stale")
    check(folder, preview.name)
    # Move the MP4 index up front only after approval. Verify encoded packets and timing.
    out = Path("final.mp4")
    subprocess.run(ff + ["-i", preview, "-c", "copy", "-movflags", "+faststart", out],
                   check=True)
    require(info(out) == info(preview), "final format")
    for stream in ("v", "a"):
        def signature(path):
            return subprocess.check_output(ff + ["-i", path, "-map", "0:"+stream,
                                           "-c", "copy", "-f", "framehash", "-"])
        require(signature(preview) == signature(out), "packet or timing mismatch")
    subprocess.run(ff + ["-i", out, "-f", "null", "-"], check=True)
    print("Verified final.mp4", digest(out))


if __name__ == "__main__":
    run()
