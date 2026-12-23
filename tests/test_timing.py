"""Exercise both command-line tools using only short, synthetic local media."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class TimingTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)

    def run_tool(self, name, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / name), *args],
            cwd=self.folder, capture_output=True, text=True,
        )

    def check_reel(self, video_seconds=30, audio_seconds=30, audio_delay=0):
        # PCM in MOV avoids encoder padding at the exact duration boundary.
        subprocess.run([
            "ffmpeg", "-nostdin", "-v", "error",
            "-f", "lavfi", "-i", f"color=s=90x160:r=25:d={video_seconds}",
            "-itsoffset", str(audio_delay),
            "-f", "lavfi", "-i", f"anullsrc=r=8000:cl=mono:d={audio_seconds}",
            "-c:v", "mpeg4", "-c:a", "pcm_s16le", "reel.mov",
        ], cwd=self.folder, check=True)
        return self.run_tool("check_reel.py", "reel.mov", "--decode")

    def test_exactly_thirty_seconds_passes_full_decode(self):
        result = self.check_reel()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS including full decode", result.stdout)

    def test_one_extra_video_frame_fails(self):
        result = self.check_reel(video_seconds=30.04)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("exceeds 30.000 s", result.stderr)

    def test_delayed_audio_tail_fails(self):
        # Neither stream lasts over 30 s, but the audio ends at 30.050 s.
        result = self.check_reel(audio_seconds=29.95, audio_delay=0.1)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("exceeds 30.000 s", result.stderr)

    def analyze(self, samples):
        with wave.open(str(self.folder / "audio.wav"), "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(16000)
            audio.writeframes(samples.tobytes())
        result = self.run_tool(
            "onsets.py", "audio.wav", "--start", "1.125",
            "--seconds", "6", "--fps", "30000/1001",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_silence_has_no_tempo_or_accents(self):
        report = self.analyze(np.zeros(8 * 16000, dtype="<i2"))
        self.assertIsNone(report["candidate_bpm"])
        self.assertEqual(report["candidate_accents"], [])

    def test_clicks_preserve_source_and_trimmed_timing(self):
        samples = np.zeros(8 * 16000, dtype="<i2")
        samples[4000::8000] = 24000  # 0.25 s, 0.75 s, 1.25 s, ...
        report = self.analyze(samples)
        self.assertEqual(report["seconds"], 6)
        self.assertAlmostEqual(report["candidate_bpm"], 120, delta=0.5)
        hits = report["candidate_accents"]
        self.assertEqual(len(hits), 12)
        for index, hit in enumerate(hits):
            # Allow one analysis half-window around each physical click.
            self.assertAlmostEqual(hit["source_s"], 1.25 + index / 2, delta=0.032)
            self.assertAlmostEqual(hit["reel_s"], hit["source_s"] - 1.125)
            self.assertEqual(hit["frame"], round(hit["reel_s"] * 30000 / 1001))
