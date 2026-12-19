#!/usr/bin/env python3
"""Auto-relaunch on the Mac (Ken, 2026-12-10, review card: "Auto-relaunch": when the game closes, it is
restarted through Steam within a few minutes).

Called by tools/watchdog_mac.py every pass (LaunchAgent com.bitburner.watchdog), so no new service.

"Game closed" takes two sources that agree (checked against the closes of Dec 5 14:53, Dec 7 15:33,
Dec 8 10:09 and Dec 10 18:56: each was a Remote API close 1001 with no reconnect for 7-180 min, the autosave
stopped with it, and Steam's lastexit matched 18:56:11; installs and reloads never dropped the Remote API):
- closed: the real Bitburner app process (steamapps/common/Bitburner/..., DevTools 9222) is gone AND either
  the Remote API is disconnected or the autosave is older than CLOSED_SAVE_S;
- hung: the app process is still there but the Remote API is disconnected, the autosave is older than
  HUNG_SAVE_S and DevTools 9222 has no page (a renderer crash like Dec 8). The app is stopped first.
Either must hold for CONFIRM_S before anything is done.

Relaunch: `open steam://rungameid/<appid>`, the appid read from Steam's appmanifest (Bitburner is 1812820);
Steam's launch option `--remote-debugging-port=9222` comes with it. If Steam is not running, Steam is opened
first. Holds: tools/watchdog.pause; finish_node.py, a rehearsal or a disposable copy running; an auto install
in the last INSTALL_QUIET_S. At most one relaunch per GAP_S and DAILY_MAX per day; after that it is left to Ken
and he is told. A copy (any other DevTools port) is never relaunched, stopped or contacted.

After a relaunch the game restores its scripts from the save before the Remote API resyncs the files, so a
resident whose code changed while the game was closed runs the old code: once the game is back for SETTLE_S,
those on RESTART_STALE are restarted with their own arguments through tools/game_terminal.py (port 9222).

Each close: one line in runtime/game_closes.log; one tools/notify.py line to Ken after the fact. While a
relaunch is pending or inside its window, the run page's alarms are held back from Ken's phone (quiet_until_s).
State tools/game_relaunch_state.json.
"""
import json
import re
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STATE = REPO / "tools" / "game_relaunch_state.json"
CLOSES_LOG = REPO / "runtime" / "game_closes.log"
INSTALL_STATE = REPO / "tools" / "autoinstall_state.json"
STEAMAPPS = Path.home() / "Library" / "Application Support" / "Steam" / "steamapps"
GAME_EXE = "/steamapps/common/Bitburner/bitburner.app/Contents/MacOS/bitburner"
STEAM_EXE = "/Steam.AppBundle/Steam/Contents/MacOS/steam_osx"
REAL_CDP = 9222
CONTROL_PORT = 12527

CONFIRM_S = 60          # a close must be seen this long before acting
CLOSED_SAVE_S = 120     # process gone and no autosave for this long counts even if the daemon is unknown
HUNG_SAVE_S = 600       # app open but silent this long, with no DevTools page, counts as closed
WINDOW_S = 600          # after a relaunch, wait this long for the Remote API before calling it failed
GAP_S = 30 * 60         # at most one relaunch per 30 minutes
DAILY_MAX = 3           # and three per day
INSTALL_QUIET_S = 15 * 60
SETTLE_S = 120          # back this long (resync done, a fresh autosave) before judging stale scripts
RESTART_STALE = ["maintenance_steward.js", "stock_pre4s.js", "metrics_logger.js", "augmentation_readiness.js"]
BUSY = [("finish_node.py", "finish_node.py is running"), ("rehearse.py", "a rehearsal is running"),
        ("harness.py", "a rehearsal is running")]


# ---------------------------------------------------------------------------------------------------------------
# Pure parts (tools/tests/test_game_relaunch.py)
# ---------------------------------------------------------------------------------------------------------------

