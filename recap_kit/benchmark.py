"""Offline synthetic test. No source film, network, TTS or review approvals."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import recap_tools as rt
from parts import info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=120, choices=range(3, 121), metavar="3..120")
    seconds = parser.parse_args().seconds
    base = Path(__file__).resolve().parents[1] / "projects"
    base.mkdir(exist_ok=True)
    if shutil.disk_usage(base).free < 1024**3:
        sys.exit("Need 1 GiB of free workspace for benchmark")
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    with tempfile.TemporaryDirectory(dir=base, prefix="benchmark-") as folder:
        source = Path(folder) / "synthetic source.mp4"
        part = Path(folder) / "clip.mov"
        preview = Path(folder) / "preview.mp4"
        rt._run(ff + ["-f", "lavfi", "-i", "testsrc2=s=1280x720:r=25:d=3",
                      "-vf", rt.base_vf(False) + "," + rt.grade_vf(),
                      *rt.ENC, "-pix_fmt", "yuv420p", str(source)])
        rt.intro_card(str(source), 0, 1, "Test", "Font check",
                      str(Path(folder) / "font.mp4"), grade=False, face=(300, 300, 200, 200))
        filters = ",".join([rt.watermark_vf(), rt.disclaimer_vf(), rt.subscribe_vf(seconds / 2)])
        print("Encoding", seconds, "seconds with", rt.ENC[1], flush=True)
        start = time.monotonic()
        rt._run(ff + ["-stream_loop", "-1", "-i", str(source), "-f", "lavfi",
                      "-i", "anullsrc=r=48000:cl=stereo", "-t", str(seconds),
                      "-vf", filters, *rt.ENC, "-g", "75", "-pix_fmt", "yuv420p",
                      "-c:a", "pcm_s16le", str(part)])
        elapsed = time.monotonic() - start
        subprocess.run(ff + ["-i", part, "-c:v", "copy", "-c:a", "aac",
                             "-movflags", "+faststart", preview], check=True)
        for path, codec in [(part, "pcm_s16le"), (preview, "aac")]:
            frames, fmt = info(path)
            if frames != seconds * 25 or fmt[:3] != (1920, 1080, "yuv420p") or fmt[-1] != codec:
                sys.exit("Unexpected streams or frame count")
        subprocess.run(ff + ["-threads", "2", "-i", preview, "-f", "null", "-"], check=True)
        stats = dict(encoder=rt.ENC[1], low_ram=rt.LOW_RAM, frames=frames,
                     encode_seconds=round(elapsed, 2), encode_fps=round(frames / elapsed, 2),
                     logical_cpus=os.cpu_count(), decode="passed")
        if sys.platform.startswith("linux"):
            import resource
            stats["peak_child_MiB"] = round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024)
            for key in ("cpu.max", "memory.max"):
                limit = Path("/sys/fs/cgroup") / key
                if limit.is_file():
                    stats[key] = limit.read_text().strip()
        print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
