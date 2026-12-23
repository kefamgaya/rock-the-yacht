"""End-to-end tests with local fixtures generated in a temporary directory."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "inventory.py"
VIDEO = ["-f", "lavfi", "-i", "color=blue:s=160x90:r=25:d=0.4"]
AUDIO = ["-f", "lavfi", "-i", "anullsrc=r=48000:d=0.4"]


def generate(path, *args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *args, str(path)], check=True)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg and FFprobe")
class InventoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.media = self.base / "footage"
        self.media.mkdir()

    def scan(self, status=0, folder=None):
        result = subprocess.run([sys.executable, str(SCRIPT), str(folder or self.media)],
                                capture_output=True)
        self.assertEqual(result.returncode, status, (result.stdout, result.stderr))
        self.assertNotIn(str(self.base).encode(), result.stdout + result.stderr)
        if status == 2:
            self.assertFalse(result.stdout)
            return None
        self.assertFalse(result.stderr)
        return result.stdout.decode("utf-8")

    def test_nested_unicode_duplicate_and_no_changes(self):
        folder = self.media / "A camera"
        folder.mkdir()
        clip = folder / "Marée 🌊.MP4"
        generate(clip, *VIDEO, *AUDIO, "-c:v", "mpeg4", "-c:a", "aac",
                 "-metadata", "comment=PRIVATE_METADATA")
        shutil.copyfile(clip, self.media / "copy.mov")
        (self.media / "notes.txt").write_text("Not a video", encoding="utf-8")
        before = {p: p.stat().st_mtime_ns for p in self.media.rglob("*")}
        digest = hashlib.sha256(clip.read_bytes()).hexdigest()
        text = self.scan()
        self.assertEqual(text, self.scan())
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.media.rglob("*")})
        self.assertIn("Marée 🌊.MP4", text)
        self.assertNotIn("PRIVATE_METADATA", text)
        result = json.loads(text)
        self.assertEqual(result["schema_version"], 1)
        self.assertEqual(result["errors"], [])
        first, copy = result["clips"]
        self.assertEqual(first["path"], "A camera/Marée 🌊.MP4")
        self.assertEqual(first["source_id"], "C0001")
        self.assertEqual(first["sha256"], digest)
        self.assertIsNone(first["duplicate_of"])
        self.assertIsNone(first["error"])
        self.assertTrue(first["has_audio"])
        self.assertAlmostEqual(first["duration_seconds"], 0.4, delta=0.025)
        self.assertEqual(first["fps"], 25)
        self.assertEqual(copy, dict(first, source_id="C0002", path="copy.mov", duplicate_of="C0001"))

    def test_silent_rotated_video(self):
        raw = self.base / "raw.mp4"
        generate(raw, *VIDEO, "-c:v", "mpeg4")
        rotated = self.media / "portrait.mov"
        # Newer FFmpeg uses an input option in place of the old rotate tag.
        help_text = subprocess.check_output(["ffmpeg", "-hide_banner", "-h", "full"])
        if b"-display_rotation" in help_text:
            generate(rotated, "-display_rotation:v", "90", "-i", str(raw), "-c", "copy")
        else:
            generate(rotated, "-i", str(raw), "-c", "copy", "-metadata:s:v:0", "rotate=90")
        clip, = json.loads(self.scan())["clips"]
        self.assertFalse(clip["has_audio"])
        self.assertEqual((clip["width"], clip["height"]), (160, 90))
        self.assertEqual(abs(clip["rotation_degrees"]), 90)

    def test_corrupt_and_audio_only_do_not_hide_other_clips(self):
        (self.media / "bad.mp4").write_bytes(b"clearly corrupt")
        generate(self.media / "music.mp4", *AUDIO, "-c:a", "aac")
        generate(self.media / "real.mp4", *VIDEO, "-c:v", "mpeg4")
        bad, audio, good = json.loads(self.scan(status=1))["clips"]
        self.assertEqual(bad["error"], "probe_failed")
        self.assertIsNone(bad["fps"])
        self.assertEqual(audio["error"], "no_video")
        self.assertIsNone(good["error"])

    def test_duration_excludes_audio_tail(self):
        generate(self.media / "tail.mov", *VIDEO, "-f", "lavfi", "-i",
                 "anullsrc=r=48000:d=1.5", "-c:v", "mpeg4", "-c:a", "aac")
        clip, = json.loads(self.scan())["clips"]
        self.assertEqual(clip["duration_seconds"], 0.4)

    def test_links_are_skipped_and_linked_roots_are_rejected(self):
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "other.mp4").write_bytes(b"not authorized footage")
        link = self.media / "linked"
        try:
            link.symlink_to(outside, target_is_directory=True)
            (self.media / "alias.mp4").symlink_to(outside / "other.mp4")
            (self.media / "loop").symlink_to(self.media, target_is_directory=True)
            (self.base / "alias").symlink_to(self.base, target_is_directory=True)
        except OSError:
            self.skipTest("Cannot create symlinks")
        self.assertEqual(json.loads(self.scan())["clips"], [])
        self.scan(status=2, folder=link)
        self.assertEqual(json.loads(self.scan(folder=self.base / "alias" / "footage"))["clips"], [])

    def test_unreadable_file(self):
        clip = self.media / "denied.mp4"
        clip.write_bytes(b"private")
        clip.chmod(0)
        try:
            try:
                clip.read_bytes()
            except PermissionError:
                item, = json.loads(self.scan(status=1))["clips"]
                self.assertEqual(item["error"], "unreadable_file")
                self.assertIsNone(item["sha256"])
            else:
                self.skipTest("This account can read mode 000 files")
        finally:
            clip.chmod(0o600)

    def test_missing_input(self):
        self.scan(status=2, folder=self.base / "missing")