def steam_appid(manifests):
    """Bitburner's appid from {filename: text} of steamapps/appmanifest_*.acf, or None."""
    for text in manifests.values():
        fields = dict(re.findall(r'"(appid|name|installdir)"\s+"([^"]*)"', text))
        if fields.get("installdir") == "Bitburner" or fields.get("name") == "Bitburner":
            return fields.get("appid")
    return None


def read_processes(ps_text):
    """From `ps -axo pid=,command=`: the real game's pid, whether Steam runs, and why not to act (or None)."""
    game_pid, steam, busy = None, False, None
    for line in ps_text.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) != 2 or not parts[0].isdigit():
            continue
        pid, cmd = int(parts[0]), parts[1]
        port = re.search(r"--remote-debugging-port=(\d+)", cmd)
        if GAME_EXE in cmd and "--type=" not in cmd:
            if port and int(port.group(1)) != REAL_CDP:
                busy = busy or "a copy of the game is running"
            else:
                game_pid = pid
        elif STEAM_EXE in cmd:
            steam = True
        elif port and int(port.group(1)) != REAL_CDP and "--headless" in cmd:
            busy = busy or "a disposable copy is running"
        else:
            for needle, why in BUSY:
                if needle in cmd and "grep" not in cmd:
                    busy = busy or why
    return {"game_pid": game_pid, "steam": steam, "busy": busy}


def closed_how(obs):
    """'closed', 'hung' or None. obs: game_pid, connected (bool or None), save_age_s (or None), devtools_page."""
    age = obs.get("save_age_s")
    if obs.get("game_pid") is None:
        if obs.get("connected") is False or (age is not None and age > CLOSED_SAVE_S):
            return "closed"
        return None
    if obs.get("connected") is False and age is not None and age > HUNG_SAVE_S and not obs.get("devtools_page"):
        return "hung"
    return None


def same_day(a_s, b_s):
    return time.strftime("%Y-%m-%d", time.localtime(a_s)) == time.strftime("%Y-%m-%d", time.localtime(b_s))


def decide(obs, state, now_s):
    """(action, reason, new_state).

    action: ok | wait | hold | relaunch | stop_relaunch | give_up | back | stale_check
    obs adds: paused, busy (str or None), last_install_s.
    """
    state = json.loads(json.dumps(state or {}))
    state["relaunches"] = [t for t in state.get("relaunches", []) if now_s - t < 2 * 86400]
    ep = state.get("episode")
    how = closed_how(obs)
    healthy = obs.get("game_pid") is not None and obs.get("connected") is True

    if healthy:
        state["last_ok_s"] = now_s
        state["quiet_until_s"] = 0
        if ep and ep.get("confirmed"):
            state["episode"] = None
            state["after"] = dict(ep, back_s=now_s)
            return "back", "the game is back", state
        state["episode"] = None
        after = state.get("after")
        if after and now_s - after["back_s"] >= SETTLE_S:
            return "stale_check", "back long enough to judge stale scripts", state
        return "ok", "game running", state

    if not how:
        if ep and not ep.get("relaunched_s"):
            state["episode"] = None  # a blip that never confirmed
        if ep and ep.get("relaunched_s") and now_s - ep["relaunched_s"] < WINDOW_S:
            return "wait", "relaunched; waiting for the Remote API", state
        return "ok", "not closed (the supervisor reconnects the Remote API)", state

    if not ep:
        ep = state["episode"] = {"first_s": now_s, "how": how, "attempts": 0,
                                 "last_ok_s": state.get("last_ok_s"), "save_age_s": obs.get("save_age_s")}
        state["quiet_until_s"] = now_s + CONFIRM_S + WINDOW_S
    ep["how"] = how
    if now_s - ep["first_s"] < CONFIRM_S:
        return "wait", f"game {how}; confirming", state
    ep["confirmed"] = True
    if ep.get("relaunched_s") and now_s - ep["relaunched_s"] < WINDOW_S:
        return "wait", "relaunched; waiting for the Remote API", state
    if ep.get("gave_up") and not same_day(ep.get("gave_up_s", 0), now_s):
        ep.pop("gave_up", None)  # a new day: the three-per-day count starts again (2026-12-19 fix)
    if ep.get("gave_up"):
        state["quiet_until_s"] = 0
        return "hold", "left to Ken (relaunch limit reached)", state

    def hold(reason):
        state["quiet_until_s"] = 0  # nothing is coming, so Ken's alarms go through
        return "hold", reason, state

    if obs.get("paused"):
        return hold(f"game {how}, but watchdog.pause is set")
    if obs.get("busy"):
        return hold(f"game {how}, but {obs['busy']}")
    if now_s - (obs.get("last_install_s") or 0) < INSTALL_QUIET_S:
        return hold(f"game {how} within {INSTALL_QUIET_S // 60} min of an install")
    today = [t for t in state["relaunches"] if same_day(t, now_s)]
    if len(today) >= DAILY_MAX:
        ep["gave_up"] = True
        ep["gave_up_s"] = now_s
        state["quiet_until_s"] = 0
        return "give_up", f"game {how}; {len(today)} relaunches today already, leaving it to Ken", state
    if state["relaunches"] and now_s - state["relaunches"][-1] < GAP_S:
        nxt = state["relaunches"][-1] + GAP_S
        state["quiet_until_s"] = 0  # a relaunch just failed or the game keeps closing: Ken hears of it
        return "wait", f"game {how}; next relaunch allowed at {time.strftime('%H:%M', time.localtime(nxt))}", state
    state["quiet_until_s"] = now_s + WINDOW_S
    return ("stop_relaunch" if how == "hung" else "relaunch"), f"game {how}", state


