import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pace  # noqa: E402

H = 3600e3


def metric(ts, hacking=1800, net=5e9, reset=1, hack_h=10.0, cash_h=15.0, installed=30, mult=7.0):
    return {"ts": ts, "resetAt": reset, "money": 1e8, "netWorth": net, "skills": {"hacking": hacking},
            "exp": {"hacking": 1e7}, "installedCount": installed, "verdict": "hold",
            "endgame": {"phase": "gate", "hold": True, "hackHours": hack_h, "cashHours": cash_h, "mult": mult,
                        "expPerHour": 9e6, "cashGrowthMeasured": 0.31}}


class PaceTest(unittest.TestCase):
    def test_line_has_each_gate_and_change(self):
        prev = pace.pace_row(metric(0, hacking=1700, net=2e9))
        row = pace.pace_row(metric(2 * H))
        text = pace.line(row, prev)
        self.assertIn("count 30/30", text)
        self.assertIn("hacking 1800/2500", text)
        self.assertIn("(+100)", text)
        self.assertIn("$5b/$100b", text)
        self.assertIn("(+$3b)", text)

    def test_eta_later_three_times_alerts(self):
        hist = [pace.pace_row(metric(i * 2 * H, cash_h=15.0 + i * 3)) for i in range(3)]
        row = pace.pace_row(metric(6 * H, cash_h=24.0, net=6e9))
        self.assertTrue(any("cash ETA later" in a for a in pace.alerts(hist, row)))
        # an install in between resets the comparison
        hist[1]["resetAt"] = 2
        self.assertFalse(any("ETA later" in a for a in pace.alerts(hist, row)))

    def test_no_progress_for_six_hours_alerts(self):
        hist = [pace.pace_row(metric(0, hacking=1800, net=5e9))]
        row = pace.pace_row(metric(6.5 * H, hacking=1800, net=4e9))
        got = pace.alerts(hist, row)
        self.assertTrue(any("hacking no progress" in a for a in got))
        self.assertTrue(any("net worth no progress" in a for a in got))
        ok = pace.pace_row(metric(6.5 * H, hacking=1900, net=9e9))
        self.assertEqual(pace.alerts(hist, ok), [])

    def test_across_an_install_the_multiplier_counts(self):
        hist = [pace.pace_row(metric(0, reset=1, mult=6.0, installed=26))]
        row = pace.pace_row(metric(7 * H, reset=2, hacking=900, mult=7.2, installed=30))
        self.assertEqual(pace.alerts(hist, row), [])

    def test_record_appends(self):
        with tempfile.TemporaryDirectory() as d:
            m, h = Path(d) / "m.txt", Path(d) / "h.jsonl"
            m.write_text("junk\n" + json.dumps(metric(0)) + "\n")
            pace.main(["--metrics", str(m), "--history", str(h), "--record"])
            pace.main(["--metrics", str(m), "--history", str(h), "--record"])
            self.assertEqual(len(h.read_text().splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
