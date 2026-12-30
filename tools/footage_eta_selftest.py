"""Selftest: the fetch's journal keeps the pace of the lanes still running (video-time item 4, 2026-11-27).

    python tools\\footage_eta_selftest.py      -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"

The main PC's study: `app.status check` said 'about 1.1 min a shot -> about 3 h 19 min left' for 182 shots while its only live lane
needed ~5.3 h - the pace was the whole run's average. Now the journal (studio/fetch.py _Journal._beat, a heartbeat every BEAT_S):
  WINDOW   pace_log = [time, shots done] every PACE_EVERY_S (2 min), the last PACE_KEEP (16: ~30 min), written to fetch_run.json
  RE-BASE  a lane that stops or comes back (lanes_out changed): the WINDOW starts again from that moment - the run's own count
           (done0 / t0) stays, app.status's ESTIMATE paces finished runs from it; an internet outage (repace): both start again;
           nothing changes while the same lanes run
No download: the journal alone, a made-up clock, a temp projects/ folder (tools/status_selftest.py 3 checks the check's lines)."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import json, os, shutil, sys, tempfile, time  # noqa: E402

from studio import fetch as F  # noqa: E402

N, FAILED = [0], []


def ok(cond, what):
    N[0] += 1
    if cond:
        print("  ok  " + what)
    else:
        FAILED.append(what)
        print("  FAIL " + what)


TMP = tempfile.mkdtemp(prefix="footage_eta_selftest_")
cwd0, real_time = os.getcwd(), time.time
CLOCK = [1_000_000.0]
time.time = lambda: CLOCK[0]                          # (the journal's clock only: no thread runs here)
try:
    os.chdir(TMP)                                     # the journal writes projects/<slug>/fetch_run.json under this folder
    os.makedirs(os.path.join("projects", "zz-eta"))
    J = F._Journal("zz-eta")
    F._NOW.clear()

    def beat(dt, done, **now):
        CLOCK[0] += dt
        F._NOW.update(done=done, n=300, doing=f"{done}/300 shots", **now)
        J._beat()
        return J.d

    print("WINDOW")
    d = beat(0, 10)
    ok(d.get("done0") == 10 and d.get("t0") == 1_000_000 and d.get("pace_log") == [[1_000_000, 10]],
       f"the first heartbeat: the run counts from 10 shots, the window's first sample ({d.get('pace_log')})")
    d = beat(30, 11)
    ok(len(d["pace_log"]) == 1, "a heartbeat 30 s later adds no sample (one every 2 min)")
    d = beat(90, 12)
    ok(d["pace_log"][-1] == [1_000_120, 12] and len(d["pace_log"]) == 2, "2 min after the first: the next sample")
    for i in range(20):
        d = beat(120, 13 + i)
    ok(len(d["pace_log"]) == F.PACE_KEEP == 16 and d["pace_log"][-1][1] == 32 and d["pace_log"][0][1] == 17,
       f"the window keeps its last {F.PACE_KEEP} samples (~30 min), the oldest dropped ({d['pace_log'][0]})")
    ok(d.get("done0") == 10, "while the same lanes run, the run's own start is kept")
    disk = json.load(open(os.path.join("projects", "zz-eta", F.RUN_FILE), encoding="utf-8"))
    ok(disk.get("pace_log") == d["pace_log"], "fetch_run.json holds the window (app.status check reads it from there)")
    print("RE-BASE")
    d = beat(30, 33, lanes_out=[{"n": 2, "line": "proxy 2", "why": "stale", "at": 1}])
    ok(d.get("pace_log") == [[round(CLOCK[0]), 33]] and d.get("done0") == 10 and d.get("t0") == 1_000_000,
       "a lane stops: the window starts again from this moment - the run's own count stays (the ESTIMATE paces finished runs "
       "from done0 / t0)")
    d = beat(120, 34, lanes_out=[{"n": 2, "line": "proxy 2", "why": "stale", "at": 1}])
    ok(len(d["pace_log"]) == 2 and d.get("done0") == 10, "the same lanes out at the next heartbeats: nothing starts again")
    d = beat(120, 35, lanes_out=[])
    ok(d.get("pace_log") == [[round(CLOCK[0]), 35]] and d.get("done0") == 10, "the lane comes back: the window starts again too")
    d = beat(120, 36)
    F._NOW["repace"] = True
    d = beat(120, 37)
    ok(d.get("done0") == 37 and d.get("t0") == round(CLOCK[0]) and d.get("pace_log") == [[round(CLOCK[0]), 37]]
       and "repace" not in F._NOW, "an internet outage (repace): the run's start and the window both start again, as before")
    F._NOW["done"] = None
    d = beat(120, None)
    ok(d.get("pace_log") == [[round(CLOCK[0]) - 120, 37]], "a heartbeat without a shot count adds no sample")
finally:
    time.time = real_time
    os.chdir(cwd0)
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    print(f"FAILED: {len(FAILED)} of {N[0]} checks")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
