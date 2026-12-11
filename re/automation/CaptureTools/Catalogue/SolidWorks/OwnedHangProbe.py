# SPDX-License-Identifier: MIT
import json
import sys
from pathlib import Path
from secrets import token_hex
from sys import _base_executable as binary
from threading import Lock, Thread
from time import monotonic, sleep, time

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]

from CaptureTools.Catalogue.SolidWorks.CatalogueCommitCapacity import CatalogueCommitCapacity
from CaptureTools.Catalogue.SolidWorks.DesktopCatalogue import CatalogueDesktop, HungSeconds, RetainedCount
from CaptureTools.Catalogue.SolidWorks.DesktopRecovery import BLOCKED_RETRIES, DesktopGroup, DesktopGroupFailure, DesktopPhaseFailure
from CaptureTools.Catalogue.SolidWorks.DesktopRetryKind import DesktopRetryKind
from CaptureTools.Catalogue.SolidWorks.OwnedHang import HungWindows
from EncoderRoundTrip.DesktopProcess import DesktopProcess

WINDOW = """
import ctypes,sys,time
from ctypes import wintypes as w
u=ctypes.WinDLL('user32')
u.CreateWindowExW.restype=w.HWND
u.CreateWindowExW.argtypes=[w.DWORD,w.LPCWSTR,w.LPCWSTR,w.DWORD,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,w.HWND,w.HMENU,w.HINSTANCE,w.LPVOID]
u.CreateWindowExW(0,'STATIC','KitHangProbe',0,0,0,10,10,None,None,None,None)
message=w.MSG()
end=time.monotonic()+float(sys.argv[1])
while time.monotonic()<end:
    while u.PeekMessageW(ctypes.byref(message),None,0,0,1):
        u.DispatchMessageW(ctypes.byref(message))
    time.sleep(.05)
time.sleep(600)
"""
SOLID_OWNER = Path(__file__).with_name("SolidOwner.cs")


