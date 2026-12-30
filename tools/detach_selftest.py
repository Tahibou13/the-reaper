"""Selftest: --detach - a long step outlives the console / the Claude session that started it (member report 2026-11-11).

    .venv\\Scripts\\python.exe tools\\detach_selftest.py      -> "ALL OK (N checks)" or every failed check

A Claude background task dies with its session (the Claude app restarting or updating, the chat closed): a member's 402-shot
`review redo` died 3 times with no error. Here a "shell" process (what runs the steps of a Claude session) starts the step and is
then killed with its whole process tree (Windows: taskkill /T, as a stopped task's tree is ended; Mac / Linux: its process group)
and its output pipe closed:
1 studio.detach.spawn: the step started through it lives on, finishes and writes its whole log - a plain child of the shell dies in
  the same kill (the kill is real); Windows: the close of a kill-on-close job the shell runs in (Claude Code's own job flags) too
2 python -m studio.review redo <slug> --detach (a fake fetch, YTA_REDO_FETCH_CMD): the shell that started it is killed - the redo
  runs on, app.status check says RUNNING (the fetch's heartbeat, the redo, its log) and the redo finishes (every row marked,
  projects/<slug>/redo.log); the detached redo itself killed: app.status check says STOPPED + `review redo <slug> --detach`, and
  that carries it on with only the shots it never finished
3 the CLI: studio.fetch / studio.render_parts --detach relaunch the same command without --detach into projects/<slug>/<step>.log,
  a fetch of a project another live process holds is refused, a `review redo --detach` while that video's redo runs is refused, and
  so is a render (render_parts --detach, render_parts.run) while another live process renders the same video - the render doctor's
  render inside this process's own render still runs; `rushes catalog --detach` too (2026-11-15), and the detached step carries
  its module's marker (YTA_DETACHED)
4 (2026-11-15, bug mwfjey50: a member's finished fetch never closed, and the `review redo` waiting on it hung for 40 min) a fetch
  whose run file says it ended (fetch_run.json "how") but whose process never closes: review redo's fetch ends it after the grace
  (YTA_FETCH_EXIT_GRACE, 60 s by default) with every process it started (the Python behind the .venv launcher too) - exit 0 for
  "done", 1 for an error end; one that closes by itself keeps its own exit code, one still at work is never touched, and an
  earlier run's file or another process's fresh one is not this run's
5 detach.hard_exit: the atexit hooks, the step's threads (a bounded wait), its files and a redirected stdout - then the process
  ends with its code even when its teardown would never end (Python's own end of the same step hangs: the control); ending()
  ends only the run relaunch() started for that module - a console run, another module's marker, an import or the file run as a
  script go on as before; relaunch's detached step ends by itself; each detached step's __main__ ends through it
6 (2026-11-15, part 2) the page's footage step (app/jobs.py) and the assembly line (studio/assembly.py) start studio.fetch as a
  child and wait on it: its environment carries the module's marker (detach.marked_env) - another step of a page job does not;
  review redo's fetch carries the fetch's own, never a detached redo's -, so it ends the hard way too (run_proc's step: a step
  whose teardown never ends still ends, exit 0 / a sys.exit's 1; without the marker the page job waits on it until it is
  stopped: the control); a fetch whose run says it ended but whose process never closes is ended after the grace by the page job
  and by the line (review.FetchWatch: "done" goes on as exit 0, an error end as an exit 1: "The footage step stopped: <its run's
  error>" since 2026-12-01 - app/jobs.py fetch_failed); one that
  closes by itself keeps its exit code (5 = no download lane). (Review 2026-11-15) the REAL fetch's run file gives the exit code
  of its end ("rc": done 0, no download lane 5, an error or a sys.exit message 1, none for Ctrl+C) and the watch counts the fetch
  it ends as that: the real fetch stopped by stale proxy logins (NoLane) whose process never closes still tells the page to
  refresh them - never a plain "Footage search failed"
Temp projects zz-dt-* (removed after); no network (the fake fetch). `detach_selftest.py 4 6`: those parts only.
"""
import contextlib, io, json, os, runpy, shutil, signal, subprocess, sys, tempfile, threading, time
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from studio import detach, joblock  # noqa: E402

PY = sys.executable
N, FAILED, KILL = [0], [], []
NAMES = ("zz-dt-redo", "zz-dt-cli", "zz-dt-live", "zz-dt-hang", "zz-dt-job", "zz-dt-asm")
WIN = os.name == "nt"
TMP = tempfile.mkdtemp(prefix="detach_selftest_")


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    if not cond:
        FAILED.append(what)


def jl(p, default=None):
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)


def alive(pid):
    return bool(pid) and joblock._alive(int(pid))


def kill_tree(pid):
    """the process and every process it started, as a stopped Claude task's tree is ended"""
    if WIN:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    else:
        with contextlib.suppress(OSError):
            os.killpg(os.getpgid(pid), signal.SIGKILL)


def wait(cond, s):
    t0 = time.time()
    while time.time() - t0 < s:
        if cond():
            return True
        time.sleep(0.25)
    return cond()


def shell(argv, env=None):
    """the 'shell' of a Claude session: runs the step's command (argv), prints its output - a pipe to us -, then sleeps -> Popen"""
    kw = {} if WIN else {"start_new_session": True}
    code = ("import subprocess, sys, time; r = subprocess.run(sys.argv[1:], capture_output=True, text=True, encoding='utf-8', "
            "errors='replace'); print(r.stdout + r.stderr, flush=True); time.sleep(120)")
    p = subprocess.Popen([PY, "-c", code] + list(argv), cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=env, **kw)
    KILL.append(p.pid)
    return p


def lines_until(p, word, s=60):
    """the shell's output lines up to the first one holding `word`"""
    got, t0 = [], time.time()
    while time.time() - t0 < s:
        ln = p.stdout.readline()
        if not ln:
            break
        got.append(ln.rstrip())
        if word in ln:
            break
    return got


# ------------------------------------------------------------------------------------------------ 1. the spawn helper
TICKS = os.path.join(TMP, "ticks.py")            # the step: 10 lines in 5 s, then FINISHED
SHELL = os.path.join(TMP, "shell.py")            # the shell: [go on stdin] the step through detach.spawn + a plain child, then sleeps
with open(TICKS, "w", encoding="utf-8") as fh:
    fh.write("import sys, time\nfor k in range(10):\n    print('tick', k, flush=True)\n    time.sleep(0.5)\nprint('FINISHED', flush=True)\n")
with open(SHELL, "w", encoding="utf-8") as fh:
    fh.write("""import subprocess, sys, time
root, py, ticks, log, plog, wait_go = sys.argv[1:7]
if wait_go == "1":
    sys.stdin.readline()
r = subprocess.run([py, "-c", f"import sys; sys.path.insert(0, {root!r}); from studio import detach; "
                    f"p = detach.spawn([sys.executable, '-u', {ticks!r}], {log!r}); print('CHILD', p.pid, flush=True)"],
                   capture_output=True, text=True)
print(r.stdout.strip() or ("ERR " + r.stderr[-300:].replace(chr(10), " ")), flush=True)
plain = subprocess.Popen([py, "-u", ticks], stdout=open(plog, "w"))
print("PLAIN", plain.pid, flush=True)
time.sleep(120)
""")


def finished(log):
    return "FINISHED" in (open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else "")


