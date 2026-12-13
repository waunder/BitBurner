import gzip
import io
import json
import math
import sys
from contextlib import redirect_stdout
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


NODE = 100  # this run's start (lastNodeReset)


def bn9_metric(ts, reset=200, hacking=30, installed=16, net=2e6):
    """A metrics line with no endgame block, as in BN9."""
    return {"ts": ts, "resetAt": reset, "money": net, "netWorth": net, "skills": {"hacking": hacking},
            "exp": {"hacking": 600}, "installedCount": installed, "verdict": "wait", "endgame": None}


def save_obj(reset, hack, hack_exp=None, node=NODE, saved=None):
    player = {"bitNodeN": 9, "lastNodeReset": node, "lastAugReset": reset, "lastSave": saved or reset + 1,
              "mults": {"hacking": hack, "hacking_exp": hack if hack_exp is None else hack_exp}}
    return {"ctor": "BitburnerSaveObject", "data": {"PlayerSave": json.dumps({"ctor": "PlayerObject", "data": player})}}


def mults(reset, hack, node=NODE):
    return {"node": 9, "nodeResetAt": node, "resetAt": reset, "savedAt": reset + 1, "hackMult": hack, "hackExpMult": hack}


class MultGateTest(unittest.TestCase):
    """BN9 and any node without an endgame block: the multiplier comes from the save."""

    def test_old_bn9_rows_without_mult_do_not_alert(self):
        # The 2026-12-13 false alert: "hacking multiplier no higher after 6h (None -> None)".
        old = pace.pace_row(bn9_metric(0, reset=150, hacking=139, installed=10))
        self.assertIsNone(old["mult"])
        row = pace.pace_row(bn9_metric(7 * H, reset=200, hacking=26), mults(200, 1.98))
        self.assertEqual(pace.alerts([old], row), [])
        row_unread = pace.pace_row(bn9_metric(7 * H, reset=200, hacking=26))
        self.assertEqual(pace.alerts([old], row_unread), [])

    def test_multiplier_not_higher_after_install_still_alerts(self):
        old = pace.pace_row(bn9_metric(0, reset=150, hacking=139, installed=10), mults(150, 1.7))
        row = pace.pace_row(bn9_metric(7 * H, reset=200, hacking=26), mults(200, 1.7))
        self.assertTrue(any("multiplier no higher" in a for a in pace.alerts([old], row)))

    def test_rows_from_the_previous_bitnode_are_not_compared(self):
        bn8 = pace.pace_row(metric(0, reset=50, installed=37, hacking=4000, mult=8.78))  # resetAt before NODE
        row = pace.pace_row(bn9_metric(7 * H, reset=200, hacking=26, installed=1), mults(200, 1.46))
        self.assertEqual(pace.alerts([bn8], row), [])

    def test_save_from_another_cycle_is_not_used(self):
        row = pace.pace_row(bn9_metric(0, reset=200), mults(150, 1.7))
        self.assertIsNone(row["hackMult"])
        self.assertIsNone(row["nodeResetAt"])

    def test_cycles_and_gate_math(self):
        h = 3600e3
        backups = [mults(NODE, 1.456), mults(NODE + 6.76 * h, 1.5615), mults(NODE + 10.35 * h, 1.706)]
        hist = [pace.pace_row(bn9_metric(1, reset=NODE + 10.35 * h), mults(NODE + 10.35 * h, 1.70))]
        reset = NODE + 18.25 * h
        row = pace.pace_row(bn9_metric(reset + h, reset=reset), mults(reset, 1.977))
        cycles = pace.cycle_mults(row, hist, backups)
        self.assertEqual([c["hackMult"] for c in cycles], [1.456, 1.5615, 1.706, 1.977])  # backup (later) wins
        g = pace.mult_gate(row, cycles, {"needed": 34.5, "low": 28.8, "gate": "World Daemon hacking 6000"})
        self.assertAlmostEqual(g["perInstall"], (1.977 - 1.456) / 3)
        self.assertAlmostEqual(g["hoursPerInstall"], 18.25 / 3)
        self.assertEqual(g["installsLeft"], math.ceil((34.5 - 1.977) / g["perInstall"]))
        self.assertAlmostEqual(g["hoursLeft"], g["installsLeft"] * 18.25 / 3)
        self.assertEqual(g["installsLeftCompound"], math.ceil(math.log(34.5 / 1.977) / math.log(g["ratio"])))
        text = pace.gate_line(g, row, "bn9")
        self.assertIn("hacking multiplier now 1.98", text)
        self.assertIn("of ~34.5 needed (~28.8 with study)", text)
        self.assertIn("+0.174 per install", text)
        self.assertIn(f"{g['installsLeft']} installs", text)
        self.assertIn("(computed)", text)

    def test_one_cycle_and_no_target(self):
        row = pace.pace_row(bn9_metric(1, reset=NODE), mults(NODE, 1.46))
        g = pace.mult_gate(row, pace.cycle_mults(row, [], []), None)
        self.assertIsNone(g["perInstall"])
        text = pace.gate_line(g, row, "bn42")
        self.assertIn("no target (profiles/bn42/pace.json)", text)
        self.assertIn("one cycle sampled", text)

    def test_reached(self):
        row = pace.pace_row(bn9_metric(1, reset=300), mults(300, 36.0))
        g = pace.mult_gate(row, [{"resetAt": NODE, "hackMult": 30.0}, {"resetAt": 300, "hackMult": 36.0}],
                           {"needed": 34.5})
        self.assertEqual((g["installsLeft"], g["hoursLeft"]), (0, 0.0))
        self.assertIn("reached", pace.gate_line(g, row, "bn9"))

    def test_backup_points_this_run_only_and_cached(self):
        with tempfile.TemporaryDirectory() as d:
            saves, cache = Path(d) / "saves", Path(d) / "cache.json"
            saves.mkdir()
            for name, obj in (("pre-install-a.json.gz", save_obj(NODE, 1.46)),
                              ("pre-install-b.json.gz", save_obj(150, 1.56)),
                              ("pre-install-old.json.gz", save_obj(40, 9.0, node=10)),
                              ("pre-switch-x.json.gz", save_obj(150, 5.0))):
                (saves / name).write_bytes(gzip.compress(json.dumps(obj).encode()))
            pts = pace.backup_points(saves, NODE, cache)
            self.assertEqual(sorted(p["hackMult"] for p in pts), [1.46, 1.56])
            self.assertTrue(cache.exists())
            (saves / "pre-install-a.json.gz").write_bytes((saves / "pre-install-a.json.gz").read_bytes())  # same key
            self.assertEqual(len(pace.backup_points(saves, NODE, cache)), 2)

    def test_bn9_profile_target(self):
        t = pace.mult_target("bn9")
        self.assertEqual(t["needed"], 34.5)
        self.assertLess(t["low"], t["needed"])
        self.assertIsNone(pace.mult_target("no-such-profile"))

    def test_endgame_nodes_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            m, h = Path(d) / "m.txt", Path(d) / "h.jsonl"
            m.write_text(json.dumps(metric(0)) + "\n")
            out = io.StringIO()
            with redirect_stdout(out):
                pace.main(["--metrics", str(m), "--history", str(h)])
            self.assertNotIn("Gate", out.getvalue())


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

    def test_record_appends_no_endgame_row_with_save_mult(self):
        with tempfile.TemporaryDirectory() as d:
            m, h, s = Path(d) / "m.txt", Path(d) / "h.jsonl", Path(d) / "save.json.gz"
            m.write_text(json.dumps(bn9_metric(0, reset=300)) + "\n")
            s.write_bytes(gzip.compress(json.dumps(save_obj(300, 1.98, 2.07)).encode()))
            out = io.StringIO()
            with redirect_stdout(out):
                pace.main(["--metrics", str(m), "--history", str(h), "--record", "--save", str(s),
                           "--saves", str(Path(d) / "none"), "--profile", "bn9"])
            self.assertIn("hacking multiplier now 1.98", out.getvalue())
            self.assertIn("of ~34.5 needed", out.getvalue())
            row = json.loads(h.read_text())
            self.assertEqual((row["hackMult"], row["nodeResetAt"]), (1.98, NODE))
            self.assertEqual(row["multGate"]["needed"], 34.5)

    def test_record_appends(self):
        with tempfile.TemporaryDirectory() as d:
            m, h = Path(d) / "m.txt", Path(d) / "h.jsonl"
            m.write_text("junk\n" + json.dumps(metric(0)) + "\n")
            pace.main(["--metrics", str(m), "--history", str(h), "--record"])
            pace.main(["--metrics", str(m), "--history", str(h), "--record"])
            self.assertEqual(len(h.read_text().splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
