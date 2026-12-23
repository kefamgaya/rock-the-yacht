#!/usr/bin/env python3
"""Print a read-only, recursive JSON inventory of local video files."""

import argparse
import hashlib
import json
import shutil
import stat
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


EXTENSIONS = set("""
    .3gp .3g2 .avi .dv .flv .insv .m2ts .m4v .mkv .mov .mp4 .mpe .mpeg .mpg
    .mts .mxf .ogv .ts .vob .webm .wmv
""".split())
FIELDS = (
    "stream=codec_type,width,height,duration,avg_frame_rate,r_frame_rate,nb_read_packets"
    ":stream_disposition=attached_pic:stream_side_data=rotation:stream_tags=rotate:format=duration"
)
EMPTY = dict(duration_seconds=None, width=None, height=None, rotation_degrees=None,
             fps=None, has_audio=None)


def videos(folder, root, errors):
    """Skip links, devices and named pipes. Keep scanning after inaccessible folders."""
    try:
        entries = list(folder.iterdir())
    except OSError:
        errors.append(dict(path=folder.relative_to(root).as_posix(), error="unreadable_directory"))
        return
    for path in entries:
        try:
            mode = path.lstat().st_mode
        except OSError:
            errors.append(dict(path=path.relative_to(root).as_posix(), error="unreadable_entry"))
            continue
        if stat.S_ISDIR(mode):
            yield from videos(path, root, errors)
        elif stat.S_ISREG(mode) and path.suffix.lower() in EXTENSIONS:
            yield path


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def positive(*values):
    for value in values:
        try:
            number = Fraction(value)
        except (TypeError, ValueError, ZeroDivisionError):
            continue
        if number > 0:
            return round(float(number), 6)
    return None


def metadata(path):
    # Read packets to catch demux errors, without decoding frames or importing tags.
    result = subprocess.run([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file",
        "-format_whitelist", "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,avi,mpeg,mpegts,asf,flv,mxf,ogg,dv",
        "-count_packets", "-show_entries", FIELDS, "-of", "json", str(path)
    ], capture_output=True)
    if result.returncode or result.stderr.strip():
        return dict(EMPTY, error="probe_failed")
    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if not video:
        return dict(EMPTY, error="no_video")
    if not (video.get("width") and video.get("height") and int(video.get("nb_read_packets", 0))):
        return dict(EMPTY, error="invalid_video")
    angle = next((d["rotation"] for d in video.get("side_data_list", []) if "rotation" in d),
                 video.get("tags", {}).get("rotate", 0))
    return dict(
        duration_seconds=positive(video.get("duration"), data.get("format", {}).get("duration")),
        width=video["width"], height=video["height"], rotation_degrees=int(angle),
        fps=positive(video.get("avg_frame_rate"), video.get("r_frame_rate")),
        has_audio=any(s.get("codec_type") == "audio" for s in streams), error=None,
    )


def inventory(root):
    clips, errors, seen = [], [], {}
    paths = sorted(videos(root, root, errors), key=lambda p: p.relative_to(root).as_posix())
    for index, path in enumerate(paths, 1):
        clip = dict(source_id=f"C{index:04d}", path=path.relative_to(root).as_posix(),
                    sha256=None, duplicate_of=None)
        try:
            digest = sha256(path)
        except OSError:
            clip.update(EMPTY, error="unreadable_file")
        else:
            clip["sha256"] = digest
            if digest not in seen:
                try:
                    info = metadata(path)
                except (ValueError, OverflowError, OSError):
                    info = dict(EMPTY, error="probe_failed")
                seen[digest] = (clip["source_id"], info)
            else:
                clip["duplicate_of"], info = seen[digest]
            clip.update(info)
        clips.append(clip)
    errors.sort(key=lambda entry: entry["path"])
    return dict(schema_version=1, clips=clips, errors=errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media_dir", metavar="MEDIA_DIR", type=Path)
    root = parser.parse_args().media_dir.absolute()
    # An ancestor may be a system alias such as /tmp on macOS.
    if root.is_symlink() or not root.is_dir():
        parser.error("MEDIA_DIR must be a directory, not a symlink")
    if not shutil.which("ffprobe"):
        parser.error("ffprobe is required")
    report = inventory(root.resolve())
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    sys.stdout.buffer.write(text.encode("utf-8", errors="backslashreplace"))
    return int(bool(report["errors"]) or any(c["error"] for c in report["clips"]))


if __name__ == "__main__":
    sys.exit(main())
