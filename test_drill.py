import json
import subprocess
import sys
import unittest
from pathlib import Path

from drill import evaluate, unique_fields

ROOT = Path(__file__).resolve().parent
SAMPLE = json.loads((ROOT / "example.json").read_text(encoding="utf-8"))


class DrillTests(unittest.TestCase):
    def test_example(self):
        result = evaluate(SAMPLE)
        self.assertEqual(result["rto"]["actual_s"], 1440)
        self.assertEqual(result["rpo"]["overrun_s"], 180)
        self.assertEqual(result["status"], "missed")

    def test_exact_limits(self):
        self.assertEqual(evaluate(dict(SAMPLE, rpo_s=480, rto_s=1440))["status"], "met")

    def test_subsecond_miss(self):
        record = dict(SAMPLE, rpo_s=480, validated="2026-12-24T10:30:00.001Z")
        self.assertEqual(evaluate(record)["status"], "missed")

    def test_clock_change(self):
        record = dict(SAMPLE, outage="2026-10-25T02:55:00+02:00",
                      recovered_through="2026-10-25T00:55:00Z",
                      validated="2026-10-25T02:05:00+01:00")
        self.assertEqual(evaluate(record)["rto"]["actual_s"], 600)

    def test_bad_records(self):
        for change in [{"rto_s": True}, {"rpo_s": -1}, {"rpo_s": 0.1},
                       {"validated": "2026-12-24T10:01:00"}, {"extra": 0},
                       {"recovered_through": "2026-12-24T10:00:01Z"},
                       {"validated": "2026-12-24T09:59:59Z"}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                evaluate(SAMPLE | change)

    def test_duplicate_fields(self):
        with self.assertRaises(ValueError):
            json.loads('{"rto_s": 60, "rto_s": 90}', object_pairs_hook=unique_fields)

    def test_cli(self):
        for path, code in [("example.json", 1), ("drill.py", 2)]:
            run = subprocess.run([sys.executable, "drill.py", path], cwd=ROOT,
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, code)
            if code == 1:
                self.assertEqual(json.loads(run.stdout), evaluate(SAMPLE))
            else:
                self.assertFalse(run.stdout)
