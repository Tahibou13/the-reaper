"""One video sources footage at a time (studio/joblock.py sourcing_turn): real processes in a temp folder.
  python tools/sourcing_queue_selftest.py"""
import json, os, subprocess, sys, tempfile, time
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from studio import joblock as J
J.GRACE_CLI = 0.0

ok = []
def check(name, cond):
    ok.append(cond); print(("OK  " if cond else "FAIL") + " " + name)

W = tempfile.mkdtemp(); os.chdir(W)
os.makedirs("projects/a"); os.makedirs("projects/b"); os.makedirs("projects/c")

WORKER = f"""
import sys, time; sys.path.insert(0, {REPO!r})
from studio import joblock as J
import os
J.GRACE_CLI = float(sys.argv[3]); J.BEAT = float(os.environ.get("QB", 60)); J.BEAT_DEAD = float(os.environ.get("QD", 600))
slug, hold = sys.argv[1], float(sys.argv[2])
with J.sourcing_turn(slug, say=lambda m: print(m, flush=True), poll=0.2, every=0.5):
    print("START", slug, time.time(), flush=True); time.sleep(hold); print("END", slug, time.time(), flush=True)
"""
open("w.py", "w").write(WORKER)

def run(slug, hold, grace=0.0, env=None):
    return subprocess.Popen([sys.executable, "w.py", slug, str(hold), str(grace)], stdout=subprocess.PIPE, text=True, env=dict(os.environ, **(env or {})))

def times(out):
    d = {}
    for l in out.splitlines():
        p = l.split()
        if p and p[0] in ("START", "END"):
            d[p[0]] = float(p[2])
    return d

# 1. two at once: B waits until A ends (no grace: no job, CLI grace 0)
a = run("a", 3); time.sleep(0.6); b = run("b", 1)
oa, ob = a.communicate()[0], b.communicate()[0]
ta, tb = times(oa), times(ob)
check("A and B never overlap", tb["START"] >= ta["END"])
check("B said it waits for A", "queued: a is sourcing" in ob and "its turn" in ob)
check("queue empty after (grace 0)", J.queue() == [])

# 2. first come first served: A runs, B then C queue; B goes before C (A holds 4 s: with 2 s, a PC whose Python takes over a second
# to start had A done before C was in line - "1 ahead", a flaky FAIL)
a = run("a", 4); time.sleep(0.5); b = run("b", 0.5); time.sleep(0.5); c = run("c", 0.5)
outs = [p.communicate()[0] for p in (a, b, c)]
t = [times(o) for o in outs]
check("order A, B, C", t[0]["END"] <= t[1]["START"] and t[1]["END"] <= t[2]["START"])
check("C saw 2 ahead", "(2 ahead" in outs[2])

# 3. grace: A's studio job still in "Find footage" -> B waits through A's grace; job moves on -> B goes at once
json.dump({"status": "running", "stage": "fetch"}, open("projects/a/job.json", "w"))
a = run("a", 0.5); a.communicate()
b = run("b", 0.3); time.sleep(2.5)
check("B waits during A's grace (job still sourcing)", b.poll() is None)
json.dump({"status": "running", "stage": "build"}, open("projects/a/job.json", "w"))
ob = b.communicate(timeout=10)[0]
check("B goes once A's job moved on", "START" in ob)

# 4. A's redo keeps its place: A in grace, B waiting, A fetches again -> A before B
json.dump({"status": "running", "stage": "fetch"}, open("projects/a/job.json", "w"))
a = run("a", 0.3); a.communicate()
b = run("b", 0.3); time.sleep(1.0)
a2 = run("a", 1.0); oa2 = a2.communicate(timeout=10)[0]
check("A's redo runs before waiting B", "START" in oa2 and b.poll() is None)
json.dump({"status": "done", "stage": "join"}, open("projects/a/job.json", "w"))
b.communicate(timeout=10)

# 5. a crashed fetch (killed) never blocks the line
a = run("a", 30); time.sleep(1.0); a.kill(); a.wait()
json.dump({"status": "error", "stage": "fetch"}, open("projects/a/job.json", "w"))
b = run("b", 0.2); ob = b.communicate(timeout=10)[0]
check("killed A does not block B", "START" in ob)

# 6. CLI grace (no job.json): C waits the short grace, then goes
c0 = run("c", 0.2, grace=2.0); oc0 = c0.communicate()[0]
b = run("b", 0.2, grace=2.0); ob = b.communicate(timeout=15)[0]
# (B's start against C's end, both their own clocks: measured from B's launch, a slow start of B's Python ate the grace and the
# check failed although B never started inside it)
check("CLI grace honoured then released", "START" in ob and "END" in oc0 and times(ob)["START"] - times(oc0)["END"] >= 1.5)


# 7. review fix: a holder sourcing longer than the dead-ticket limit stays alive by its heartbeat (B never starts beside it)
for f in ("a", "b"):
    try: os.remove(f"projects/{f}/job.json")
    except OSError: pass
E = {"QB": "0.5", "QD": "2"}
a = run("a", 6, env=E); time.sleep(0.8); b = run("b", 0.3, env=E)
ta, tb = times(a.communicate()[0]), times(b.communicate(timeout=30)[0])
check("heartbeat: B waits for A past the dead limit", tb["START"] >= ta["END"])

# 8. review fix: 6 videos at the same instant, while a reader hammers the ticket files -> never two at once, all finish
import threading
stop = threading.Event()
def hammer():
    while not stop.is_set():
        for f in (os.listdir(J.QDIR) if os.path.isdir(J.QDIR) else []):
            try:
                fh = open(os.path.join(J.QDIR, f), "rb"); time.sleep(0.002); fh.close()
            except OSError: pass
th = threading.Thread(target=hammer); th.start()
for s_ in "defghi": os.makedirs(f"projects/{s_}", exist_ok=True)
ps = [run(s_, 0.4) for s_ in "defghi"]
outs = [p_.communicate(timeout=120)[0] for p_ in ps]; stop.set(); th.join()
rcs = [p_.returncode for p_ in ps]
iv = sorted((times(o)["START"], times(o)["END"]) for o in outs if "START" in o)
check("all 6 finished (rc 0) despite the reader", rcs == [0] * 6 and len(iv) == 6)
check("never two sourcing at once", all(iv[i][1] <= iv[i + 1][0] for i in range(len(iv) - 1)))
left = [f for f in os.listdir(J.QDIR) if f.endswith(".tmp") or f == ".lock"]; print("   left:", left)
check("no tmp / lock files left", not left)

print("ALL OK" if all(ok) else f"{ok.count(False)} FAILED")
sys.exit(0 if all(ok) else 1)                                      # (it exited 0 with FAILs: a runner never saw them)