def part1():
    print("1. studio.detach.spawn: the step lives on when the shell that started it is killed")
    log, plog = os.path.join(TMP, "spawned.log"), os.path.join(TMP, "plain.log")
    kw = {} if WIN else {"start_new_session": True}
    p = subprocess.Popen([PY, SHELL, ROOT, PY, TICKS, log, plog, "0"], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", **kw)
    KILL.append(p.pid)
    got = lines_until(p, "PLAIN")
    pid = next((int(x.split()[1]) for x in got if x.startswith("CHILD ")), None)
    plain = next((int(x.split()[1]) for x in got if x.startswith("PLAIN ")), None)
    ok(bool(pid and plain), f"(setup) the shell started the step through detach.spawn, and a plain child ({got[-2:]})")
    kill_tree(p.pid)
    p.stdout.close()                                       # (the session's end of the shell's output pipe goes too)
    time.sleep(0.8)
    ok(not alive(p.pid) and bool(plain) and not alive(plain), "the shell and its plain child are dead (the tree kill is real)")
    ok(alive(pid), "the step started through detach.spawn still runs")
    done = wait(lambda: finished(log), 30)
    text = open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else ""
    ticks = sum(1 for x in text.splitlines() if x.startswith("tick "))
    ok(done and ticks == 10 and text.lstrip().startswith("---"),
       f"...finishes and its log is whole: a header line, 10 ticks, FINISHED ({ticks} ticks)")
    if not WIN:
        return
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateJobObjectW.restype = k32.OpenProcess.restype = wintypes.HANDLE

    class Basic(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", wintypes.DWORD), ("c", ctypes.c_size_t),
                    ("d", ctypes.c_size_t), ("e", wintypes.DWORD), ("f", ctypes.c_size_t), ("g", wintypes.DWORD), ("h", wintypes.DWORD)]

    class Ext(ctypes.Structure):
        _fields_ = [("Basic", Basic), ("Io", ctypes.c_uint64 * 6), ("p", ctypes.c_size_t), ("q", ctypes.c_size_t),
                    ("r", ctypes.c_size_t), ("s", ctypes.c_size_t)]
    base = getattr(sys, "_base_executable", PY)            # (the shell itself in the job, no .venv launcher in front of it)
    for name, flags in (("Claude Code's own job flags (kill on close, breakaway ok, silent breakaway)", 0x2000 | 0x800 | 0x1000 | 0x400),
                        ("a job that kills on close and allows a breakaway", 0x2000 | 0x800)):
        log = os.path.join(TMP, f"job_{flags}.log")
        s_ = subprocess.Popen([base, SHELL, ROOT, PY, TICKS, log, os.path.join(TMP, f"plain_{flags}.log"), "1"], cwd=ROOT,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
        KILL.append(s_.pid)
        job = k32.CreateJobObjectW(None, None)
        info = Ext()
        info.Basic.LimitFlags = flags
        h = k32.OpenProcess(0x0100 | 0x0001 | 0x1000, False, s_.pid)
        put = bool(job and k32.SetInformationJobObject(wintypes.HANDLE(job), 9, ctypes.byref(info), ctypes.sizeof(info))
                   and h and k32.AssignProcessToJobObject(wintypes.HANDLE(job), wintypes.HANDLE(h)))
        s_.stdin.write("go\n")
        s_.stdin.flush()
        got = lines_until(s_, "PLAIN")
        pid = next((int(x.split()[1]) for x in got if x.startswith("CHILD ")), None)
        k32.CloseHandle(wintypes.HANDLE(job))              # (the job's last handle: every process in it is ended)
        s_.stdout.close()
        time.sleep(0.8)
        ok(put and bool(pid) and not alive(s_.pid) and wait(lambda: finished(log), 30),
           f"{name}: the shell ends with its job, the step finishes (its log is whole)")
        if h:
            k32.CloseHandle(wintypes.HANDLE(h))


# ------------------------------------------------------------------------------------------------ 2. review redo --detach
FAKE = os.path.join(TMP, "fake_fetch.py")
with open(FAKE, "w", encoding="utf-8") as fh:
    fh.write('''"""a fake `python -m studio.fetch <slug> <ids>` for a redo: each shot nothing better ("kept", stamped), its heartbeat as the
real one keeps it (fetch_run.json), YTA_FAKE_FETCH_S seconds a shot"""
import json, os, sys, time
slug, ids = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
P = os.path.join("projects", slug)
with open(os.path.join(P, "fake_fetch_calls.txt"), "a", encoding="utf-8") as fh:
    fh.write(",".join(map(str, ids)) + "\\n")
fr = {"pid": os.getpid(), "started": round(time.time()), "what": "redo of shot(s) " + ",".join(map(str, ids)), "n": len(ids)}


def put(name, obj):
    """written whole, swapped in - retried while Windows refuses it (a reader has the file open), as the real fetch's _swap"""
    with open(os.path.join(P, name + ".tmp"), "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)
    for k in range(50):
        try:
            return os.replace(os.path.join(P, name + ".tmp"), os.path.join(P, name))
        except PermissionError:
            time.sleep(0.1)


def beat(**kw):
    fr.update(kw, beat=round(time.time()))
    put("fetch_run.json", fr)


beat(doing="starting", done=0)
for k, i in enumerate(ids):
    beat(doing=f"{k}/{len(ids)} shots - shot {i}", done=k)
    time.sleep(float(os.environ.get("YTA_FAKE_FETCH_S") or 1))
    reg = json.load(open(os.path.join(P, "sources.json"), encoding="utf-8"))
    reg[str(i)] = dict(reg.get(str(i)) or {}, kept=time.strftime("%H:%M:%S") + f".{time.time():.3f}", redo_at=round(time.time(), 3))
    put("sources.json", reg)
    print(f"[fake fetch] shot {i}: nothing better - keeps its old clip", flush=True)
beat(doing=f"{len(ids)}/{len(ids)} shots", done=len(ids), ended=round(time.time()), how="done")
''')


def project(slug, n=6):
    P = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media"))
    shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "text": f"line {i}", "must_show": f"thing {i}",
              "queries": [f"thing {i} landing"]} for i in range(1, n + 1)]
    reg = {}
    for i in range(1, n + 1):
        reg[str(i)] = {"platform": "youtube", "id": f"OLD{i:08d}", "title": f"old clip {i}", "channel": f"Channel {i}",
                       "file": f"media/shot_{i}.mp4", "from": 10.0, "to": 16.0, "kind": "video", "query": "q", "match": 0.3}
        with open(os.path.join(P, reg[str(i)]["file"]), "wb") as fh:
            fh.write(f"OLD{i}".encode() + bytes(64))
    jw(os.path.join(P, "plan.json"), {"subject": "Learjet 60", "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": n * 5.0 + 2, "words": []})
    jw(os.path.join(P, "job.json"), {"slug": slug, "id": slug, "status": "running", "stage": "review", "created": time.time(),
                                     "options": {"runner": "claude"}})
    sys.path.insert(0, ROOT)
    from studio import review as R
    jw(os.path.join(P, "review", "misses.json"), [
        {"id": i, "ok": False, "severity": "hard", "problem": "a different aircraft", "fix": f"thing {i}", "queries": [f"thing {i} aerial"],
         "batch": "b1", "route": "redo", "seen": R._seen_now(P, reg[str(i)])} for i in range(1, n + 1)])
    jw(os.path.join(P, "review", "split.json"), {"ids": None, "at": time.time() - 600, "full_at": time.time() - 600})
    return P