def relaunched(state, now_s, ok):
    state = dict(state)
    ep = dict(state.get("episode") or {})
    ep["attempts"] = ep.get("attempts", 0) + 1
    if ok:
        ep["relaunched_s"] = now_s
        ep.setdefault("first_relaunch_s", now_s)
    state["relaunches"] = list(state.get("relaunches", [])) + [now_s]
    state["episode"] = ep
    return state


def quiet(state, now_s):
    """True while the run page's alarms should be held back from Ken's phone."""
    return now_s < (state or {}).get("quiet_until_s", 0)


def imports_of(source):
    return re.findall(r"""(?:from|import)\s*\(?\s*["']\.?/?([\w./-]+\.js)["']""", source)


def stale_files(name, files, mtimes, since_s):
    """Game files in name's import closure changed after since_s. files: {game path: source}; mtimes: {game: s}."""
    seen, todo, changed = set(), [name], []
    while todo:
        game = todo.pop()
        if game in seen or game not in files:
            continue
        seen.add(game)
        if mtimes.get(game, 0) > since_s:
            changed.append(game)
        todo.extend(imports_of(files[game]))
    return sorted(changed)


def terminal_args(args):
    out = []
    for a in args:
        if isinstance(a, bool):
            out.append("true" if a else "false")
        elif isinstance(a, str) and (not a or re.search(r"[\s;\"']", a)):
            out.append(json.dumps(a))
        else:
            out.append(str(a))
    return " ".join(out)


def to_restart(running, files, mtimes, since_s):
    """[(name, args, changed)] for RESTART_STALE scripts running on home with stale code; plus other stale names."""
    picked, others = [], []
    for script in running:
        name, args = script["filename"].lstrip("/"), script.get("args") or []
        changed = stale_files(name, files, mtimes, since_s)
        if not changed:
            continue
        if name in RESTART_STALE and "--once" not in args:
            picked.append((name, args, changed))
        elif name not in RESTART_STALE:
            others.append(name)
    return picked, sorted(set(others))


def fmt(ts):
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)) if ts else "-"


def close_line(after, outcome):
    close_s = (after.get("last_ok_s") or after["first_s"])
    return (f"close {fmt(close_s)} | detected {fmt(after['first_s'])} ({after['how']}) | "
            f"relaunched {fmt(after.get('first_relaunch_s'))} (attempts {after.get('attempts', 0)}) | {outcome}")


# ---------------------------------------------------------------------------------------------------------------
# The Mac
# ---------------------------------------------------------------------------------------------------------------

