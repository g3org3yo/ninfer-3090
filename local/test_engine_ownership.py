"""Offline test for the Studio's engine ownership fix (no GPU, no engine spawn).

Run:  python local/test_engine_ownership.py
Covers: marker_pid() validation, stop_engine() during model load, start_engine() not
double-spawning while a load is in flight.
"""
import json
import os
import subprocess
import sys
import time

WEBUI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "webui")
sys.path.insert(0, WEBUI)
import server as S  # noqa: E402  # pyright: ignore[reportMissingImports]

MARKER = S.ENGINE_MARKER
backup = open(MARKER, "rb").read() if os.path.exists(MARKER) else None
os.makedirs(os.path.dirname(MARKER), exist_ok=True)
fails = []


def check(label, got, want):
    ok = got == want
    print(("  OK   " if ok else "  FAIL ") + "%s: %r (want %r)" % (label, got, want))
    if not ok:
        fails.append(label)


def write_marker(pid, exe):
    with open(MARKER, "w", encoding="utf-8") as handle:
        json.dump({"pid": pid, "exe": exe, "request_log": S.REQUEST_LOG,
                   "started_unix": time.time()}, handle)


try:
    me, py = os.getpid(), sys.executable
    print("marker_pid() validation")
    write_marker(str(me), py)
    check("live pid + same exe", S.marker_pid(), str(me))
    write_marker(str(me), r"F:\nowhere\ninfer-serve.exe")
    check("live pid + other exe", S.marker_pid(), None)
    write_marker("999999", py)
    check("dead pid", S.marker_pid(), None)
    check("garbage pid", S.process_image("abc"), "")

    print("stop_engine() while the engine is still loading")
    dummy = subprocess.Popen([py, "-c", "import time; time.sleep(120)"])
    time.sleep(0.8)
    write_marker(str(dummy.pid), py)
    check("dummy alive before stop", dummy.poll() is None, True)
    check("engine_pid() sees no port", S.engine_pid(), [])
    check("marker_pid() sees the loader", S.marker_pid(), str(dummy.pid))
    result = S.stop_engine()
    check("stop_engine reports the kill", dummy.pid in [int(p) for p in result.get("killed", [])], True)
    time.sleep(1.5)
    check("dummy gone after stop", dummy.poll() is not None, True)

    print("start_engine() must not spawn a second engine during a load")
    write_marker(str(me), py)
    started = S.start_engine()
    check("refused as already/loading", bool(started.get("loading")) or bool(started.get("already")), True)
    check("no new pid returned", "pid" not in started, True)
finally:
    if backup is None:
        if os.path.exists(MARKER):
            os.remove(MARKER)
    else:
        open(MARKER, "wb").write(backup)

print("\n%s (%d failures)" % ("PASS" if not fails else "FAIL: " + ", ".join(fails), len(fails)))
sys.exit(1 if fails else 0)