def fenv(per_shot):
    return dict(os.environ, YTA_REDO_FETCH_CMD=json.dumps([PY, FAKE]), YTA_FAKE_FETCH_S=str(per_shot), PYTHONIOENCODING="utf-8")


def check(slug):
    r = subprocess.run([PY, "-m", "app.status", "check", slug], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return r.stdout + r.stderr


def marks(P):
    return {m["id"]: m.get("redone") for m in jl(os.path.join(P, "review", "misses.json"), [])}


def part2():
    print("2. python -m studio.review redo <slug> --detach: the redo outlives the shell that started it")
    P = project("zz-dt-redo")
    p = shell([PY, "-m", "studio.review", "redo", "zz-dt-redo", "--detach"], env=fenv(3))
    got = lines_until(p, "watch it")
    pid = next((int(x.split("(pid ")[1].split(")")[0]) for x in got if "(pid " in x), None)
    ok(any("[detach] python -m studio.review redo zz-dt-redo runs on its own now" in x for x in got)
       and any(os.path.join("projects", "zz-dt-redo", "redo.log") in x for x in got)
       and any("python -m app.status check zz-dt-redo" in x for x in got),
       f"the console gets at once: it runs on its own (pid), its log projects/zz-dt-redo/redo.log, and how to watch it ({got[-1:]})")
    kill_tree(p.pid)
    p.stdout.close()
    time.sleep(0.5)
    ok(pid and alive(pid) and not alive(p.pid), "the shell is killed with its tree - the redo still runs")
    if not pid:
        return
    KILL.append(pid)
    wait(lambda: os.path.exists(os.path.join(P, "fetch_run.json")), 40)
    out = check("zz-dt-redo")
    ok("FOOTAGE: RUNNING" in out and "REDO: the line check's redo runs" in out and "VERDICT: running, not stuck" in out
       and "LOG: projects/zz-dt-redo/redo.log" in out,
       "app.status check sees it: the fetch's heartbeat RUNNING, the redo, its log - not stuck")
    fin = wait(lambda: not os.path.exists(os.path.join(P, "review", "redo_run.json")) and all(marks(P).values()), 120)
    log = open(os.path.join(P, "redo.log"), encoding="utf-8", errors="replace").read() if os.path.exists(os.path.join(P, "redo.log")) else ""
    ok(fin and set(marks(P).values()) == {"kept"} and "[review] redo done" in log and log.count("[fake fetch] shot") == 6,
       f"...it finishes: every row marked, the journal gone, the redo's and the fetch's output in redo.log ({marks(P)})")

    print("2b. the detached redo itself killed: app.status check says STOPPED + the command that carries it on")
    P = project("zz-dt-redo")
    r = subprocess.run([PY, "-m", "studio.review", "redo", "zz-dt-redo", "--detach"], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=fenv(2))
    pid = next((int(x.split("(pid ")[1].split(")")[0]) for x in r.stdout.splitlines() if "(pid " in x), None)
    KILL.append(pid)
    two = lambda: sum(1 for e in (jl(os.path.join(P, "sources.json"), {}) or {}).values() if isinstance(e, dict) and e.get("redo_at")) >= 2
    ok(r.returncode == 0 and pid and wait(two, 60), "(setup) a detached redo whose fetch finished 2 of its 6 shots")
    kill_tree(pid)
    time.sleep(0.5)
    out = check("zz-dt-redo")
    verdict = next((x for x in out.splitlines() if x.startswith("VERDICT:")), "")
    ok("REDO: STOPPED" in out and "carry on with: python -m studio.review redo zz-dt-redo --detach" in verdict
       and "finished shot(s) kept" in verdict, f"STOPPED, carry on with `review redo zz-dt-redo --detach` ({verdict[:170]})")
    r = subprocess.run([PY, "-m", "studio.review", "redo", "zz-dt-redo"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=fenv(0.1))
    calls = [x.strip() for x in open(os.path.join(P, "fake_fetch_calls.txt"), encoding="utf-8")] if os.path.exists(
        os.path.join(P, "fake_fetch_calls.txt")) else []
    rest = calls[-1].split(",") if calls else []
    ok(r.returncode == 0 and "carrying on the redo" in r.stdout and len(calls) == 2 and calls[0] == "1,2,3,4,5,6"
       and 0 < len(rest) <= 4 and set(marks(P).values()) == {"kept"},
       f"the carry-on fetches only the shots the killed redo never finished, then marks every row ({calls})")


def part3():
    print("3. the CLI: --detach relaunches the same command; refused while another process holds the video")
    got = []
    real = detach.relaunch
    detach.relaunch = lambda *a, **k: got.append((a, k)) or 4242
    try:
        for argv, mod in ((["studio/fetch.py", "zz-dt-cli", "3,4", "--retry-missing", "--detach"], "studio.fetch"),
                          (["studio/render_parts.py", "zz-dt-cli", "--only", "3", "--detach"], "studio.render_parts"),
                          (["studio/rushes.py", "catalog", "zz-dt-cli", "--detach"], "studio.rushes")):
            sys.argv, code = argv, None
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    runpy.run_module(mod, run_name="__main__")
            except SystemExit as e:
                code = e.code
            ok(code in (0, None) and got and got[-1][0][:4] == ("zz-dt-cli", mod, argv[1:], mod.split(".")[1])
               and (mod == "studio.fetch" or got[-1][1].get("root") == ROOT),
               f"python -m {mod} {' '.join(argv[1:])}: relaunched detached, its log projects/zz-dt-cli/{mod.split('.')[1]}.log "
               f"({got[-1] if got else None})")
        h = subprocess.Popen([PY, "-c", "import time; time.sleep(60)"])
        KILL.append(h.pid)
        jw(os.path.join(ROOT, "projects", "zz-dt-cli", ".fetch.lock"), {"pid": h.pid, "what": "footage fetch (studio.fetch)",
                                                                         "started": time.time()})
        n0, code = len(got), None
        sys.argv = ["studio/fetch.py", "zz-dt-cli", "--detach"]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                runpy.run_module("studio.fetch", run_name="__main__")
        except SystemExit as e:
            code = e.code
        ok(len(got) == n0 and "ALREADY RUNNING" in str(code), "a fetch of a project another live process holds: refused, nothing started")
        from studio import render_parts as RP                  # a render of the video by another live process (its fresh lock)
        r_ = subprocess.Popen([PY, "-c", "import time; time.sleep(60)"])
        KILL.append(r_.pid)
        lk = os.path.join(ROOT, "projects", "zz-dt-cli", f".render.{r_.pid}.lock")
        with open(lk, "w", encoding="utf-8") as fh:
            fh.write(f"{r_.pid} {time.time():.0f}")
        n0, code = len(got), None
        sys.argv = ["studio/render_parts.py", "zz-dt-cli", "--detach"]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                runpy.run_module("studio.render_parts", run_name="__main__")
        except SystemExit as e:
            code = e.code
        ok(len(got) == n0 and f"runs right now (pid {r_.pid})" in str(code) and "python -m app.status check zz-dt-cli" in str(code),
           "render_parts --detach while another live process renders the same video: refused (its pid, how to watch it), nothing "
           "started")
        ran, real_run = [], RP._run
        RP._run = lambda *a, **k: ran.append(a) or True
        try:
            with contextlib.redirect_stdout(io.StringIO()) as o1:
                r1 = RP.run("zz-dt-cli")
            with RP._RenderLock("zz-dt-cli"), contextlib.redirect_stdout(io.StringIO()):
                r2 = RP.run("zz-dt-cli", doctor=False)          # (the render doctor: a render inside this process's own render)
            n2 = len(ran)
            r_.kill()
            r_.wait(10)
            with contextlib.redirect_stdout(io.StringIO()):
                r3 = RP.run("zz-dt-cli")                       # (its lock still fresh, its process gone: a crashed render)
        finally:
            RP._run = real_run
        ok(r1 is False and f"STOPPED: a render of this video runs right now (pid {r_.pid})" in o1.getvalue() and r2 is True
           and n2 == 1 and r3 is True and len(ran) == 2 and not os.path.exists(os.path.join(ROOT, "projects", "zz-dt-cli", "render.log")),
           "render_parts.run while another live process renders the same video: refused before anything (render.log untouched); "
           "the render doctor's render inside this process's own render runs; a lock whose process is gone does not block")
    finally:
        detach.relaunch = real
    spawned = []
    real_spawn = detach.spawn
    detach.spawn = lambda args, log, env=None, cwd=None: spawned.append((args, log, env)) or type("P", (), {"pid": 77})()
    try:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            detach.relaunch("zz-dt-cli", "studio.fetch", ["zz-dt-cli", "3,4", "--detach"], "fetch")
    finally:
        detach.spawn = real_spawn
    a, log, env = spawned[0]
    ok(a == [sys.executable, "-u", "-m", "studio.fetch", "zz-dt-cli", "3,4"] and log == os.path.join("projects", "zz-dt-cli", "fetch.log")
       and env.get("PYTHONUNBUFFERED") == "1" and "python -m app.status check zz-dt-cli" in out.getvalue()
       and os.path.abspath(log) in out.getvalue(), "relaunch: the same command without --detach, unbuffered, into "
                                                   "projects/<slug>/fetch.log - and it says where and how to watch it")
    ok(env.get("YTA_DETACHED") == "studio.fetch", "relaunch: the detached step carries its module's marker (YTA_DETACHED=studio.fetch: "
                                                  f"its end is detach.ending's - 2026-11-15) ({env.get('YTA_DETACHED')!r})")
    P = project("zz-dt-live")
    h = subprocess.Popen([PY, "-c", "import time; time.sleep(60)"])
    KILL.append(h.pid)
    time.sleep(1.5)
    jw(os.path.join(P, "review", "redo_run.json"), {"v": 1, "started": time.time(), "targets": [1, 2], "before": {"1": {}, "2": {}},
                                                    "phase": "fetch", "pid": h.pid, "pid_at": time.time()})
    r = subprocess.run([PY, "-m", "studio.review", "redo", "zz-dt-live", "--detach"], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=fenv(0.1))
    ok(r.returncode != 0 and "runs right now" in (r.stdout + r.stderr) and not os.path.exists(os.path.join(P, "redo.log")),
       "`review redo <slug> --detach` while that video's redo runs: refused, nothing started")


# ------------------------------------------------------------------------------------------------ 4. a finished fetch that never closes
# (2026-11-15, bug mwfjey50: a member's fetch wrote its end mark and its last line, then its python.exe sat at 1 thread and 0 CPU for
# 40 min - and the `review redo --detach` waiting on it with it, RUNNING all along)
HANG = os.path.join(TMP, "hang_fetch.py")
with open(HANG, "w", encoding="utf-8") as fh:
    fh.write('''"""a fake `python -m studio.fetch <slug> <ids>` whose run ends (its end mark: fetch_run.json "how") and whose process then never
closes, as a member's finished fetch. YTA_FAKE_HOW its end ("" = none: still at work); YTA_FAKE_HANG=1 it never exits, else it exits
YTA_FAKE_AFTER s later with YTA_FAKE_RC; YTA_FAKE_PID another process's pid in its run file; YTA_FAKE_WRITE=0 no run file at all;
YTA_FAKE_STARTED_AGO=s an earlier run's file (started / ended that long ago) - with this process's pid: Windows gave it that pid"""
import json, os, sys, time
P = os.path.join("projects", sys.argv[1])
with open(os.path.join(P, "fake_pid.txt"), "w") as fh:
    fh.write(str(os.getpid()))
if os.environ.get("YTA_FAKE_WRITE") != "0":
    now = round(time.time()) - int(os.environ.get("YTA_FAKE_STARTED_AGO") or 0)
    fr = {"pid": int(os.environ.get("YTA_FAKE_PID") or os.getpid()), "started": now, "beat": now, "what": "redo of shot(s) " + sys.argv[2]}
    if os.environ.get("YTA_FAKE_HOW"):
        fr.update(ended=now, how=os.environ["YTA_FAKE_HOW"])
    with open(os.path.join(P, "fetch_run.json.tmp"), "w", encoding="utf-8") as fh:
        json.dump(fr, fh)
    for k in range(50):                      # (Windows: a reader holding it open blocks the swap for a moment)
        try:
            os.replace(os.path.join(P, "fetch_run.json.tmp"), os.path.join(P, "fetch_run.json"))
            break
        except PermissionError:
            time.sleep(0.1)
print("[fetch] the fake fetch's last line", flush=True)
if os.environ.get("YTA_FAKE_HANG") == "1":
    time.sleep(600)
time.sleep(float(os.environ.get("YTA_FAKE_AFTER") or 0))
sys.exit(int(os.environ.get("YTA_FAKE_RC") or 0))
''')


def fetch_case(slug, **env):
    """review._fetch of the fake fetch above (YTA_REDO_FETCH_CMD; YTA_FETCH_EXIT_GRACE 2 s) in a process of its own, as a redo runs
    it -> (its exit code - None when it never returned in 45 s -, seconds, what that process printed, the fake fetch's own pid)"""
    P = os.path.join(ROOT, "projects", slug)
    with contextlib.suppress(OSError):
        os.remove(os.path.join(P, "fake_pid.txt"))
    e = dict(os.environ, YTA_REDO_FETCH_CMD=json.dumps([PY, HANG]), YTA_FETCH_EXIT_GRACE="2", PYTHONIOENCODING="utf-8")
    e.update({k: str(v) for k, v in env.items()})
    code = (f"import sys; sys.path.insert(0, {ROOT!r}); from studio import review as R; rc = R._fetch({slug!r}, [1, 2]); "
            f"print('RC', rc, flush=True)")
    t = time.time()
    p = subprocess.Popen([PY, "-c", code], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                         errors="replace", env=e)
    KILL.append(p.pid)
    try:
        out = p.communicate(timeout=45)[0]
    except subprocess.TimeoutExpired:
        kill_tree(p.pid)
        try:
            out = (p.communicate(timeout=15)[0] or "") + "\n(never returned in 45 s)"
        except subprocess.TimeoutExpired:
            out = "(never returned in 45 s)"
    secs, out = time.time() - t, out or ""
    rc = next((int(x.split()[1]) for x in out.splitlines() if x.startswith("RC ") and x.split()[1].lstrip("-").isdigit()), None)
    try:
        with open(os.path.join(P, "fake_pid.txt")) as fh:
            fake = int(fh.read())
        KILL.append(fake)
    except (OSError, ValueError):
        fake = None
    return rc, secs, out, fake


def part4():
    print("4. review redo's fetch whose run ended but whose process never closes (bug mwfjey50): ended after the grace")
    slug = "zz-dt-hang"
    P = os.path.join(ROOT, "projects", slug)
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(P)
    tail = lambda out: out.strip().replace("\n", " | ")[-170:]
    rc, s, out, fake = fetch_case(slug, YTA_FAKE_HOW="done", YTA_FAKE_HANG=1)
    ok(rc == 0 and s < 40 and bool(fake) and not alive(fake) and "did not close" in out,
       f"its run says done, its process never closes: the redo ends it after the grace with every process it started (the Python "
       f"behind the .venv launcher too) and goes on with exit 0 - its shots are written ({rc}, {s:.0f} s: {tail(out)})")
    rc, s, out, fake = fetch_case(slug, YTA_FAKE_HOW="error: a test error", YTA_FAKE_HANG=1)
    ok(rc == 1 and s < 40 and bool(fake) and not alive(fake), f"its run says error, its process never closes: ended, exit 1 ({rc}, {s:.0f} s)")
    rc, s, out, fake = fetch_case(slug, YTA_FETCH_EXIT_GRACE="5", YTA_FAKE_HOW="done", YTA_FAKE_AFTER="1", YTA_FAKE_RC="3")
    ok(rc == 3 and "did not close" not in out, f"a fetch that closes by itself within the grace keeps its own exit code ({rc})")
    # (review 2026-11-15: the earlier run's file held the selftest's own pid - the pid check alone refused it, so the start-time
    # check was never tested. Here its pid IS this fetch's - Windows gave the finished run's pid to it - and only its start time,
    # an hour before this fetch began, tells the two apart)
    rc, s, out, fake = fetch_case(slug, YTA_FAKE_STARTED_AGO="3600", YTA_FAKE_HOW="done", YTA_FAKE_AFTER="5", YTA_FAKE_RC="4")
    ok(rc == 4 and s >= 5 and "did not close" not in out,
       f"an earlier run's finished run file whose pid is now this fetch's (Windows reuses pids) is not this run's: its start time "
       f"says so - the fetch runs to its own end ({rc}, {s:.0f} s)")
    rc, s, out, fake = fetch_case(slug, YTA_FAKE_PID=str(os.getpid()), YTA_FAKE_HOW="done", YTA_FAKE_AFTER="5", YTA_FAKE_RC="4")
    ok(rc == 4 and s >= 5 and "did not close" not in out,
       f"a fresh finished run file of another process (not this fetch, nor the Python its .venv launcher started) is not this "
       f"run's ({rc}, {s:.0f} s)")
    rc, s, out, fake = fetch_case(slug, YTA_FAKE_AFTER="5", YTA_FAKE_RC="0")
    ok(rc == 0 and s >= 5 and "did not close" not in out,
       f"a fetch still at work (its run file has no end yet) is never touched ({rc}, {s:.0f} s)")


# ------------------------------------------------------------------------------------------------ 5. hard_exit / ending
ENDER = os.path.join(TMP, "ender.py")            # a step's end: plain = as Python ends it; hard = detach.hard_exit(7)
STEP = os.path.join(TMP, "zzdt_step.py")         # a detached step's __main__ in miniature: python -m zzdt_step <ok|exit|error> [stuck]
with open(ENDER, "w", encoding="utf-8") as fh:
    fh.write(f'''"""a step's end: an atexit hook, a thread that ends in 0.5 s, a file it keeps open (fetch's crash log) and another one, its
last line in a redirected stdout with no flush - and a teardown that never ends (an object's __del__ waits on a lock forever, at 0 CPU:
time.sleep fails there on Windows), as a member's finished fetch's never ended. plain: it ends as Python ends it; hard:
detach.hard_exit(7) - and a thread that never ends (the wait for them is bounded)"""
import atexit, os, sys, threading, time
sys.path.insert(0, {ROOT!r})
from studio import detach
mark, mode = sys.argv[1], sys.argv[2]


def note(s):
    with open(mark, "a", encoding="utf-8") as fh:
        fh.write(s + "\\n")


atexit.register(note, "atexit ran")
threading.Thread(target=lambda: (time.sleep(0.5), note("thread done"))).start()
if mode == "hard":
    threading.Thread(target=time.sleep, args=(600,)).start()


class Stuck:
    def __del__(self, _lock=threading.Lock()):
        _lock.acquire()
        _lock.acquire()


STUCK = Stuck()
crash = open(mark + ".crash", "a", encoding="utf-8")
crash.write("crash log header\\n")
other = open(mark + ".other", "w", encoding="utf-8")
other.write("another file's last bytes")
sys.stdout.write("the step's last line")
if mode == "hard":
    detach.hard_exit(7, [crash])
''')
with open(STEP, "w", encoding="utf-8") as fh:
    fh.write(f'''"""a detached step's __main__ in miniature: its work inside detach.ending("zzdt_step"); stuck = a teardown that never ends"""
import os, sys, threading
sys.path.insert(0, {ROOT!r})
from studio import detach
mode = (sys.argv[1:2] or ["ok"])[0]
if "stuck" in sys.argv[2:]:
    class Stuck:
        def __del__(self, _lock=threading.Lock()):
            _lock.acquire()
            _lock.acquire()
    STUCK = Stuck()
print("marker:", os.environ.get("YTA_DETACHED"), flush=True)
with detach.ending("zzdt_step"):
    print("work done", flush=True)
    if mode == "exit":
        sys.exit("[zzdt] stopped: a message")
    if mode == "error":
        raise RuntimeError("boom")
print("after the block", flush=True)
''')


def part5():
    print("5. detach.hard_exit / ending: a finished step ends even when its teardown never would (bug mwfjey50)")
    mark, outf = os.path.join(TMP, "ender.mark"), os.path.join(TMP, "ender.out")
    rd = lambda p: open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else ""

    def ender(mode, env=None, s=30):
        for f in (mark, mark + ".crash", mark + ".other"):
            with contextlib.suppress(OSError):
                os.remove(f)
        with open(outf, "w", encoding="utf-8") as so:
            p = subprocess.Popen([PY, ENDER, mark, mode], cwd=ROOT, stdout=so, stderr=subprocess.STDOUT, env=env)
        KILL.append(p.pid)
        t = time.time()
        try:
            rc = p.wait(timeout=s)
        except subprocess.TimeoutExpired:
            rc = None
            kill_tree(p.pid)
        return rc, time.time() - t, {k: rd(f) for k, f in (("mark", mark), ("out", outf), ("crash", mark + ".crash"),
                                                           ("other", mark + ".other"))}
    rc, s, got = ender("plain", s=8)
    ok(rc is None and "atexit ran" in got["mark"] and "thread done" in got["mark"] and "the step's last line" in got["out"],
       f"(the control) the same step ended as Python ends it: its atexit hook ran, its thread was waited for, its last line written "
       f"- then its teardown never ends: the hang is real ({rc}, {got['mark'].split()})")
    rc, s, got = ender("hard", dict(os.environ, YTA_EXIT_JOIN_S="1"))
    ok(rc == 7 and s < 25 and "atexit ran" in got["mark"] and "thread done" in got["mark"] and "the step's last line" in got["out"]
       and "crash log header" in got["crash"] and "another file's last bytes" in got["other"],
       f"hard_exit(7): the atexit hooks ran, the thread that ends was waited for (one that never ends: the wait is bounded), the "
       f"crash log, another open file and the redirected stdout are written - and the process ends with 7 although its teardown "
       f"would never end ({rc}, {s:.1f} s, {got['mark'].split()}, {got['out'][-30:]!r})")

    def step(argv, marker=None, s=25):
        env = {k: v for k, v in os.environ.items() if k != "YTA_DETACHED"}
        if marker:
            env["YTA_DETACHED"] = marker
        p = subprocess.Popen([PY] + argv, cwd=TMP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                             errors="replace", env=env)
        KILL.append(p.pid)
        try:
            return p.communicate(timeout=s)[0], p.returncode
        except subprocess.TimeoutExpired:
            kill_tree(p.pid)
            return "(never ended)", None
    out, rc = step(["-m", "zzdt_step", "ok", "stuck"], "zzdt_step")
    ok(rc == 0 and "work done" in out and "after the block" not in out,
       f"ending: the run relaunch started for this module (its marker) ends right after its work, exit 0 - its teardown skipped ({rc})")
    out, rc = step(["-m", "zzdt_step", "exit", "stuck"], "zzdt_step")
    ok(rc == 1 and "[zzdt] stopped: a message" in out, f"...a sys.exit(message) in its work: the message, exit 1 - as Python ends ({rc})")
    out, rc = step(["-m", "zzdt_step", "error", "stuck"], "zzdt_step")
    ok(rc == 1 and "Traceback" in out and "RuntimeError: boom" in out, f"...an error in its work: its traceback, exit 1 ({rc})")
    for argv, marker, what in ((["-m", "zzdt_step", "ok"], None, "a console run (no marker)"),
                               (["-m", "zzdt_step", "ok"], "studio.review", "a step another detached step started (the other's marker)"),
                               (["-c", "import zzdt_step"], "zzdt_step", "an import from another module"),
                               ([STEP, "ok"], "zzdt_step", "the file run as a script")):
        out, rc = step(argv, marker)
        ok(rc == 0 and "work done" in out and "after the block" in out, f"ending: {what} never ends there - the step goes on as before")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        pid = detach.relaunch("zz-dt-hard", "zzdt_step", ["ok", "stuck", "--detach"], "fetch", root=TMP)
    KILL.append(pid)
    log = os.path.join(TMP, "projects", "zz-dt-hard", "fetch.log")
    gone = wait(lambda: not alive(pid), 30)
    text = rd(log)
    ok(gone and "marker: zzdt_step" in text and "work done" in text and "after the block" not in text,
       f"relaunch: the detached step carries its module's marker and ends by itself at the end of its work - although its teardown "
       f"would never end ({gone}, {text.strip()[-90:]!r})")
    for mod in ("studio.fetch", "studio.review", "studio.render_parts", "studio.rushes"):
        src = rd(os.path.join(ROOT, *mod.split(".")) + ".py")
        main_ = src.split('\nif __name__ == "__main__":', 1)[1] if '\nif __name__ == "__main__":' in src else ""
        ok(f'ending("{mod}"' in main_, f"python -m {mod}: its detached run ends through detach.ending(\"{mod}\")")


# ------------------------------------------------------------------------------------------------ 6. the page job, the line
# (2026-11-15, bug mwfjey50 part 2: the page pipeline (app/jobs.py) and the assembly line (studio/assembly.py) start studio.fetch as a
# child they wait on - without its marker it never ended the hard way there, and one that never closed held the page job / the line)
NOLANE = os.path.join(TMP, "nolane_fetch.py")   # (review 2026-11-15) the REAL fetch() stopped by stale logins, then never closing
with open(NOLANE, "w", encoding="utf-8") as fh:
    fh.write(f'''"""`python -m studio.fetch <slug> <ids>` as the page job runs it, stopped as when every proxy's saved login looks
stale: the REAL fetch() - its journal and its end - with only its work made up (_fetch_once raises NoLane; no subject films, no
sourcing queue: no network), and its process never closes after its end mark (the project lock's exit never returns)"""
import contextlib, os, sys, time
sys.path.insert(0, {ROOT!r})
from studio import fetch as F, joblock
slug = sys.argv[1]
with open(os.path.join("projects", slug, "fake_pid.txt"), "w") as fh:
    fh.write(str(os.getpid()))
real_hold = joblock.hold


def nolane(*a, **k):
    raise F.NoLane("[fetch] no download lane could reach YouTube: the proxies' saved YouTube logins look stale (the selftest)")


@contextlib.contextmanager
def hold(*a, **k):
    try:
        with real_hold(*a, **k):
            yield
    finally:
        time.sleep(600)


F._fetch_once, F.subject_films, joblock.hold = nolane, (lambda *a, **k: None), hold
joblock.sourcing_turn = lambda *a, **k: contextlib.nullcontext()
try:
    F.fetch(slug, [int(x) for x in sys.argv[2].split(",")])
except F.NoLane as e:                        # (as its __main__ ends it - never reached here: its exit never returns)
    print(e, flush=True)
    sys.exit(5)
''')


class _Ended:
    """a captured child that has already ended with rc (its output: one [fetch] line)"""

    def __init__(self, rc):
        self.pid, self.returncode, self.stdout = 4242, rc, iter(["[fetch] shot 1: a new clip\n"])

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        return self.returncode


class _Stop(Exception):
    """the captured start of the assembly line's main fetch: the line goes no further"""


def _fake_pid(P):
    """the hang fake's own pid (projects/<slug>/fake_pid.txt), kept for the final kill"""
    try:
        with open(os.path.join(P, "fake_pid.txt")) as fh:
            pid = int(fh.read())
    except (OSError, ValueError):
        return None
    KILL.append(pid)
    return pid


def part6():
    print("6. the page's footage step and the assembly line: the fetch they wait on ends the hard way too; one that never closes "
          "is ended")
    from app import jobs as J
    from studio import assembly as A, gta6 as G6, render_parts as RP, review as R, slice as SL
    mk, real_popen, real_py = detach.MARK, subprocess.Popen, J.py
    os.environ.pop(mk, None)                              # (this selftest's own environment carries no step's marker)
    rd = lambda p: open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else ""
    slug, sa = "zz-dt-job", "zz-dt-asm"
    P, Pa = project(slug, 4), project(sa, 4)
    j = {"id": slug, "slug": slug, "options": {}, "stages": {"fetch": {}}}
    J.RT[slug] = {}
    got, rcs = [], []

    def capture(args, **kw):
        got.append((list(args), dict(kw.get("env") or {})))
        return _Ended(rcs.pop(0) if rcs else 0)

    def fetch_err(**kw):
        try:
            J.s_fetch(j, **kw)
        except RuntimeError as e:
            return str(e)
        return None
    keep = G6.needs_pack, G6.wants
    subprocess.Popen = capture                            # (app/jobs.py and studio/assembly.py start their children through it)
    G6.needs_pack = G6.wants = lambda s: False            # (no GTA 6 pack step before the first pass)
    try:
        errs = [fetch_err(redo=[1, 2]), fetch_err(qc=False)]
        J.run_proc(j, J.py("-c", "print(1)"))
        rcs[:] = [5, 1]
        errs += [fetch_err(redo=[1]), fetch_err(redo=[1])]
    except Exception as e:                                # noqa: BLE001
        errs = [f"{type(e).__name__}: {e}"]
    finally:
        subprocess.Popen = real_popen
        G6.needs_pack, G6.wants = keep
    fx = [e for a, e in got if a[1:4] == ["-u", "-m", "studio.fetch"]]
    ok(len(fx) == 4 and all(e.get(mk) == "studio.fetch" for e in fx),
       f"the page's footage step (app/jobs.py s_fetch: the first pass, a redo): the fetch it waits on carries its module's marker "
       f"({mk}=studio.fetch) - it ends the hard way right after its work, as a --detach run does ({[e.get(mk) for e in fx]})")
    oth = [e for a, e in got if a[1:3] == ["-u", "-c"]]
    ok(len(oth) == 1 and mk not in oth[0], "...another step of a page job does not get it")
    ok(len(errs) == 4 and errs[:2] == [None, None] and "No download lane could reach YouTube" in str(errs[2])
       and "The footage step stopped (exit code 1)" in str(errs[3]),
       f"...the fetch's exit codes keep their meaning: 0 goes on, 5 = no download lane (stale logins), another = the step stopped - "
       f"named from the fetch's own lines (2026-12-01: app/jobs.py fetch_failed; none says an error here: its exit code) "
       f"({[str(e)[:40] if e else e for e in errs]})")
    seen, real_fw = [], R._fetch_wait
    R._fetch_wait = lambda slug_, argv, env: (seen.append((argv, env)), 0)[1]
    os.environ[mk] = "studio.review"                      # (a detached redo: its own marker)
    try:
        R._fetch(slug, [1, 2])
    finally:
        R._fetch_wait = real_fw
        os.environ.pop(mk, None)
    ok(len(seen) == 1 and seen[0][0][-4:] == ["-m", "studio.fetch", slug, "1,2"] and seen[0][1].get(mk) == "studio.fetch"
       and seen[0][1].get("YTA_FETCH_NO_SHEETS") == "1",
       f"review redo's fetch - a detached redo's too - carries the fetch's own marker, not the redo's "
       f"({seen[0][1].get(mk) if seen else None!r})")

    def page(call, s, **envs):
        """call() as the page job runs it (envs in this process's environment - run_proc's children get it; job.log and the fake's
        files fresh) -> (what it returned or raised, seconds, job.log); one still waiting after s is stopped as the page's Stop does
        (the job's cancel)"""
        old = {k: os.environ.get(k) for k in envs}
        os.environ.update({k: str(v) for k, v in envs.items()})
        for f in ("job.log", "fake_pid.txt", "fetch_run.json"):
            with contextlib.suppress(OSError):
                os.remove(os.path.join(P, f))
        tm = threading.Timer(s, lambda: j.update(cancel=True))
        tm.start()
        t = time.time()
        try:
            res = call()
        except J.Cancelled:
            res = f"(still waiting after {s} s - stopped as the page's Stop does)"
        except Exception as e:                            # noqa: BLE001 - its message (s_fetch: a RuntimeError)
            res = f"{type(e).__name__}: {e}"
        finally:
            tm.cancel()
            j.pop("cancel", None)
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        return res, time.time() - t, rd(os.path.join(P, "job.log"))
    J.py = lambda *a: ([PY, "-u", HANG] + list(a[2:])) if a[:2] == ("-m", "studio.fetch") else real_py(*a)
    try:                                                  # (the page's fetch = the fake of part 4, as run_proc runs it: cwd ROOT)
        res, s, log = page(lambda: J.s_fetch(j, redo=[1, 2]), 20, YTA_FETCH_EXIT_GRACE=2, YTA_FAKE_HOW="done", YTA_FAKE_HANG=1)
        fake = _fake_pid(P)
        ok(res is None and s < 18 and bool(fake) and not alive(fake) and "did not close" in log
           and "the fake fetch's last line" in log,
           f"the page's fetch whose run says done but whose process never closes: the page job ends it after the grace (with every "
           f"process it started), says so in its log and goes on - its shots are written; the fetch's last line is in the log "
           f"({str(res)[:70]}, {s:.0f} s)")
        res, s, log = page(lambda: J.s_fetch(j, redo=[1, 2]), 20, YTA_FETCH_EXIT_GRACE=2, YTA_FAKE_HOW="error: a test error",
                           YTA_FAKE_HANG=1)
        fake = _fake_pid(P)
        ok("The footage step stopped: a test error" in str(res) and s < 18 and bool(fake) and not alive(fake)
           and "did not close" in log,
           f"...its run says error: ended, and the step fails as an exit 1 does - with its run's own error (2026-12-01) "
           f"({str(res)[:70]}, {s:.0f} s)")
        res, s, log = page(lambda: J.s_fetch(j, redo=[1, 2]), 20, YTA_FETCH_EXIT_GRACE=5, YTA_FAKE_HOW="done", YTA_FAKE_AFTER=1,
                           YTA_FAKE_RC=5)
        ok("No download lane could reach YouTube" in str(res) and "did not close" not in log,
           f"...one that closes by itself within the grace keeps its own exit code (5: no download lane) ({str(res)[:70]})")
        # (review 2026-11-15) the real fetch stopped by stale proxy logins (NoLane, exit 5) whose process never closed counted as an
        # exit 1: the page said "Footage search failed" and the member pressed Resume without refreshing the logins
        J.py = lambda *a: ([PY, "-u", NOLANE] + list(a[2:])) if a[:2] == ("-m", "studio.fetch") else real_py(*a)
        res, s, log = page(lambda: J.s_fetch(j, redo=[1, 2]), 30, YTA_FETCH_EXIT_GRACE=2)
        fake, how = _fake_pid(P), str(jl(os.path.join(P, "fetch_run.json"), {}).get("how"))
        ok("No download lane could reach YouTube" in str(res) and s < 25 and bool(fake) and not alive(fake)
           and "did not close" in log and how.startswith("stopped: no download lane"),
           f"...the REAL fetch stopped by stale proxy logins (its NoLane end) whose process never closes: ended after the grace, "
           f"and the page still says to refresh the logins - the exit code its run gives that end (5), never a plain 'Footage "
           f"search failed' ({str(res)[:70]}, {s:.0f} s, {how[:40]})")
    finally:
        J.py = real_py
    from studio import fetch as F                          # (the run file's exit code: the REAL fetch(), its work made up)
    keep, ends = (F._fetch_once, F.subject_films, F._net_ok, joblock.sourcing_turn), {}

    def raising(e):
        def work(*a, **k):
            raise e
        return work
    F.subject_films, F._net_ok = (lambda *a, **k: None), (lambda *a, **k: True)      # (no network)
    joblock.sourcing_turn = lambda *a, **k: contextlib.nullcontext()
    try:
        for name, work in (("done", lambda *a, **k: None), ("no lane", raising(F.NoLane("[fetch] no lane (the selftest)"))),
                           ("error", raising(ValueError("boom (the selftest)"))),
                           ("sys.exit", raising(SystemExit("[fetch] stopped (the selftest)"))),
                           ("Ctrl+C", raising(KeyboardInterrupt()))):
            F._fetch_once = work
            with contextlib.suppress(BaseException), contextlib.redirect_stdout(io.StringIO()):
                F.fetch(slug, [1, 2])
            d = jl(os.path.join(P, "fetch_run.json"), {})
            ends[name] = (str(d.get("how"))[:30], d.get("rc"))
    finally:
        F._fetch_once, F.subject_films, F._net_ok, joblock.sourcing_turn = keep
    ok(ends.get("done") == ("done", 0) and ends.get("no lane", ("", None))[1] == 5
       and ends["no lane"][0].startswith("stopped: no download lane") and ends.get("error", ("", None))[1] == 1
       and ends.get("sys.exit", ("", None))[1] == 1 and ends.get("Ctrl+C") == ("stopped by hand (Ctrl+C)", None),
       f"the REAL fetch's run file holds the exit code `python -m studio.fetch` ends with beside how it ended - done 0, no "
       f"download lane 5, an error or a sys.exit message 1, none for Ctrl+C: what the watch counts a fetch it ends as ({ends})")
    run = lambda argv, **kw: (lambda: J.run_proc(j, [PY, "-u", "-m", "zzdt_step"] + argv, cwd=TMP, interval=0.2, **kw))
    res, s, log = page(run(["ok", "stuck"], step="zzdt_step"), 20)
    ok(res == 0 and s < 15 and "marker: zzdt_step" in log and "work done" in log and "after the block" not in log,
       f"run_proc(step=<module>): the step the page job waits on gets that module's marker and ends right after its work although "
       f"its teardown would never end - exit 0, its output in the job's log ({str(res)[:70]}, {s:.1f} s)")
    res, s, log = page(run(["ok", "stuck"]), 6)
    ok("still waiting" in str(res) and "after the block" in log,
       f"(the control) the same step started without it: its teardown never ends and the page job would wait on it until stopped "
       f"({str(res)[:60]})")
    res, s, log = page(run(["exit", "stuck"], step="zzdt_step"), 20)
    ok(res == 1 and "[zzdt] stopped: a message" in log, f"...a sys.exit(message) in its work: the message, exit 1 ({str(res)[:70]})")
    J.RT.pop(slug, None)

    L = A.Line(sa, parts=2)
    fe = L._fenv()
    ok(fe.get(mk) == "studio.fetch" and fe.get("YTA_FETCH_NO_SHEETS") == "1"
       and (fe.get("YTA_FETCH_INBOX") == L.inbox or not A.INJECT),
       f"the assembly line (studio/assembly.py): the environment of its fetches carries the marker too - beside no contact sheets "
       f"and its inbox, as before ({fe.get(mk)!r})")
    got.clear()
    subprocess.Popen = capture
    try:
        L.st = {1: {"state": "reviewed", "misses": [1]}, 2: {"state": "fetching"}}
        L.redo_targets = lambda k: [1]
        with contextlib.redirect_stdout(io.StringIO()):
            L.start_redo()                                # (a part reviewed while no fetch runs: ONE redo fetch)
    except Exception as e:                                # noqa: BLE001
        got.append((["(start_redo)", type(e).__name__, str(e)[:80]], {}))
    finally:
        subprocess.Popen = real_popen
        R.SUB = ""
    keep = SL.slice_project, RP.sweep_tmp, RP.auto_jobs
    shutil.rmtree(os.path.join(Pa, "assembly"), ignore_errors=True)

    def stop(args, **kw):
        capture(args, **kw)
        raise _Stop()
    subprocess.Popen = stop
    SL.slice_project, RP.sweep_tmp, RP.auto_jobs = (lambda *a, **k: None), (lambda *a, **k: (0, 0)), (lambda *a, **k: 1)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            A.Line(sa, parts=2).run()                     # (a fresh line: its main fetch starts first)
    except _Stop:
        pass
    except Exception as e:                                # noqa: BLE001
        got.append((["(run)", type(e).__name__, str(e)[:80]], {}))
    finally:
        subprocess.Popen = real_popen
        SL.slice_project, RP.sweep_tmp, RP.auto_jobs = keep
        os.chdir(ROOT)
    fx = [(a, e) for a, e in got if a[1:4] == ["-u", "-m", "studio.fetch"]]
    ok(len(fx) == 2 and fx[0][0][-2:] == [sa, "1"] and fx[1][0][-1] == sa and all(e.get(mk) == "studio.fetch" for a, e in fx),
       f"...both fetches it starts and waits on - a redo fetch (start_redo) and the main fetch (run) - carry it "
       f"({[(a[-2:], e.get(mk)) for a, e in got]})")

    def line(s, **envs):
        """the assembly line's main fetch = the fake of part 4 (its environment: the line's + envs), watched as the line's loop does
        (watch_fetch) until the line closes it or s pass -> (closed with main_done, seconds, the fake's pid, assembly/times.log)"""
        old = A._ENV, os.environ.get("YTA_FETCH_EXIT_GRACE")
        A._ENV = dict(A._ENV, **{k: str(v) for k, v in envs.items()})
        os.environ["YTA_FETCH_EXIT_GRACE"] = str(envs.get("YTA_FETCH_EXIT_GRACE", 2))
        shutil.rmtree(os.path.join(Pa, "assembly"), ignore_errors=True)
        for f in ("fake_pid.txt", "fetch_run.json"):
            with contextlib.suppress(OSError):
                os.remove(os.path.join(Pa, f))
        t, p = time.time(), None
        try:
            Lh = A.Line(sa, parts=2)
            with open(os.path.join(Lh.dir, "fetch.log"), "w", encoding="utf-8") as lg:
                p = Lh._popen_fetch([PY, HANG, sa, "1,2"], lg)
            KILL.append(p.pid)
            Lh.fetch = (p, "main", {})
            while Lh.fetch is not None and time.time() - t < s:
                with contextlib.redirect_stdout(io.StringIO()):
                    Lh.watch_fetch()
                time.sleep(0.3)
            res = Lh.fetch is None and Lh.main_done
        except Exception as e:                            # noqa: BLE001
            res = f"{type(e).__name__}: {e}"
        finally:
            A._ENV = old[0]
            if old[1] is None:
                os.environ.pop("YTA_FETCH_EXIT_GRACE", None)
            else:
                os.environ["YTA_FETCH_EXIT_GRACE"] = old[1]
            if p is not None and p.poll() is None:
                kill_tree(p.pid)
        return res, time.time() - t, _fake_pid(Pa), rd(os.path.join(Pa, "assembly", "times.log"))
    res, s, fake, tl = line(20, YTA_FAKE_HOW="done", YTA_FAKE_HANG=1)
    ok(res is True and s < 15 and bool(fake) and not alive(fake) and "did not close" in tl and "fetch done" in tl
       and "fetch done (exit" not in tl,
       f"the line's fetch whose run says done but whose process never closes: the line ends it after the grace and goes on (fetch "
       f"done, exit 0 - its shots are written) ({str(res)[:70]}, {s:.0f} s)")
    res, s, fake, tl = line(20, YTA_FAKE_HOW="error: a test error", YTA_FAKE_HANG=1)
    ok(res is True and s < 15 and bool(fake) and not alive(fake) and "fetch done (exit 1" in tl,
       f"...its run says error: ended, counted as exit 1 ({str(res)[:70]}, {s:.0f} s)")
    res, s, fake, tl = line(20, YTA_FETCH_EXIT_GRACE=5, YTA_FAKE_HOW="done", YTA_FAKE_AFTER=1, YTA_FAKE_RC=3)
    ok(res is True and "did not close" not in tl and "fetch done (exit 3" in tl,
       f"...one that closes by itself within the grace keeps its own exit code ({str(res)[:70]})")


def main():
    pick = [a for a in sys.argv[1:] if a.isdigit()]      # (detach_selftest.py 4 6: those parts only)
    try:
        for part in (part1, part2, part3, part4, part5, part6):
            if pick and part.__name__[4:] not in pick:
                continue
            try:
                part()
            except Exception as e:                         # noqa: BLE001
                ok(False, f"{part.__name__} crashed: {type(e).__name__}: {str(e)[:200]}")
    finally:
        for pid in KILL:
            if pid and alive(pid):
                kill_tree(pid)
        time.sleep(0.5)
        for n in NAMES:
            shutil.rmtree(os.path.join(ROOT, "projects", n), ignore_errors=True)
        shutil.rmtree(TMP, ignore_errors=True)
    print(("ALL OK" if not FAILED else f"FAILED {len(FAILED)} of") + f" ({N[0]} checks)")
    for f in FAILED:
        print("  -", f)
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
