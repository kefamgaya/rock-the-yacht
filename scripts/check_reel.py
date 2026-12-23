#!/usr/bin/env python3
"""Check a local 9:16 reel with sound against the exact 30-second ceiling."""

import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def timing(stream, key, ticks):
    if ticks in stream:
        return int(stream[ticks]) * Fraction(stream["time_base"])
    return Fraction(stream.get(key, "0"))


def check(path, decode):
    if not path.is_file():
        raise ValueError(f"No local file at {path}")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True, stdout=subprocess.PIPE,
    )
    data = json.loads(probe.stdout)
    streams = [s for s in data["streams"] if s["codec_type"] in ("video", "audio")
               and not s.get("disposition", {}).get("attached_pic")]
    videos = [s for s in streams if s["codec_type"] == "video"]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    if not videos:
        raise ValueError("No video track")

    # Compare exact track end times on one timeline, including delayed audio.
    starts = [timing(s, "start_time", "start_pts") for s in streams]
    origin = min(Fraction(data["format"].get("start_time", "0")), *starts)
    durations = [timing(s, "duration", "duration_ts") for s in streams]
    container = Fraction(data["format"]["duration"])
    if min(container, *durations) <= 0:
        raise ValueError("Missing or invalid duration, cannot verify all track ends")
    extent = max(container, *(a + d - origin for a, d in zip(starts, durations)))
    errors = []
    if extent > 30:
        errors.append("exceeds 30.000 s")
    if not audio:
        errors.append("missing audio")

    for v in videos:
        w, h = v["width"], v["height"]
        sar = Fraction(v.get("sample_aspect_ratio", "1:1").replace(":", "/")) or 1
        rotation = next((s["rotation"] for s in v.get("side_data_list", []) if "rotation" in s),
                        v.get("tags", {}).get("rotate", 0))
        if int(rotation) % 180 == 90:
            w, h, sar = h, w, 1 / sar
        if int(rotation) % 90 or Fraction(w, h) * sar != Fraction(9, 16):
            errors.append("expected 9:16 display")
        rate = Fraction(v["avg_frame_rate"] if v.get("avg_frame_rate", "0/0") != "0/0"
                        else v["r_frame_rate"])
        frames = v.get("nb_frames")
        if not frames:
            frames = subprocess.check_output([
                "ffprobe", "-v", "error", "-select_streams", str(v["index"]), "-count_frames",
                "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(path)
            ], text=True).strip()
        if int(frames) <= 0 or rate <= 0:
            errors.append("invalid frame count or rate")
        print(f"{w}x{h} | {v['codec_name']} | {frames} frames | {float(rate):.3f} fps")
    print(f"Audio {', '.join(s['codec_name'] for s in audio) or 'absent'} | "
          f"container {float(container):.6f} s | maximum extent {float(extent):.6f} s")
    if decode:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
                        "-map", "0:V", "-map", "0:a?", "-f", "null", "-"], check=True)
    if errors:
        raise ValueError(", ".join(errors))
    print("PASS" + (" including full decode" if decode else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--decode", action="store_true", help="also decode all video and audio with ffmpeg")
    args = parser.parse_args()
    try:
        check(args.video.resolve(), args.decode)
    except (OSError, ValueError, KeyError, ZeroDivisionError, subprocess.CalledProcessError) as exc:
        sys.exit(f"FAIL  {exc}")