def alive(pid):
    import win32api, win32con, win32process
    try:
        handle = win32api.OpenProcess(win32con.PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    except Exception:
        return False
    try:
        return win32process.GetExitCodeProcess(handle) == 259
    finally:
        handle.Close()


def session(root, capacity, modes):
    desktop = CatalogueDesktop.__new__(CatalogueDesktop)
    desktop.root = root
    desktop.host = {"interop_assembly": str(root/"Interop.dll"), "phase_seconds": 240}
    desktop.capacity = capacity
    desktop.exe = Path(binary)
    desktop.launch_lock = Lock()
    desktop.next_launch = 0.0
    desktop.campaign = "probe"
    desktop.hung_seconds = 8
    desktop.hang_lock = Lock()
    desktop.hung = {}
    desktop.hang_spans = []
    desktop.held_for = ()
    desktop.worker_script = Path(__file__).with_name("OwnedHangWorker.ps1")
    desktop.modes = list(modes)
    desktop.launched = []
    real = CatalogueDesktop.launch

    def launch():
        mode = desktop.modes[0]
        desktop.native_command = [binary, "-c", WINDOW, "2" if mode == "hang" else "600"]
        started, delay = real(desktop)
        if started is None:
            return started, delay
        desktop.modes.pop(0)
        pid = started[1].pid
        desktop.launched.append(pid)
        if mode == "healthy":
            (root/("Healthy-"+str(pid))).write_text("")
            recipe = root/"CaseA"/"P02"
            recipe.mkdir()
            (recipe/"P02-solidworks-baseline-a.SLDPRT").write_bytes(b"probe")
            (recipe/"first.json").write_text("{}")
        return started, delay

    desktop.launch = launch
    return desktop


def group(root):
    case = root/"CaseA"
    case.mkdir()
    configuration = case/"ConfiguredCase.json"
    configuration.write_text(json.dumps({"recipe": "P02", "parameters": {}, "options": {}}))
    manifest = root/"DesktopGroup0.json"
    rows = [{"output": str(case), "configuration": str(configuration)}]
    manifest.write_text(json.dumps({"schema": 1, "cases": rows}))
    return manifest, rows


def detection(root):
    window = DesktopProcess([binary, "-c", WINDOW, "3"], root)
    try:
        sleep(1)
        assert HungWindows(window.pid) == []
        deadline = monotonic()+20
        while not (found := HungWindows(window.pid)) and monotonic() < deadline:
            sleep(.5)
        assert any(row["title"] == "KitHangProbe" for row in found), found
        assert HungWindows(4) == []
    finally:
        window.kill()
        window.wait(timeout=10)
        window.close()


def watchdog(root, foreign):
    with CatalogueCommitCapacity(root, 4, experimental=False) as capacity:
        desktop = session(root, capacity, ["hang", "healthy"])
        recovery = DesktopGroup(desktop, group(root), RetainedCount)
        outcome = {}
        runner = Thread(target=lambda: outcome.update(folder=recovery.run("first")))
        runner.start()
        deadline = monotonic()+60
        while not desktop.hung and monotonic() < deadline:
            sleep(.2)
        assert desktop.hung, "owned hang was not observed"
        held = desktop.launch_lock.locked() or CatalogueDesktop.launch(desktop)
        assert held is True or held == (None, 1.0), held
        assert len(desktop.launched) == 1
        runner.join(timeout=120)
        assert not runner.is_alive() and "folder" in outcome
    lives = [json.loads(path.read_text()) for path in sorted(root.glob("first-*/Lifetime.json"))]
    hung = [life for life in lives if life.get("retry_kind") == "owned_ui_hung"]
    assert len(hung) == 1, lives
    life = hung[0]
    assert life["owned_hung"]["pid"] == life["pid"] == desktop.launched[0] and life["owned_hung"]["created"] == life["created"]
    assert life["owned_hung"]["seconds"] >= 8 and life["owned_hung"]["threshold_seconds"] == 8
    assert any(row["title"] == "KitHangProbe" for row in life["owned_hung"]["windows"])
    assert life["forced_stop"] is True and life["exit_observed"] is True and life["timed_out"] is False
    assert recovery.attempts["first"] == 2 and recovery.blocked["first"] == []
    assert not any(alive(pid) for pid in desktop.launched) and alive(foreign.pid)
    assert desktop.hung == {} and desktop.hang_spans[0][0] == desktop.launched[0] and desktop.hang_spans[0][2] is not None
    events = [json.loads(line)["event"] for line in (root/"PhaseScheduling.jsonl").read_text().splitlines()]
    assert {"owned_hung_stop", "hung_owned_launch_hold", "hung_owned_launch_release"} <= set(events), events
    assert json.loads((root/"DesktopGroup0.Recovery.json").read_text())["status"] == "first-completed"


def blocked(root):
    sessions = []

    class Session:
        def __init__(self):
            self.root = root

        def phase(self, manifest, phase, count):
            folder = root/("first-"+token_hex(4))
            folder.mkdir()
            life = {"phase": phase, "operation": "author", "exit_observed": True, "attached": None, "worker_exit_code": 1,
                "pid": 1, "blocked_by_hung_owned": [{"pid": 2, "hung_from": time()-60, "hung_until": None}]}
            if len(sessions) >= BLOCKED_RETRIES:
                life.pop("blocked_by_hung_owned")
            life["retry_kind"] = DesktopRetryKind(life, "Owned SOLIDWORKS automation unavailable owned_rot=575 rejected_calls=0 process_exited=False")
            (folder/"Lifetime.json").write_text(json.dumps(life))
            sessions.append(life["retry_kind"])
            raise DesktopPhaseFailure(folder, life)

    recovery = DesktopGroup(Session(), group(root), RetainedCount)
    try:
        recovery.run("first")
    except DesktopGroupFailure:
        pass
    else:
        raise AssertionError("counted registration timeouts must exhaust the group")
    assert sessions == ["blocked_by_hung_owned"]*BLOCKED_RETRIES+["owned_registration_timeout"]*3, sessions
    receipt = json.loads((root/"DesktopGroup0.Recovery.json").read_text())
    assert receipt["status"] == "exhausted" and receipt["attempts"]["first"] == 3
    assert [row["attempt"] for row in receipt["failures"]] == [1, 2, 3]
    assert len(receipt["blocked_by_hung_owned"]["first"]) == BLOCKED_RETRIES


def classification(root):
    source = SOLID_OWNER.read_text(encoding="utf-8")
    assert '"Owned SOLIDWORKS automation unavailable owned_rot="+missingOwned+' in source
    assert '" rejected_calls="+rejected+" process_exited="+process.HasExited' in source
    wrapped = ("RunRetainedSolid.ps1 : Exception calling \"AttachOwned\" with \"4\" argument(s): \"Owned SOLIDWORKS automation unavailable \n"
        "owned_rot=575 rejected_calls=0 process_exited=False\"")
    base = {"exit_observed": True, "attached": None, "worker_exit_code": 1}
    assert DesktopRetryKind(base, wrapped) == "owned_registration_timeout"
    assert DesktopRetryKind(base, wrapped.replace("unavailable \n", "unavailable global_rot=0 ")) == "owned_registration_timeout"
    assert DesktopRetryKind({**base, "blocked_by_hung_owned": [{"pid": 2}]}, wrapped) == "blocked_by_hung_owned"
    assert DesktopRetryKind({**base, "attached": time(), "owned_hung": {"seconds": 120}}, "0x800706BA") == "owned_ui_hung"
    assert DesktopRetryKind({**base, "exit_observed": False}, wrapped) is None
    desktop = CatalogueDesktop.__new__(CatalogueDesktop)
    desktop.hang_lock = Lock()
    now = time()
    desktop.hang_spans = [[2, now-100, now-50], [3, now-40, None], [4, now-20, now-15], [5, now-200, now-150]]
    assert [row["pid"] for row in desktop.sibling_hangs(9, now-60)] == [2, 3]
    assert [row["pid"] for row in desktop.sibling_hangs(3, now-60)] == [2]
    assert HungSeconds({}) == 120 and HungSeconds({"owned_hung_seconds": 300}) == 300
    for value in (10, 2000, 120.0, True):
        try:
            HungSeconds({"owned_hung_seconds": value})
        except ValueError:
            continue
        raise AssertionError(value)


def main():
    base = Path(sys.argv[1])
    base.mkdir(parents=True)
    foreign = DesktopProcess([binary, "-c", "import time; time.sleep(300)"], base)
    try:
        scenarios = (("HungWindowDetection", detection), ("WatchdogStopsOwnedHang", lambda root: watchdog(root, foreign)),
            ("BlockedStartsKeepAttempts", blocked), ("RetryClassification", classification))
        for name, check in scenarios:
            root = base/name
            root.mkdir()
            check(root.resolve())
        assert foreign.poll() is None
    finally:
        foreign.kill()
        foreign.wait(timeout=10)
        foreign.close()
    print("passed owned hang scenarios: " + ", ".join(name for name, _ in scenarios))


if __name__ == "__main__":
    main()
