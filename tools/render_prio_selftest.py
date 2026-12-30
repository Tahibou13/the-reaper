"""Checks for the render's CPU priority (studio/procprio.py) and its temp files (render_parts.sweep_tmp / _render_env) - real
processes, no render:
    python tools/render_prio_selftest.py"""
import glob, os, subprocess, sys, tempfile, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import procprio as PP, render_parts as RP

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
    print(("  ok   " if cond else "  FAIL ") + name)


work = tempfile.mkdtemp(prefix="prio_test_")
pids = os.path.join(work, "pids.txt")
# a child that starts a grandchild, writes both pids, then lives SECS seconds (like npx.cmd -> node -> Chrome)
CHILD = ("import subprocess, sys, time, os\n"
         "g = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(float(%r))'])\n"
         "open(%r, 'w').write(f'{os.getpid()} {g.pid}')\n"
         "time.sleep(float(%r)); g.wait()\n")


def child(secs):
    return [sys.executable, "-c", CHILD % (secs, pids, secs)]


def wait_pids():
    for _ in range(100):
        try:
            a = open(pids).read().split()
            if len(a) == 2:
                return [int(x) for x in a]
        except OSError:
            pass
        time.sleep(0.1)
    return []


print("tree")
p = subprocess.Popen(child(4))
c, g = wait_pids()
t = PP.tree(p.pid)
check("the process, its child and its grandchild", p.pid in t and c in t and g in t)
check("nothing else (this test's own process is not in it)", os.getpid() not in t)
p.wait()
os.remove(pids)

if os.name == "nt":
    print("run: low while the 'fetch' runs, back to normal when it ends")
    PP.TICK = 0.5
    flag = {"low": True}
    said, rc = [], {}
    th = threading.Thread(target=lambda: rc.setdefault("rc", PP.run(child(6), low=lambda: flag["low"], say=said.append)))
    th.start()
    c, g = wait_pids()
    time.sleep(0.3)
    check("started low: the child AND its grandchild are below normal (inherited)",
          PP.klass(c) == "below normal" and PP.klass(g) == "below normal")
    flag["low"] = False
    time.sleep(1.6)
    check("the fetch ended: the whole tree back to normal within a tick", PP.klass(c) == "normal" and PP.klass(g) == "normal")
    check("say() told once: back to normal", said == [False])
    flag["low"] = True
    time.sleep(1.6)
    check("a fetch started again: low again", PP.klass(c) == "below normal" and PP.klass(g) == "below normal" and said == [False, True])
    th.join(30)
    check("the return code comes back (0)", rc.get("rc") == 0)
    os.remove(pids)
    print("run: started normal (no fetch), lowered when one starts")
    flag["low"] = False
    said.clear()
    th = threading.Thread(target=lambda: rc.update(rc2=PP.run(child(4), low=lambda: flag["low"], say=said.append)))
    th.start()
    c, g = wait_pids()
    check("no fetch: normal", PP.klass(c) == "normal")
    flag["low"] = True
    time.sleep(1.6)
    check("a fetch started: lowered", PP.klass(c) == "below normal" and PP.klass(g) == "below normal" and said == [True])
    th.join(30)
    os.remove(pids)
    print("run: low=None is a plain run")
    check("plain run: its exit code", PP.run([sys.executable, "-c", "raise SystemExit(3)"]) == 3)
    check("a set_low on a pid that does not exist does nothing (no error)", PP.set_low([0x7FFFFFF0], True) == 0
          and PP.klass(0x7FFFFFF0) is None)

print("temp files")
env = RP._render_env(os.path.join(work, "t"))
check("a render's temp folder: TEMP / TMP / TMPDIR all point to it, no shared frame cache",
      env["TEMP"] == env["TMP"] == env["TMPDIR"] == os.path.join(work, "t") and env["HYPERFRAMES_EXTRACT_CACHE_DIR"] == "off")
check("...and the rest of the environment is kept", env.get("PATH") == os.environ.get("PATH"))
base = os.path.join(work, "tmpbase")
os.makedirs(base)
old_td = tempfile.tempdir
tempfile.tempdir = base
try:
    gone = subprocess.Popen([sys.executable, "-c", "pass"]); gone.wait()
    alive = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])

    def mk(name, mb=1):
        d = os.path.join(base, name)
        os.makedirs(os.path.join(d, "sub"), exist_ok=True)
        with open(os.path.join(d, "sub", "f.bin"), "wb") as f:
            f.write(b"\0" * mb * 2 ** 20)
        return d
    dead = mk(f"{RP.TMP_PREFIX}{gone.pid}_p3_aa")
    mine_done = mk(f"{RP.TMP_PREFIX}{os.getpid()}_p4_bb")
    mine_live = mk(f"{RP.TMP_PREFIX}{os.getpid()}_p5_cc")
    other_live = mk(f"{RP.TMP_PREFIX}{alive.pid}_p6_dd")
    hf_old = mk("hf-render-XyZ123")
    cache = mk("hyperframes-extract-cache-u", 2)
    part = os.path.join(work, "proj_p2")
    wk = os.path.join(part, "out", "work-job1-abc")
    os.makedirs(wk)
    RP._LIVE.add(mine_live)
    mb, what = RP.sweep_tmp(part=part)
    check("a gone program's render temp: removed", not os.path.exists(dead))
    check("this program's ended render temp: removed", not os.path.exists(mine_done))
    check("this program's render in progress: kept", os.path.exists(mine_live))
    check("another running program's render temp: kept", os.path.exists(other_live))
    check("the part's leftover HyperFrames work folder (macOS / Linux): removed", not os.path.exists(wk))
    check("without shared=True HyperFrames' own temp is not touched", os.path.exists(hf_old) and os.path.exists(cache))
    check("the MB freed is counted", 1.9 < mb < 2.2 and len(what) == 3)
    _real = RP._hf_running
    RP._hf_running = lambda: True
    RP.sweep_tmp(shared=True)
    check("shared=True while a HyperFrames render runs somewhere: its work folders and the frame cache stay",
          os.path.exists(hf_old) and os.path.exists(cache))
    RP._hf_running = lambda: False
    mb, what = RP.sweep_tmp(shared=True)
    check("shared=True with no render running: old hf-render-* work folders and the frame cache are cleared",
          not os.path.exists(hf_old) and not os.path.exists(cache) and 2.9 < mb < 3.2)
    check("...and still never another program's running render", os.path.exists(other_live) and os.path.exists(mine_live))
    RP._hf_running = _real
    RP._LIVE.discard(mine_live)
    alive.kill(); alive.wait()
    check("the PC check answers (no render runs during this test)", RP._hf_running() in (True, False))
finally:
    tempfile.tempdir = old_td

print("memory")
ph, cm = RP.mem_avail()
check("mem_avail reads this PC's free memory (GB) and, on Windows, the commit left before the page file grows",
      isinstance(ph, float) and 0 < ph < 4096 and (cm is None if os.name != "nt" else isinstance(cm, float) and cm > 0))

print("source")
src = open(RP.__file__, encoding="utf-8").read()
check("the part render runs through procprio (low=) with its own temp folder, removed in a finally",
      "procprio.run([npx" in src and "env=_render_env(tmp)" in src and "_rm(tmp)" in src)
check("the part build (hf_build) yields the CPU too", "procprio.run(cmd, low=low" in src)
check("a whole render clears old temp first", "sweep_tmp(shared=True)" in src)

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