def load_state():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_state(state):
    STATE.write_text(json.dumps(state), encoding="utf-8")


def ps_text():
    return subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=20).stdout


def connected():
    try:
        import asyncio
        import bb_remote
        reply = asyncio.run(bb_remote._ctl_call(CONTROL_PORT, {"cmd": "status"}, timeout=5))
        return bool(reply.get("ok") and reply["result"].get("connected"))
    except Exception:
        return None


def devtools_page():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{REAL_CDP}/json", timeout=5) as reply:
            return any(p.get("type") == "page" for p in json.load(reply))
    except Exception:
        return False


def last_install_s():
    try:
        return float(json.loads(INSTALL_STATE.read_text(encoding="utf-8")).get("last_install_s") or 0)
    except (OSError, ValueError, TypeError):
        return 0.0


def read_appid():
    manifests = {}
    for path in STEAMAPPS.glob("appmanifest_*.acf"):
        try:
            manifests[path.name] = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
    return steam_appid(manifests)


def launch(game_pid, log):
    """Stop a hung real game (game_pid) if given, open Steam if needed, then ask Steam for the game."""
    appid = read_appid()
    if not appid:
        return False, "Bitburner's appid not found in Steam's appmanifest files"
    if game_pid:
        procs = read_processes(ps_text())
        if procs["game_pid"] != game_pid:
            return False, f"pid {game_pid} is no longer the real game; not stopped"
        import os
        os.kill(game_pid, signal.SIGTERM)
        for _ in range(30):
            time.sleep(1)
            if read_processes(ps_text())["game_pid"] is None:
                break
        else:
            os.kill(game_pid, signal.SIGKILL)
            time.sleep(3)
        log(f"relaunch: stopped the hung game (pid {game_pid})")
    if not read_processes(ps_text())["steam"]:
        subprocess.run(["open", "-a", "Steam"], capture_output=True, timeout=30)
        for _ in range(90):
            time.sleep(1)
            if read_processes(ps_text())["steam"]:
                break
        time.sleep(20)  # Steam takes its URL only once it is up
        log("relaunch: opened Steam")
    done = subprocess.run(["open", f"steam://rungameid/{appid}"], capture_output=True, text=True, timeout=30)
    return done.returncode == 0, f"open steam://rungameid/{appid} -> {done.returncode} {done.stderr.strip()[:200]}"


def restart_stale(after, log):
    """Restart RESTART_STALE residents whose code changed while the game was closed. Returns a short summary."""
    import run_page_data as rpd
    found = rpd.newest_blob(rpd.blob_dir())
    if not found:
        return "stale check skipped: no autosave"
    data = rpd.decode_blob(found[1].read_bytes())["data"]
    servers = json.loads(data["AllServersSave"])
    home = (servers.get("home") or {}).get("data") or {}
    running = [(r.get("data") or {}) for r in home.get("runningScripts", [])]
    manifest = json.loads((REPO / "sync_manifest.json").read_text(encoding="utf-8"))["files"]
    files, mtimes = {}, {}
    for game, repo in manifest.items():
        try:
            files[game] = (REPO / repo).read_text(encoding="utf-8")
            mtimes[game] = (REPO / repo).stat().st_mtime
        except OSError:
            continue
    since = (after.get("last_ok_s") or after["first_s"]) - 60
    picked, others = to_restart(running, files, mtimes, since)
    done = []
    for name, args, changed in picked:
        line = f"{name} {terminal_args(args)}".strip()
        result = subprocess.run([sys.executable, str(REPO / "tools" / "game_terminal.py"),
                                 f"home; kill {line}; run {line}", "--port", str(REAL_CDP), "--settle", "4"],
                                cwd=REPO, capture_output=True, text=True, timeout=120)
        ok = result.returncode == 0
        log(f"relaunch: restarted {name} (changed: {', '.join(changed)}) -> {'ok' if ok else 'FAILED'}")
        done.append(name if ok else f"{name} FAILED")
    parts = [f"restarted {', '.join(done)}" if done else "no resident needed a restart"]
    if others:
        parts.append(f"also stale, left: {', '.join(others)}")
    return "; ".join(parts)


