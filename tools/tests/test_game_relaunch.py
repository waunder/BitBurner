"""Decision logic of tools/game_relaunch.py. Nothing here launches, stops or contacts anything."""
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import game_relaunch as G  # noqa: E402
import notify  # noqa: E402

NOW = time.mktime((2026, 12, 10, 19, 0, 0, 0, 0, -1))  # local 19:00, so "today" is stable
GAME = "/Users/k/Library/Application Support/Steam/steamapps/common/Bitburner/bitburner.app/Contents/MacOS/bitburner"
STEAM = "/Users/k/Library/Application Support/Steam/Steam.AppBundle/Steam/Contents/MacOS/steam_osx"


def obs(**more):
    base = {"game_pid": None, "connected": False, "save_age_s": 300, "devtools_page": False,
            "paused": False, "busy": None, "last_install_s": 0}
    return {**base, **more}


def run(o, state, at):
    return G.decide(o, state, at)


def confirmed(o=None, state=None, at=NOW):
    """Two passes CONFIRM_S apart."""
    _, _, state = run(o or obs(), state or {}, at)
    return run(o or obs(), state, at + G.CONFIRM_S)


class Signals(unittest.TestCase):
    def test_appid_from_manifest(self):
        files = {"appmanifest_5321540.acf": '"appid" "5321540"\n"name" "Highways & Co. Demo"\n"installdir" "Highways"',
                 "appmanifest_1812820.acf": '"appid"\t\t"1812820"\n"name"\t\t"Bitburner"\n"installdir"\t\t"Bitburner"'}
        self.assertEqual(G.steam_appid(files), "1812820")
        self.assertIsNone(G.steam_appid({}))

    def test_processes(self):
        ps = "\n".join([
            f"89650 {GAME} --remote-debugging-port=9222",
            f"89656 {GAME.replace('MacOS/bitburner', 'Frameworks/bitburner Helper.app/Contents/MacOS/bitburner Helper')} --type=gpu-process",
            f"94519 {STEAM}",
        ])
        self.assertEqual(G.read_processes(ps), {"game_pid": 89650, "steam": True, "busy": None})
        self.assertEqual(G.read_processes(f"1 {STEAM}")["game_pid"], None)

    def test_copies_are_not_the_game_and_block(self):
        copy = f"77 {GAME} --remote-debugging-port=9633"
        chrome = "78 /Applications/Google Chrome.app/Contents/MacOS/Google Chrome --headless=new --remote-debugging-port=9411"
        self.assertEqual(G.read_processes(copy)["game_pid"], None)
        self.assertIn("copy", G.read_processes(copy)["busy"])
        self.assertIn("copy", G.read_processes(chrome)["busy"])
        self.assertIn("finish_node", G.read_processes("9 python3 tools/finish_node.py --next 9 --go")["busy"])
        self.assertIn("rehearsal", G.read_processes("9 python3 docs/evidence/x/rehearse.py")["busy"])

    def test_closed_needs_two_sources(self):
        self.assertEqual(G.closed_how(obs()), "closed")  # process gone, API down
        self.assertEqual(G.closed_how(obs(connected=None, save_age_s=30)), None)  # gone but nothing agrees
        self.assertEqual(G.closed_how(obs(connected=None, save_age_s=200)), "closed")  # autosave agrees
        self.assertEqual(G.closed_how(obs(game_pid=5, connected=True)), None)
        self.assertEqual(G.closed_how(obs(game_pid=5, save_age_s=60)), None)  # API down, still saving
        self.assertEqual(G.closed_how(obs(game_pid=5, save_age_s=900)), "hung")  # Dec 8 renderer case
        self.assertEqual(G.closed_how(obs(game_pid=5, save_age_s=900, devtools_page=True)), None)

    def test_past_closes_are_detected(self):
        # the four closes: API close 1001, no reconnect for 430-10787 s, autosave stopped with it
        for gap in (10787, 430, 2422, 3908):
            self.assertEqual(G.closed_how(obs(save_age_s=min(gap, 400))), "closed")


