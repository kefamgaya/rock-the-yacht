"""Check shot-decision coverage, source time and reel time separately."""
import csv
import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_selects import FIELDS, verify


class SelectsTests(unittest.TestCase):
    def setUp(self):
        self.report = {"schema_version": 1, "clips": [
            {"source_id": "C0001", "duration_seconds": 9.8},
            {"source_id": "C0002", "duplicate_of": "C0001"},
            {"source_id": "C0003", "error": "no_video"},
            {"source_id": "C0004", "duration_seconds": 4.2},
            {"source_id": "C0005", "duration_seconds": 1.0},
        ]}
        self.rows = [
            "C0001,use,2.20,3.00,0,0.8,hook,Feet leave the deck",
            "C0002,duplicate,,,,,,Copy of C0001",
            "C0003,unreadable,,,,,,No video stream",
            'C0004,alternate,1,2.1,,,payoff,"Clear splash, softer focus"',
            "C0005,skip,,,,,,Hand covers the face",
            "C0001,use,3.00,3.50,0.8,1.8,payoff,Splash in slow motion",
        ]

    def check(self):
        text = ",".join(FIELDS) + "\n" + "\n".join(self.rows)
        return verify(self.report, csv.DictReader(io.StringIO(text)))

    def test_repeated_source_and_retiming(self):
        report = self.check()
        self.assertEqual(report["source_decisions"]["use"], 1)
        self.assertEqual(report["shots"], 2)
        self.assertEqual(report["last_picture_out_s"], 1.8)

    def test_missing_source(self):
        self.rows.pop(4)
        with self.assertRaisesRegex(ValueError, "C0005"):
            self.check()

    def test_exact_duplicate(self):
        self.rows[1] = self.rows[0].replace("C0001", "C0002")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.check()

    def test_unsequenced_selection(self):
        self.rows[0] = "C0001,use,2.20,3.00,,,hook,Takeoff"
        self.rows.pop()
        data = ",".join(FIELDS) + "\n" + "\n".join(self.rows)
        result = verify(self.report, csv.DictReader(io.StringIO(data)), selects_only=True)
        self.assertEqual(result["source_decisions"]["use"], 1)
        self.assertNotIn("order", result)
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_filename(self):
        self.report["clips"][0]["path"] = "day-a/start.mov"
        data = ",".join(FIELDS) + ",filename\n" + self.rows[0] + ",day-b/start.mov"
        with self.assertRaisesRegex(ValueError, "filename"):
            verify(self.report, csv.DictReader(io.StringIO(data)))

    def test_bad_ranges_and_reasons(self):
        for interval in ["2,10,0,1", "5,4,0,1", "2,5,0,30.001", "0,1,nan,1"]:
            with self.subTest(interval=interval), self.assertRaises(ValueError):
                self.rows[0] = f"C0001,use,{interval},hook,Launch"
                self.check()
        self.rows[0] = "C0001,use,0,1,0,1,hook, "
        with self.assertRaisesRegex(ValueError, "reason"):
            self.check()