def write_close(line):
    try:
        CLOSES_LOG.parent.mkdir(exist_ok=True)
        with CLOSES_LOG.open("a", encoding="utf-8") as out:
            out.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {line}\n")
    except OSError:
        pass


class Relauncher:
    """One pass per watchdog pass. Logs a hold or wait once per reason."""

    def __init__(self, log, notify_send):
        self.log, self.send, self.said = log, notify_send, None

    def check(self, save, paused, now_s=None):
        now_s = time.time() if now_s is None else now_s
        state = load_state()
        procs = read_processes(ps_text())
        saved = (save or {}).get("savedAt")
        obs = {"game_pid": procs["game_pid"], "connected": connected(),
               "save_age_s": now_s - saved / 1000 if saved else None,
               "paused": paused, "busy": procs["busy"], "last_install_s": last_install_s()}
        obs["devtools_page"] = devtools_page() if procs["game_pid"] and obs["connected"] is False else True
        action, reason, state = decide(obs, state, now_s)
        if action in ("relaunch", "stop_relaunch"):
            try:
                ok, out = launch(procs["game_pid"] if action == "stop_relaunch" else None, self.log)
            except Exception as error:
                ok, out = False, repr(error)
            state = relaunched(state, now_s, ok)
            self.log(f"relaunch: {reason}; {out}")
        elif action == "give_up":
            ep = state["episode"]
            write_close(close_line(ep, "LEFT TO KEN: relaunch limit reached"))
            self.send(f"Bitburner closed at {fmt(ep.get('last_ok_s') or ep['first_s'])[11:]}; "
                      f"{DAILY_MAX} relaunches today already, so it is left to you to start it from Steam.")
            self.log(f"relaunch: {reason}")
        elif action == "back":
            after = state["after"]
            self.log(f"relaunch: the game is back ({'relaunched' if after.get('first_relaunch_s') else 'not by this tool'})")
        elif action == "stale_check":
            after = state.pop("after")
            try:
                summary = restart_stale(after, self.log)
            except Exception as error:
                summary = f"stale check failed: {error!r}"
            by_us = after.get("first_relaunch_s")
            outcome = "back" + ("" if by_us else " (not relaunched by this tool)") + f"; {summary}"
            write_close(close_line(after, outcome))
            if by_us:
                self.send(f"Bitburner closed at {fmt(after.get('last_ok_s') or after['first_s'])[11:]} "
                          f"({after['how']}), relaunched at {fmt(by_us)[11:]}; {summary}.")
            elif "restarted" in summary and "no resident" not in summary:
                self.send(f"Bitburner came back after closing at "
                          f"{fmt(after.get('last_ok_s') or after['first_s'])[11:]}; {summary}.")
            self.log(f"relaunch: {outcome}")
        elif action in ("hold", "wait") and reason != self.said:
            self.log(f"relaunch: {action.upper()} {reason}")
        self.said = reason
        state.update(action=action, reason=reason)
        save_state(state)
        return action, reason


def main():
    """One read-only pass: print what it would do."""
    sys.path.insert(0, str(REPO / "tools"))
    import run_page_data as rpd
    found = rpd.newest_blob(rpd.blob_dir())
    save = rpd.state_from_save(rpd.decode_blob(found[1].read_bytes())) if found else None
    procs = read_processes(ps_text())
    saved = (save or {}).get("savedAt")
    obs = {"game_pid": procs["game_pid"], "connected": connected(),
           "save_age_s": time.time() - saved / 1000 if saved else None, "busy": procs["busy"],
           "paused": (REPO / "tools" / "watchdog.pause").exists(), "last_install_s": last_install_s(),
           "devtools_page": devtools_page()}
    action, reason, _ = decide(obs, load_state(), time.time())
    print(json.dumps({"appid": read_appid(), "steam": procs["steam"], **obs, "action": action, "reason": reason}))


if __name__ == "__main__":
    main()
