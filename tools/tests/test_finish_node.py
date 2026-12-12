"""Preflight refusals and result reading of tools/finish_node.py (docs/finish-procedure.md, box 2)."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import finish_node as F  # noqa: E402

PROFILES = {"bn12": {12}, "bn10": {10}, "bn6": {6, 7}, "bn15": {15}}


def state(**over):
    s = {"node": 12, "nodeResetAt": 1000, "sfLevel": 2, "redPill": True, "skills": {"hacking": 3200},
         "worldDaemon": {"required": 3122, "rooted": False}, "work": "Homicide", "scripts": [],
         "programs": ["NUKE.exe", *F.PORT_PROGRAMS]}
    s.update(over)
    return s


def check(**over):
    args = dict(state=state(), nxt=12, route=[12, 11, 7, 14, 3, 8, 9, 13], ready=True, copy=False,
                ports=(9222, 12527), profiles=PROFILES, active="bn12", script_in_manifest=False)
    args.update(over)
    return F.preflight(**args)


class Preflight(unittest.TestCase):
    def test_all_clear_same_profile_uses_startup_callback(self):
        refusals, plan = check()
        self.assertEqual(refusals, [])
        self.assertEqual((plan["profile"], plan["switch"], plan["callback"]), ("bn12", False, "startup.js"))

    def test_other_profile_switches_and_has_no_callback(self):
        refusals, plan = check(nxt=7)
        self.assertEqual(refusals, [])
        self.assertEqual((plan["profile"], plan["switch"], plan["callback"]), ("bn6", True, "none"))

    def test_route(self):
        self.assertIn("not on docs/route.md", " ".join(check(nxt=10)[0]))

    def test_pill(self):
        self.assertIn("Red Pill", " ".join(check(state=state(redPill=False))[0]))

    def test_hacking(self):
        self.assertIn("below", " ".join(check(state=state(skills={"hacking": 3121}))[0]))
        self.assertIn("below", " ".join(check(state=state(worldDaemon=None))[0]))

    def test_missing_port_program_refuses_with_its_name(self):
        # BN8 2026-12-12: SQLInject.exe was missing after the pill install; rooted:false, destroy returned.
        text = " ".join(check(state=state(programs=["NUKE.exe", "BruteSSH.exe", "FTPCrack.exe", "relaySMTP.exe", "HTTPWorm.exe"]))[0])
        self.assertIn("port programs missing on home: SQLInject.exe", text)
        text = " ".join(check(state=state(programs=["NUKE.exe"]))[0])
        self.assertIn("BruteSSH.exe, FTPCrack.exe, relaySMTP.exe, HTTPWorm.exe, SQLInject.exe", text)

    def test_unknown_programs_refuse(self):
        self.assertIn("does not list home's programs", " ".join(check(state=state(programs=None))[0]))

    def test_bladeburner_path_needs_no_port_programs(self):
        bb = state(node=7, redPill=False, skills={"hacking": 900}, worldDaemon={"required": 6000}, blackOps=21, programs=[])
        self.assertEqual(check(state=bb, nxt=7, active="bn6")[0], [])

    def test_graft(self):
        self.assertIn("graft", " ".join(check(state=state(work="Grafting nickofolas Congruity Implant"))[0]))

    def test_profile(self):
        self.assertIn("no single profile", " ".join(check(nxt=11)[0]))

    def test_not_ready_refuses_the_real_game(self):
        self.assertIn("READY", " ".join(check(ready=False)[0]))

    def test_copy_may_rehearse_before_ready_but_never_on_real_ports(self):
        self.assertEqual(check(ready=False, copy=True, ports=(9333, 12627))[0], [])
        self.assertIn("real game's ports", " ".join(check(copy=True, ports=(9222, 12627))[0]))
        self.assertIn("real game's ports", " ".join(check(copy=True, ports=(9333, 12527))[0]))
        self.assertIn("needs --copy", " ".join(check(ports=(9333, 12627))[0]))

    def test_bladeburner_path_needs_no_pill_or_hacking(self):
        bb = state(node=7, redPill=False, skills={"hacking": 900}, worldDaemon={"required": 6000}, blackOps=21)
        refusals, plan = check(state=bb, nxt=7, active="bn6")
        self.assertEqual(refusals, [])
        self.assertEqual(plan["path"], "bladeburner")

    def test_bladeburner_path_refuses_with_black_ops_left(self):
        bb = state(node=7, redPill=False, skills={"hacking": 900}, worldDaemon={"required": 6000}, blackOps=20)
        text = " ".join(check(state=bb, nxt=7, active="bn6")[0])
        self.assertIn("20 of 21", text)
        self.assertIn("Red Pill", text)

    def test_world_daemon_path_is_named(self):
        self.assertEqual(check()[1]["path"], "worldDaemon")
        self.assertEqual(check(state=state(blackOps=21))[1]["path"], "worldDaemon")   # hacking path first

    def test_script_must_stay_outside_the_manifest(self):
        self.assertIn("manifest", " ".join(check(script_in_manifest=True)[0]))


class FakeGame:
    """Hands out one state per read, the last one repeating."""
    def __init__(self, states):
        self.states, self.reads = list(states), 0

    def state(self):
        s = self.states[min(self.reads, len(self.states) - 1)]
        self.reads += 1
        return s, {}, None


class FreshSave(unittest.TestCase):
    """2026-12-12 13:19 (BN8): preflight read a save from before SQLInject.exe arrived and refused for 70 minutes."""

    def test_save_freshness(self):
        self.assertTrue(F.save_is_fresh({"savedAt": 2001}, 2000))
        self.assertFalse(F.save_is_fresh({"savedAt": 2000}, 2000))
        self.assertFalse(F.save_is_fresh({"savedAt": None}, 2000))
        self.assertFalse(F.save_is_fresh({}, 2000))

    def test_waits_past_the_stale_save_and_preflights_the_new_one(self):
        stale = state(savedAt=1000, programs=["NUKE.exe", *F.PORT_PROGRAMS[:4]])   # SQLInject.exe not yet in it
        new = state(savedAt=3000)
        game = FakeGame([stale, stale, new])
        ok, last = F.fresh_state(game, 2000, seconds=5, every=0)
        self.assertTrue(ok)
        self.assertEqual(game.reads, 3)
        refusals, _ = check(state=last[0])
        self.assertEqual(refusals, [])
        # The stale save alone would have refused:
        self.assertTrue(any("SQLInject.exe" in r for r in check(state=stale)[0]))

    def test_no_new_save_in_time_is_not_fresh(self):
        game = FakeGame([state(savedAt=1000)])
        ok, last = F.fresh_state(game, 2000, seconds=0.05, every=0.01)
        self.assertFalse(ok)
        self.assertEqual(last[0]["savedAt"], 1000)

    def test_main_refuses_without_a_fresh_save(self):
        game = FakeGame([state(savedAt=1000)])
        orig = (F.Game, F.FRESH_SAVE_WAIT_S, F.fresh_state)
        try:
            F.Game = lambda *_a: game
            F.fresh_state = lambda g, since, seconds=0.05, every=0.01: orig[2](g, since, 0.05, 0.01)
            self.assertEqual(F.main(["--next", "9", "--copy", "--cdp-port", "9301", "--control-port", "12601"]), 2)
        finally:
            F.Game, F.FRESH_SAVE_WAIT_S, F.fresh_state = orig


class Documents(unittest.TestCase):
    def test_route_table_reads_the_real_route(self):
        nodes = F.route_nodes(F.ROUTE.read_text(encoding="utf-8"))
        self.assertEqual(nodes[:3], [12, 11, 7])
        self.assertEqual(len(nodes), 8)

    def test_ready_flag(self):
        self.assertFalse(F.procedure_ready("**Status: NOT READY for the real game.**"))
        self.assertTrue(F.procedure_ready("**Status: READY** since ..."))

    def test_script_is_outside_every_manifest(self):
        root = F.REPO
        for path in [root / "core" / "manifest.json", *root.glob("profiles/*/profile.json"), root / "sync_manifest.json"]:
            data = json.loads(path.read_text(encoding="utf-8"))
            listed = json.dumps([data.get(k) for k in ("files", "config", "startup", "scripts", "entries", "map")])
            if path.name == "sync_manifest.json":
                listed = json.dumps(data)   # generated: names only
            self.assertNotIn("finish_node", listed, path)   # notes and descriptions may mention the tool


class Result(unittest.TestCase):
    def test_entered(self):
        after = state(node=11, nodeResetAt=50_000, sfLevel=0)
        self.assertTrue(F.entered(state(), {12: 2}, after, {12: 3}, 11, 49_000)[0])

    def test_not_entered_when_node_or_stamp_unchanged(self):
        self.assertFalse(F.entered(state(), {12: 2}, state(), {12: 2}, 12, 49_000)[0])
        self.assertFalse(F.entered(state(), {12: 2}, state(node=11, nodeResetAt=1000), {12: 3}, 11, 49_000)[0])

    def test_source_file_must_rise_unless_maxed(self):
        self.assertFalse(F.entered(state(), {12: 2}, state(nodeResetAt=50_000), {12: 2}, 12, 49_000)[0])
        old = state(node=10)
        self.assertTrue(F.entered(old, {10: 3}, state(node=11, nodeResetAt=50_000), {10: 3}, 11, 49_000)[0])

    def test_backup_must_match(self):
        self.assertEqual(F.backup_matches(state(), state()), [])
        self.assertTrue(F.backup_matches(state(), state(nodeResetAt=999)))
        self.assertTrue(F.backup_matches(state(), state(redPill=False)))
        bb = state(redPill=False, blackOps=21)
        self.assertEqual(F.backup_matches(bb, bb), [])
        self.assertTrue(F.backup_matches(bb, state(redPill=False, blackOps=20)))

    def test_sf_levels_from_save_map(self):
        save = {"data": {"PlayerSave": json.dumps({"data": {"sourceFiles": {"ctor": "JSONMap", "data": [[12, 2], [1, 2]]}}})}}
        self.assertEqual(F.sf_levels(save), {12: 2, 1: 2})

    def test_approval_quotes_the_handover(self):
        entry = F.approval_entry(11, 1, 123, "2026-11-23")
        self.assertIn("its in your hands", entry["ken"])
        self.assertEqual((entry["node"], entry["run"], entry["nodeResetAt"]), (11, 1, 123))


class GameScript(unittest.TestCase):
    """tools/finish_node.test.js: the in-game refusals (missing port programs, rooted:false) with a mock ns."""

    def test_finish_node_js(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not installed")
        tools = Path(__file__).resolve().parents[1]
        done = subprocess.run([node, "--test", str(tools / "finish_node.test.js")], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout[-2000:] + done.stderr[-2000:])

    def test_both_lists_name_the_same_programs(self):
        text = (Path(__file__).resolve().parents[1] / "finish_node.js").read_text(encoding="utf-8")
        self.assertIn("PORT_PROGRAMS = " + json.dumps(list(F.PORT_PROGRAMS)).replace('", "', '", "'), text)


if __name__ == "__main__":
    unittest.main()
