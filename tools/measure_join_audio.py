"""Measure audio continuity across cuts when MM-Air Movie Maker joins takes.

Makes N short takes whose 440 Hz sine continues in phase from take to take, runs the real
movie.stitch (tests/movie_join_audio_stitch.ai, built by the caller) in each audio join mode and
reports, per mode: audio and video length, the largest deviation from an ideal sine in a window
around every cut, and the same deviation away from the cuts (the encoder noise floor).
Usage: python measure_join_audio.py FFMPEG_DIR STITCH_EXE SCRATCH_DIR [variant] [clips] [clip_seconds]
variant: exact (audio length = video length) | short (audio 40 ms short) | long (audio 40 ms long)
         | noaudio (middle take has no audio track)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

ffdir, exe, work = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
variant = sys.argv[4] if len(sys.argv) > 4 else "exact"
clips = int(sys.argv[5]) if len(sys.argv) > 5 else 3
clip_s = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
fps, rate, freq = 24, 48000, 440.0
ff = str(ffdir / "ffmpeg.exe")
fp = str(ffdir / "ffprobe.exe")
work.mkdir(parents=True, exist_ok=True)
env = dict(os.environ)
env["PATH"] = str(ffdir) + os.pathsep + env["PATH"]


def run(*args):
    subprocess.run([ff, "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


audio_len = {"exact": clip_s, "short": clip_s - 0.04, "long": clip_s + 0.04, "noaudio": clip_s}[variant]
sources = []
for i in range(clips):
    clip = work / f"{variant}-src{i}.mp4"
    t0 = i * clip_s
    vid = ["-f", "lavfi", "-i", f"color=c=gray:s=320x240:r={fps}:d={clip_s}"]
    if variant == "noaudio" and i == clips // 2:
        run(*vid, "-c:v", "libx264", "-pix_fmt", "yuv420p", clip)
    else:
        run(*vid, "-f", "lavfi", "-i",
            f"aevalsrc=0.5*sin(2*PI*{freq}*(t+{t0}))|0.5*sin(2*PI*{freq}*(t+{t0})):s={rate}:d={audio_len}:c=stereo",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", clip)
    sources.append(clip)


def probe(path, stream):
    p = subprocess.run([fp, "-v", "error", "-select_streams", stream, "-show_entries", "stream=duration,nb_frames",
                        "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)["streams"][0]


def analyse(mode, path):
    raw = work / f"{variant}-{mode}.f32"
    run("-i", path, "-vn", "-af", "pan=mono|c0=c0", "-f", "f32le", "-ar", rate, raw)
    x = np.fromfile(raw, dtype="<f4")
    # Error against the ideal continuous sine: AAC noise is about 0.01, a gap or dip is far larger.
    res = np.abs(x - 0.5 * np.sin(2 * np.pi * freq * np.arange(len(x)) / rate))
    per = int(round(clip_s * rate))
    cuts, mask = [], np.ones(len(res), bool)
    mask[:3000] = False
    mask[-3000:] = False
    for k in range(1, clips):
        centre = k * per
        win = slice(max(centre - 300, 0), centre + 300)
        cuts.append(round(float(res[win].max()), 3))
        mask[max(centre - 2400, 0):centre + 2400] = False
    v, a = probe(path, "v:0"), probe(path, "a:0")
    print(f"{variant:8s} {mode:11s} audio={float(a['duration']):.4f}s video={float(v['duration']):.4f}s "
          f"frames={v['nb_frames']} samples={len(x)} (ideal {clips * per}) "
          f"cut_err={cuts} away_from_cuts_max={float(res[mask].max()):.3f}")


for mode in ("legacy", "continuous", "softcut"):
    out = work / f"{variant}-{mode}.mp4"
    if out.exists():
        out.unlink()
    e = dict(env)
    e["MM_AIR_MOVIE_AUDIO_JOIN"] = mode
    r = subprocess.run([str(exe), str(out), str(work / "scratch"), str(clip_s), *map(str, sources)],
                       env=e, capture_output=True, text=True)
    if r.returncode != 0:
        print(mode, "FAILED", r.stdout, r.stderr)
        continue
    analyse(mode, out)