class Decide(unittest.TestCase):
    def test_healthy(self):
        action, _, state = run(obs(game_pid=1, connected=True, save_age_s=10), {}, NOW)
        self.assertEqual(action, "ok")
        self.assertEqual(state["last_ok_s"], NOW)

    def test_confirms_then_relaunches(self):
        action, _, state = run(obs(), {}, NOW)
        self.assertEqual(action, "wait")
        self.assertTrue(G.quiet(state, NOW))
        action, _, state = run(obs(), state, NOW + G.CONFIRM_S)
        self.assertEqual(action, "relaunch")

    def test_hung_stops_first(self):
        o = obs(game_pid=5, save_age_s=900)
        self.assertEqual(confirmed(o)[0], "stop_relaunch")

    def test_a_blip_does_nothing(self):
        _, _, state = run(obs(), {}, NOW)
        action, _, state = run(obs(game_pid=1, connected=True), state, NOW + 30)
        self.assertEqual(action, "ok")
        self.assertIsNone(state["episode"])

    def test_holds(self):
        self.assertEqual(confirmed(obs(paused=True))[0], "hold")
        self.assertEqual(confirmed(obs(busy="finish_node.py is running"))[0], "hold")
        self.assertEqual(confirmed(obs(last_install_s=NOW - 60))[0], "hold")
        action, _, state = confirmed(obs(paused=True))
        self.assertFalse(G.quiet(state, NOW + G.CONFIRM_S))  # nothing coming: Ken's alarms go through

    def test_waits_for_the_window_then_back(self):
        action, _, state = confirmed()
        state = G.relaunched(state, NOW + G.CONFIRM_S, True)
        t = NOW + G.CONFIRM_S + 120
        action, _, state = run(obs(game_pid=9, save_age_s=400), state, t)  # app up, API not yet
        self.assertEqual(action, "wait")
        self.assertTrue(G.quiet(state, t))
        action, _, state = run(obs(game_pid=9, connected=True, save_age_s=5), state, t + 60)
        self.assertEqual(action, "back")
        self.assertFalse(G.quiet(state, t + 60))
        self.assertEqual(run(obs(game_pid=9, connected=True), state, t + 90)[0], "ok")
        action, _, state = run(obs(game_pid=9, connected=True), state, t + 60 + G.SETTLE_S)
        self.assertEqual(action, "stale_check")

    def test_one_per_30_min(self):
        _, _, state = confirmed()
        state = G.relaunched(state, NOW + G.CONFIRM_S, True)
        t = NOW + G.CONFIRM_S + G.WINDOW_S + 1  # window over, still closed
        action, reason, state = run(obs(), state, t)
        self.assertEqual(action, "wait")
        self.assertIn("next relaunch allowed", reason)
        self.assertFalse(G.quiet(state, t))  # the relaunch failed: Ken hears of it
        self.assertEqual(run(obs(), state, NOW + G.CONFIRM_S + G.GAP_S)[0], "relaunch")

    def test_three_per_day_then_ken(self):
        state = {"relaunches": [NOW - 7200, NOW - 5400, NOW - 3600]}
        action, reason, state = confirmed(state=state)
        self.assertEqual(action, "give_up")
        self.assertIn("Ken", reason)
        self.assertEqual(run(obs(), state, NOW + 200)[0], "hold")  # told once
        yesterday = {"relaunches": [NOW - 86400 - 3600 * k for k in range(3)]}
        self.assertEqual(confirmed(state=yesterday)[0], "relaunch")

    def test_give_up_clears_on_a_new_day(self):
        # Dec 16 episode: gave up, the game never came back, so the hold must lift the next day
        state = {"relaunches": [NOW - 7200, NOW - 5400, NOW - 3600]}
        _, _, state = confirmed(state=state)
        self.assertEqual(run(obs(), state, NOW + 200)[0], "hold")
        tomorrow = NOW + 86400
        self.assertEqual(confirmed(state=state, at=tomorrow)[0], "relaunch")
        # a legacy episode (no gave_up_s, from before this fix) also lifts
        legacy = {"relaunches": state["relaunches"], "episode": {"first_s": NOW, "how": "closed",
                                                                 "attempts": 3, "gave_up": True}}
        self.assertEqual(confirmed(state=legacy, at=tomorrow)[0], "relaunch")
        # same day: still held
        self.assertEqual(run(obs(), state, NOW + 3000)[0], "hold")

    def test_close_line(self):
        line = G.close_line({"first_s": NOW, "last_ok_s": NOW - 40, "how": "closed", "attempts": 1,
                             "first_relaunch_s": NOW + 60}, "back")
        self.assertIn("(closed)", line)
        self.assertIn("attempts 1", line)
        self.assertTrue(line.endswith("| back"))


class Stale(unittest.TestCase):
    files = {"stock_pre4s.js": 'import { x } from "stock_engine_logic.js"\n',
             "stock_engine_logic.js": "export const x = 1\n",
             "metrics_logger.js": "import {a} from '/lib.js'\n", "lib.js": "",
             "mcp.js": 'import { y } from "./stock_engine_logic.js"\n'}

    def test_imports_count(self):
        mtimes = {"stock_engine_logic.js": NOW}
        self.assertEqual(G.stale_files("stock_pre4s.js", self.files, mtimes, NOW - 10), ["stock_engine_logic.js"])
        self.assertEqual(G.stale_files("metrics_logger.js", self.files, mtimes, NOW - 10), [])

    def test_only_listed_residents_restart(self):
        running = [{"filename": "stock_pre4s.js", "args": []}, {"filename": "metrics_logger.js", "args": []},
                   {"filename": "mcp.js", "args": ["--x", 3]},
                   {"filename": "augmentation_readiness.js", "args": ["--once"]}]
        files = {**self.files, "augmentation_readiness.js": ""}
        mtimes = {"stock_engine_logic.js": NOW, "augmentation_readiness.js": NOW}
        picked, others = G.to_restart(running, files, mtimes, NOW - 10)
        self.assertEqual([p[0] for p in picked], ["stock_pre4s.js"])  # --once finishes by itself
        self.assertEqual(others, ["mcp.js"])

    def test_terminal_args(self):
        self.assertEqual(G.terminal_args(["--once", 3, True, "a b"]), '--once 3 true "a b"')


class NotifyHold(unittest.TestCase):
    def test_held_alarm_never_sent_if_cleared(self):
        alert = [{"level": "bad", "title": "The Remote API is disconnected", "text": ""}]
        out, state = notify.plan(alert, True, NOW, {}, hold=True)
        out, state = notify.plan(alert, True, NOW + notify.SETTLE_S + 1, state, hold=True)
        self.assertEqual(out, [])
        out, state = notify.plan([], True, NOW + 700, state)
        self.assertEqual(out, [])  # cleared before it was ever sent

    def test_held_alarm_goes_when_hold_ends(self):
        alert = [{"level": "bad", "title": "The game has stopped saving", "text": ""}]
        _, state = notify.plan(alert, True, NOW, {}, hold=True)
        out, _ = notify.plan(alert, True, NOW + 700, state)
        self.assertEqual([o[0] for o in out], ["The game has stopped saving"])

    def test_ken_alarms_are_not_held(self):
        alert = [{"level": "you", "title": "Installs need your approval", "text": ""}]
        out, _ = notify.plan(alert, True, NOW, {}, hold=True)
        self.assertEqual(len(out), 1)


if __name__ == "__main__":
    unittest.main()
