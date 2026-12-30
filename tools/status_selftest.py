"""app.status on requests the page never wrote + "is my video stuck?" (2026-11-09) - offline, temp projects zz-st-* (removed after).

    .venv\\Scripts\\python.exe tools\\status_selftest.py      -> "ALL OK (N checks)" or the failed checks

1. a request written by hand in the console (no stages, null keys): list / start / set / done never crash, and fill in what the
   page needs (id, created, runner, the 8 stages) - a member's 'done' crashed on one, and the page never listed it
2. another desk's request (a podcast): progress never writes the catalog's stages into it; app.status start / set / done / error
   refuse it and name its desk
3. python -m app.status check <slug>: RUNNING (an alive heartbeat of a process of THIS video - a .venv launcher's Python too -,
   the pace, the time left) / STOPPED (an old heartbeat, a dead process or a reused pid: the command that carries on, --detach - a
   redo only its shots not done yet, through review redo when they are the line check's misses; the console redo's journal:
   `review redo <slug> --detach`, one written on the member's other PC never runs here; a --detach step's log and its last line) /
   waiting for its turn / a new run holding
   the project lock / a render part that failed twice (render only those parts) / done - and what is CURRENT wins: a finished
   video or a live internet wait over an old stopped journal or an old render STOP; an Autopilot video the studio resumes itself;
   an old cloud attempt (stopped, refused) never hides the verdict of a render on this PC since - the cloud verdict only while
   the request's line is the cloud run's own
4. (2026-11-15, bug mwfjey50) a footage run whose run file says it ended over 2 min ago while its process still runs: "the fetch
   finished but its process did not close (pid N) - stop it: <this OS's command>" instead of RUNNING - alone (a --detach fetch)
   and under a redo that waits on it (the verdict agrees); no such line while the fetch still works, for a run that ended a moment
   ago, or for an old finished run whose process is gone. Review 2026-11-15: the command as printed works in Claude's Bash tool
   (Git Bash on Windows read /F /T /PID as paths - it is run there and the process is gone); the rest of the verdict follows it
   (a stopped redo's carry-on, the stand-ins' --retry-skipped; a live redo carries on by itself - never a 2nd redo); an old run's
   pid that a newer process got (a render of this video) or a PC that could not list its processes: never a stop command; the redo
   is a process of its own (each helper its own pid file - the 2nd one read the 1st one's pid)
5. (review 2026-11-15) a `rushes catalog --detach`: running while its process lives (never an old stopped fetch's carry-on then);
   once it is gone, its log's last run says it finished, or STOPPED + the command that carries it on
6. (2026-11-23, Reaper Intelligence Phase 1) the member's taste (studio.taste, a temp YTA_TASTE_DIR for the whole test): show
   prints the TASTE block right after RULES (never for a TOOLS desk's request, never with the taste off, never a stop on a broken
   taste.json; it writes no snapshot; with no rules its header says the taste beats the style's defaults; a hand-built Viet
   Documentary: Claude follows the lines itself), rules prints the lines under the rules (another desk's request: its sound
   lines; no rules + a taste: "follow the style" gives way to it), done's TASTE APPLIED (from what each reader noted in the
   snapshot) says "applied" only for what code checked, "not applied" for what it found against it (a template plan.json still
   uses - an overlay too -, a typo), "asked the planners for" / "asked the sound pass for" only for a line that reader got, "not
   sent" for a line the cap cut or no planner read (a video planned before the update, the sound pass alone), nothing for a
   video planned without it, and the one-time BETA line once - never to a member who used add (then forget)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, signal, socket, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
PROJ = os.path.join(ROOT, "projects")
PY = sys.executable
TASTE_TMP = tempfile.mkdtemp(prefix="status_selftest_taste_")       # (2026-11-23) the member's taste (studio.taste): every `show` /
os.environ["YTA_TASTE_DIR"] = os.path.join(TASTE_TMP, "taste")      # `done` of this test reads + writes a temp one, never this PC's
os.environ.pop("YTA_TASTE", None)                                    # (done marks the one-time BETA line as said)
os.environ["YTA_SCENEMEM_DIR"] = os.path.join(TASTE_TMP, "scenemem")   # (RI3 M1-1d) the scene memory too: a temp one, never this PC's
os.environ["YTA_NO_LANE_PRETEST"] = "1"                             # (2026-11-28) app.status start's background lane test (studio/lanecheck.py): never this PC's proxies
NAMES = ("zz-st-hand", "zz-st-null", "zz-st-pod", "zz-st-run", "zz-st-stop", "zz-st-rend", "zz-st-redo", "zz-st-page", "zz-st-net",
         "zz-st-again", "zz-st-reuse", "zz-st-done2", "zz-st-q", "zz-st-lock", "zz-st-redo2", "zz-st-redo3", "zz-st-page2",
         "zz-st-redo4", "zz-st-redo5", "zz-st-cl1", "zz-st-cl2", "zz-st-cl3", "zz-st-cl4", "zz-st-hung", "zz-st-hung2", "zz-st-fresh",
         "zz-st-hung3", "zz-st-reuse2", "zz-st-noproc", "zz-st-cat", "zz-st-taste", "zz-st-taste2", "zz-st-taste3", "zz-st-taste4",
         "zz-st-taste5", "zz-st-taste6", "zz-st-taste7", "zz-st-taste8", "zz-st-taste9", "zz-st-taste10",
         "zz-st-lanes", "zz-st-slow", "zz-st-relane")      # (2026-11-27, video-time item 4: cleaned up like the others)
TICKET = os.path.join(ROOT, "library", "sourcing", "zz-st-q.json")
N, FAILED, HELPERS, KIDS = [0], [], [], []


def ok(c, what):
    N[0] += 1
    print(("  ok   " if c else "  FAIL ") + what)
    if not c:
        FAILED.append(what)


def run(*a, env=None):
    r = subprocess.run([PY, "-m", "app.status", *a], cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    return r.returncode, (r.stdout + r.stderr).strip()


def run_noprocs(slug, env=None):
    """app.status check on a PC that could not list its processes (_procs None: PowerShell / ps failed or took over 30 s)"""
    code = "import sys; from app import status as S; S._procs = lambda slug: None; print('\\n'.join(S.check(sys.argv[1])))"
    r = subprocess.run([PY, "-c", code, slug], cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    return r.returncode, (r.stdout + r.stderr).strip()


def claude_shell():
    """the shell Claude's Bash tool runs a command in -> [program, "-c"]: Git Bash on Windows (CLAUDE_CODE_GIT_BASH_PATH, else the
    one next to git - never WindowsApps' bash.exe, which is WSL), sh elsewhere; None when this PC has none"""
    if os.name != "nt":
        sh = shutil.which("bash") or shutil.which("sh")
        return [sh, "-c"] if sh else None
    g = shutil.which("git")
    for p in (os.environ.get("CLAUDE_CODE_GIT_BASH_PATH"), g and os.path.join(os.path.dirname(os.path.dirname(g)), "bin", "bash.exe"),
              r"C:\Program Files\Git\bin\bash.exe"):
        if p and os.path.isfile(p):
            return [p, "-c"]
    return None


def until(cond, s):
    t0 = time.time()
    while time.time() - t0 < s:
        if cond():
            return True
        time.sleep(0.2)
    return cond()


def jw(slug, name, d):
    p = os.path.join(PROJ, slug, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, "w", encoding="utf-8"))


def helper(slug, *argv):
    """a process whose command line names the slug (as a running fetch's does; argv: more of its command line - "-m",
    "studio.rushes", "catalog" reads as that step's process) -> the pid of the Python that runs it (behind a .venv launcher that is
    the launcher's child - the pid a fetch writes into its journal). Each call its own pid file (review 2026-11-15: a 2nd helper of
    the same video read the 1st one's pid - the "redo" was the fetch's own process)"""
    pf = os.path.join(PROJ, slug, f"helper{len(HELPERS)}.pid")
    pr = subprocess.Popen([PY, "-c", "import os, sys, time; open(sys.argv[-1], 'w').write(str(os.getpid())); time.sleep(300)",
                           *argv, slug, pf])
    HELPERS.append(pr)
    for _ in range(200):
        try:
            KIDS.append(int(open(pf).read()))
            return KIDS[-1]
        except (OSError, ValueError):
            time.sleep(0.05)
    raise SystemExit("the helper process never started")


def no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = no_net
for n in NAMES:
    shutil.rmtree(os.path.join(PROJ, n), ignore_errors=True)
    os.makedirs(os.path.join(PROJ, n, "out"))
docs = {
    "zz-st-hand": {"slug": "zz-st-hand", "title": "Hand made", "options": {"style": "gta_guide"}},
    "zz-st-null": {"slug": "zz-st-null", "title": None, "status": None, "created": None, "options": {"runner": "claude"}},
    "zz-st-pod": {"id": "podtest1", "slug": "zz-st-pod", "title": "Pod", "kind": "podcast", "status": "running", "created": 1,
                  "options": {"runner": "claude"}, "stages": {"upload": {"label": "Podcast upload", "status": "done", "pct": 100},
                                                              "pick": {"label": "Pick", "status": "pending", "pct": 0}}},
}
try:
    for n, d in docs.items():
        json.dump(d, open(os.path.join(PROJ, n, "job.json"), "w", encoding="utf-8"))
    print("1. a request written by hand in the console")
    rc, out = run("list")
    ok(rc == 0 and "Traceback" not in out and "zz-st-null" in out, "list survives a null status / title / created and lists it")
    from studio import progress as P
    with contextlib.redirect_stdout(io.StringIO()):
        P.set("zz-st-hand", "footage", 40, "test")
        P.set("zz-st-pod", "footage", 40, "test")
    h = json.load(open(os.path.join(PROJ, "zz-st-hand", "job.json"), encoding="utf-8"))
    ok(h.get("id") == "zz-st-hand" and h["options"].get("runner") == "claude" and isinstance(h.get("created"), (int, float))
       and h["stages"]["fetch"]["pct"] == 40 and h["stage"] == "fetch" and len(h["stages"]) == 8,
       "progress fills in id, runner, created and the 8 stages")
    rc, out = run("done", "zz-st-hand")
    ok(rc != 0 and "usage" in out, "done without a video path: the usage line")
    rc, out = run("done", "zz-st-hand", "zz-st-hand/out/x.mp4")
    ok(rc == 0 and out.endswith("done join"), "done on the hand-made request")
    from app import jobs
    jobs.sync_disk()
    j = jobs.JOBS.get("zz-st-hand")
    ok(bool(j) and jobs.view(j)["status"] == "done", "the page lists it (sync_disk) and its card view works")
    rc, out = run("start", "zz-st-null")
    j2 = json.load(open(os.path.join(PROJ, "zz-st-null", "job.json"), encoding="utf-8"))
    ok(rc == 0 and j2.get("id") == "zz-st-null" and j2["title"] == "zz-st-null", "start fills in a null request's id / title")
    print("2. another desk's request")
    pd = json.load(open(os.path.join(PROJ, "zz-st-pod", "job.json"), encoding="utf-8"))
    ok(sorted(pd["stages"]) == ["pick", "upload"] and pd["status"] == "running", "progress leaves a podcast request alone")
    rc, out = run("done", "zz-st-pod", "zz-st-pod/out/x.mp4")
    ok(rc != 0 and "own desk" in out and "app.podcast" in out, "done on it: refused, names its desk")

    print("3. app.status check: running / stopped / waiting / a failed render / done - what is current wins")
    now = time.time()
    job = lambda slug, stage, **o: jw(slug, "job.json", {"slug": slug, "id": slug, "status": o.pop("status", "running"),
                                                          "stage": stage, "created": now,
                                                          "options": o.pop("options", {"runner": "claude"}), **o})
    job("zz-st-run", "fetch")
    jw("zz-st-run", "fetch_run.json", {"pid": helper("zz-st-run"), "started": now - 1300, "beat": now - 10, "what": "fetch",
                                       "doing": "14/40 shots", "done": 14, "n": 44, "done0": 4, "t0": now - 1210})
    rc, out = run("check", "zz-st-run")       # (a resumed run: 4 shots skipped at once - the pace counts from there)
    ok(rc == 0 and "FOOTAGE: RUNNING" in out and "about 2.0 min a shot" in out and "1 h 0 min left" in out
       and "VERDICT: running, not stuck" in out and "NVIDIA" in out,
       "an alive heartbeat of this video's process (the pid the fetch writes - behind a .venv launcher its child): RUNNING, 2.0 min "
       "a shot from where this run started counting, 1 h left, not stuck, the no-NVIDIA hint")
    pl = next((ln for ln in out.splitlines() if ln.startswith("PROCESSES:")), "")
    ok(pl.count("(pid ") == 1, f"a .venv launcher and the Python it starts are listed once ({pl[:90]})")
    ok("did not close" not in out, "a fetch that still works (no end in its run file): never 'did not close'")
    job("zz-st-lanes", "fetch")               # (2026-11-27, video-time item 4: the pace of the lanes still running)
    jw("zz-st-lanes", "fetch_run.json", {"pid": helper("zz-st-lanes"), "started": now - 7300, "beat": now - 10, "what": "fetch",
                                         "doing": "120/300 shots", "done": 120, "n": 300, "done0": 0, "t0": now - 7210,
                                         "pace_log": [[now - 1810 + 120 * i, 105 + i] for i in range(15)]})
    rc, out = run("check", "zz-st-lanes")
    ok(rc == 0 and "about 2.0 min a shot (the last 30 min) -> about 6 h 0 min left" in out and "1.0 min a shot" not in out
       and "about 6 h 0 min left at this pace" in out,
       "the journal's last 30 min (15 shots): 2.0 min a shot -> 6 h left - not the run's 1.0 min average, which counted lanes "
       "that stopped (the main PC: '3 h 19 min left' for ~5.3 h)")
    job("zz-st-slow", "fetch")
    jw("zz-st-slow", "fetch_run.json", {"pid": helper("zz-st-slow"), "started": now - 7300, "beat": now - 10, "what": "fetch",
                                        "doing": "120/300 shots", "done": 120, "n": 300, "done0": 0, "t0": now - 7210,
                                        "pace_log": [[now - 1210, 119], [now - 130, 120]]})
    rc, out = run("check", "zz-st-slow")
    ok(rc == 0 and "FOOTAGE: RUNNING" in out and "under 2 shots in the last 20 min: no time left at this pace" in out
       and "min left" not in out, "20 min of samples with 1 shot: no time left promised (the run's old average is not used)")
    job("zz-st-relane", "fetch")
    jw("zz-st-relane", "fetch_run.json", {"pid": helper("zz-st-relane"), "started": now - 7300, "beat": now - 10, "what": "fetch",
                                          "doing": "120/300 shots", "done": 120, "n": 300, "done0": 0, "t0": now - 7210,
                                          "pace_log": [[now - 310, 119]]})
    rc, out = run("check", "zz-st-relane")
    ok(rc == 0 and "measuring the pace again: a download lane changed 5 min ago" in out and "min left" not in out
       and "1.0 min a shot" not in out,
       "a window a lane change started 5 min ago: 'measuring the pace again' - never the run's old average meanwhile")
    job("zz-st-stop", "fetch")
    t7 = time.time()                          # (its own clock, 2026-11-28: each check above lists the PC's processes - ~20 s on a
    #                                           busy PC -, and four of them before it made "7 h 1 min ago" of a heartbeat 7 h before `now`)
    jw("zz-st-stop", "fetch_run.json", {"pid": 999999, "started": t7 - 30000, "beat": t7 - 25200, "what": "fetch",
                                        "doing": "23/254 shots", "done": 23, "n": 254})
    rc, out = run("check", "zz-st-stop")
    ok(rc == 0 and "FOOTAGE: STOPPED 7 h 0 min ago at 23/254 shots" in out and "python -m studio.fetch zz-st-stop" in out
       and "VERDICT: stopped" in out, "a 7-hour-old heartbeat, a dead process: STOPPED, and the command that carries on")
    job("zz-st-reuse", "fetch")
    jw("zz-st-reuse", "fetch_run.json", {"pid": os.getpid(), "started": now - 9000, "beat": now - 8000, "what": "fetch",
                                         "doing": "5/40 shots", "done": 5, "n": 40})
    rc, out = run("check", "zz-st-reuse")
    ok(rc == 0 and "FOOTAGE: STOPPED" in out and "VERDICT: stopped" in out and "silent" not in out,
       "the journal's pid runs, but it is no process of this video (Windows reuses pids): STOPPED, never 'runs but silent'")
    job("zz-st-rend", "render")
    jw("zz-st-rend", "fetch_run.json", {"pid": 999999, "started": now - 9000, "beat": now - 8000, "ended": now - 8000, "how": "done",
                                        "doing": "36/36 shots", "done": 36, "n": 36})
    with open(os.path.join(PROJ, "zz-st-rend", "render.log"), "w", encoding="utf-8") as fh:
        fh.write("07:01 part 3/3 FAILED in 2.1 min\n07:03 part 3 retry FAILED\n07:03 STOPPED: parts [3, 7] failed - see "
                 "projects/zz-st-rend_pK/hf/render.log\n")
    rc, out = run("check", "zz-st-rend")
    ok(rc == 0 and "FOOTAGE: done" in out and "RENDER: STOPPED: parts [3, 7] failed" in out
       and "VERDICT: the render stopped" in out and "python -m studio.render_parts zz-st-rend --only 3,7" in out,
       "parts that failed twice: the render STOPPED line, the fix, and a render of only those parts (--only 3,7)")
    ok("did not close" not in out, "an old finished footage run whose process is gone: never 'did not close'")
    rc, out = run("check", "zz-st-hand")
    ok(rc == 0 and "VERDICT: done - zz-st-hand/out/x.mp4" in out, "a finished video: done + its file")
    job("zz-st-done2", "join", status="done", video="zz-st-done2/out/v.mp4")
    jw("zz-st-done2", "fetch_run.json", {"pid": 999999, "started": now - 90000, "beat": now - 86000, "what": "fetch",
                                         "doing": "40/80 shots", "done": 40, "n": 80})
    rc, out = run("check", "zz-st-done2")
    ok(rc == 0 and "VERDICT: done - zz-st-done2/out/v.mp4" in out and "carry on" not in out.split("VERDICT:")[-1],
       "a finished video with an old stopped footage run: done (never 'carry on with studio.fetch')")
    job("zz-st-redo", "review")
    jw("zz-st-redo", "fetch_run.json", {"pid": 999999, "started": now - 900, "beat": now - 800, "what": "redo of shot(s) 4,7,12",
                                        "doing": "1/3 shots", "done": 1, "n": 3})
    rc, out = run("check", "zz-st-redo")
    ok(rc == 0 and "python -m studio.fetch zz-st-redo 4,7,12" in out, "a stopped REDO carries on with its own shots (not a plain fetch)")
    job("zz-st-redo2", "review")
    jw("zz-st-redo2", "fetch_run.json", {"pid": 999999, "started": now - 900, "beat": now - 800, "what": "redo of shot(s) 4,7,12",
                                         "doing": "1/3 shots", "done": 1, "n": 3})
    jw("zz-st-redo2", "sources.json", {"4": {"file": "media/shot_4.mp4", "redo_at": now - 850}, "7": {"file": "media/shot_7.mp4"},
                                       "12": {"file": "media/shot_12.mp4", "redo_at": now - 5000}})
    jw("zz-st-redo2", "review/misses.json", [{"id": 4, "severity": "soft"}, {"id": 7, "severity": "soft"},
                                              {"id": 12, "severity": "hard"}])
    jw("zz-st-redo2", "plan.json", {"shots": [{"id": 4, "miss": "hard"}, {"id": 7, "miss": "hard"}, {"id": 12, "miss": "hard"}]})
    rc, out = run("check", "zz-st-redo2")
    ok(rc == 0 and "python -m studio.review redo zz-st-redo2 7,12 --hard" in out,
       "a stopped line-check redo: review redo of only the shots with no new clip yet (7,12 - 4 was done in this run, 12's stamp "
       "is an older round's), --hard as the first redo had it")
    job("zz-st-redo3", "review")
    jw("zz-st-redo3", "fetch_run.json", {"pid": 999999, "started": now - 900, "beat": now - 800, "what": "redo of shot(s) 4,7",
                                         "doing": "2/2 shots", "done": 2, "n": 2})
    jw("zz-st-redo3", "sources.json", {"4": {"file": "a", "redo_at": now - 850}, "7": {"file": "b", "redo_at": now - 820}})
    rc, out = run("check", "zz-st-redo3")
    ok(rc == 0 and "nothing left to fetch" in out and "python -m studio.review split zz-st-redo3 4,7" in out,
       "a redo whose every shot is done: nothing to fetch, the 2nd look next")
    job("zz-st-redo4", "review")                     # the console redo's journal (review/redo_run.json): its process is gone
    jw("zz-st-redo4", "fetch_run.json", {"pid": 999999, "started": now - 900, "beat": now - 800, "what": "redo of shot(s) 4,7,12",
                                         "doing": "1/3 shots", "done": 1, "n": 3})
    jw("zz-st-redo4", "sources.json", {"4": {"file": "media/shot_4.mp4", "redo_at": now - 850}, "7": {"file": "media/shot_7.mp4"},
                                       "12": {"file": "media/shot_12.mp4"}})
    jw("zz-st-redo4", "review/redo_run.json", {"v": 1, "started": now - 905, "targets": [4, 7, 12], "phase": "fetch", "pid": 999999,
                                               "pid_at": now - 905, "before": {"4": {"file": "media/shot_4.mp4"},
                                                                               "7": {"file": "media/shot_7.mp4"},
                                                                               "12": {"file": "media/shot_12.mp4"}}})
    with open(os.path.join(PROJ, "zz-st-redo4", "redo.log"), "w", encoding="utf-8") as fh:
        fh.write("[review] redo: fetching shots 4,7,12\n[fetch] shot 7: try 2/8\n")
    rc, out = run("check", "zz-st-redo4")
    ok(rc == 0 and "REDO: STOPPED" in out and "carry on with: python -m studio.review redo zz-st-redo4 --detach" in out
       and "its 1 finished shot(s) kept" in out and "only the 2 others fetched" in out
       and "LOG: projects/zz-st-redo4/redo.log" in out and "[fetch] shot 7: try 2/8" in out,
       "a stopped line-check redo with its journal: review redo --detach carries it on (1 finished kept, the 2 others fetched); "
       "the --detach log's last line")
    job("zz-st-redo5", "review")                     # a journal whose pid is a live process of THIS video: its "pc" decides
    from yta_license import device_code
    hp = helper("zz-st-redo5")                       # (it started before the journal was written: lock_alive holds)
    t5 = time.time()
    jw("zz-st-redo5", "sources.json", {"4": {"file": "media/shot_4.mp4"}, "7": {"file": "media/shot_7.mp4"}})
    rr5 = {"v": 1, "started": t5 - 60, "targets": [4, 7], "phase": "fetch", "pid": hp, "pid_at": t5,
           "before": {"4": {"file": "media/shot_4.mp4"}, "7": {"file": "media/shot_7.mp4"}}}
    jw("zz-st-redo5", "review/redo_run.json", dict(rr5, pc=device_code()))
    rc, out = run("check", "zz-st-redo5")
    ok(rc == 0 and f"REDO: the line check's redo runs (pid {hp}" in out and "REDO: STOPPED" not in out,
       "a redo journal written on this PC whose process runs: the redo runs")
    jw("zz-st-redo5", "review/redo_run.json", dict(rr5, pc="0123456789abcdef"))
    rc, out = run("check", "zz-st-redo5")
    ok(rc == 0 and "REDO: STOPPED" in out and "carry on with: python -m studio.review redo zz-st-redo5 --detach" in out,
       "the same journal written on the member's other PC (a project copied over - its pid is that PC's): STOPPED, carried on by "
       "review redo --detach (studio.review reads it so too - never two answers that point at each other)")
    job("zz-st-page", "render", options={"runner": "autopilot", "autopilot": True})
    rc, out = run("check", "zz-st-page")
    ok(rc == 0 and "VERDICT: the studio page runs this video itself" in out, "an Autopilot / page-run video: the studio runs it, never from the console")
    job("zz-st-page2", "fetch", status="interrupted", options={"runner": "autopilot", "autopilot": True})
    jw("zz-st-page2", "fetch_run.json", {"pid": 999999, "started": now - 9000, "beat": now - 8000, "what": "fetch",
                                         "doing": "5/40 shots", "done": 5, "n": 40})
    rc, out = run("check", "zz-st-page2")
    ok(rc == 0 and "VERDICT: the studio page runs this video itself" in out and "resumes it by itself" in out
       and "python -m studio.fetch" not in out.split("VERDICT:")[-1],
       "an interrupted Autopilot video: the studio resumes it (never the console's fetch command)")
    job("zz-st-net", "fetch")
    t_ = time.time()                                     # (a fresh heartbeat: the checks before took minutes on a busy PC)
    jw("zz-st-net", "fetch_run.json", {"pid": helper("zz-st-net"), "started": t_ - 3000, "beat": t_ - 5, "what": "fetch",
                                       "doing": "20/40 shots", "done": 20, "n": 40, "done0": 0, "t0": t_ - 2990, "net_down": "07:12"})
    with open(os.path.join(PROJ, "zz-st-net", "render.log"), "w", encoding="utf-8") as fh:
        fh.write("05:00 built 3 parts - rendering 2 at a time\n05:20 STOPPED: parts [2] failed - see x\n")
    rc, out = run("check", "zz-st-net")
    ok(rc == 0 and "WAITING FOR THE INTERNET since 07:12" in out and "min a shot" not in out
       and "VERDICT: not stuck - the footage step waits for the internet" in out,
       "an internet outage: waiting for the internet (no pace) - an old render STOP never hides it")
    job("zz-st-q", "fetch")
    os.makedirs(os.path.dirname(TICKET), exist_ok=True)
    json.dump({"slug": "zz-st-q", "pid": helper("zz-st-q"), "state": "active", "turn": False, "since": now + 10 ** 7, "beat": now},
              open(TICKET, "w", encoding="utf-8"))           # (since: far in the future - it never gets ahead of a real fetch)
    rc, out = run("check", "zz-st-q")
    ok(rc == 0 and "waits for its turn in the sourcing line" in out and "VERDICT: not stuck - this video's footage step waits" in out,
       "a fetch waiting in the sourcing line, before it wrote any journal: waits for its turn")
    job("zz-st-lock", "fetch")
    jw("zz-st-lock", ".fetch.lock", {"pid": helper("zz-st-lock"), "what": "footage fetch (studio.fetch)", "started": now})
    jw("zz-st-lock", "fetch_run.json", {"pid": 999999, "started": now - 9000, "beat": now - 8000, "what": "fetch",
                                        "doing": "5/40 shots", "done": 5, "n": 40})
    rc, out = run("check", "zz-st-lock")
    ok(rc == 0 and "holds this video's project lock" in out
       and "VERDICT: not stuck - footage fetch (studio.fetch) runs for this video right now" in out,
       "a new run holds the project lock over an old stopped journal: it runs now (not 'carry on')")
    job("zz-st-again", "render")
    with open(os.path.join(PROJ, "zz-st-again", "render.log"), "w", encoding="utf-8") as fh:
        fh.write("06:00 built 3 parts - rendering 2 at a time\n06:20 STOPPED: parts [3] failed - see x\n"
                 "06:40 re-rendering parts [3] (1 at a time)\n06:50 part 3/3 ok in 9.8 min\n"
                 "06:51 JOINED projects/zz-st-again/out/x.mp4 - 120 s\n")
    rc, out = run("check", "zz-st-again")
    ok(rc == 0 and "RENDER: render.log written" in out and "the render stopped" not in out,
       "an old STOPPED line followed by a successful re-render: not stopped")
    # an OLD cloud attempt (out/cloud/state.json: stopped by the member, refused, crashed) never hides the verdict of a render on this
    # PC since - the cloud verdict only while the request's line is the cloud run's own (review 2026-11-14: a local part that failed
    # twice read "the cloud render stopped ... resuming it rents a paid box")
    def stg(line, **more):
        d = {k: {"label": k, "status": "done", "pct": 100, "detail": ""} for k in ("upload", "transcribe", "plan", "fetch", "review",
                                                                                   "build")}
        d["render"] = {"label": "Render video", "status": "running", "pct": 95, "detail": line}
        d["join"] = {"label": "Finish", "status": "pending", "pct": 0, "detail": ""}
        for k, v in more.items():
            d[k].update(v)
        return d
    stopped_cl = {"state": "stopped", "pid": None, "at": now - 86400,
                  "error": "Stopped (stopped on the page) - the rented box was deleted. Finished parts are kept: resume to render the rest."}
    job("zz-st-cl1", "render", stages=stg("STOPPED: part 2 failed twice - see projects/zz-st-cl1_p2/hf/render.log"))
    jw("zz-st-cl1", "out/cloud/state.json", stopped_cl)
    with open(os.path.join(PROJ, "zz-st-cl1", "render.log"), "w", encoding="utf-8") as fh:
        fh.write("14:00 built 4 parts - rendering 2 at a time\n14:05 STOPPED: parts [2] failed twice - see x\n")
    rc, out = run("check", "zz-st-cl1")
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and "python -m studio.render_parts zz-st-cl1 --only 2" in v and "cloud" not in v and "CLOUD RENDER: stopped" in out,
       "a cloud run stopped yesterday, then a render on this PC whose part 2 failed twice: the local verdict (--only 2), the cloud "
       "attempt a line of its own")
    job("zz-st-cl2", "join", stages=stg("4/4 parts rendered", render={"status": "done", "pct": 100},
                                        join={"status": "running", "pct": 100, "detail": "clean - 120 s video ready"}))
    jw("zz-st-cl2", "out/cloud/state.json", stopped_cl)
    with open(os.path.join(PROJ, "zz-st-cl2", "render.log"), "w", encoding="utf-8") as fh:
        fh.write("14:00 built 4 parts - rendering 2 at a time\n14:30 JOINED projects/zz-st-cl2/out/x.mp4 - 120 s\n")
    rc, out = run("check", "zz-st-cl2")
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and "cloud" not in v and "paid box" not in v,
       "an old cloud stop, then a local render that JOINED (the sound pass next): never 'the cloud render stopped ... rents a paid box'")
    job("zz-st-cl3", "render", stages=stg("STOPPED: part 3 failed twice - see projects/zz-st-cl3_p3/hf/render.log"))
    jw("zz-st-cl3", "out/cloud/state.json", {"state": "error", "pid": None, "at": now - 7200, "refused": True,
                                             "error": "Not started: not enough balance at RunPod ($0.00)"})
    with open(os.path.join(PROJ, "zz-st-cl3", "render.log"), "w", encoding="utf-8") as fh:
        fh.write("15:00 built 3 parts - rendering 2 at a time\n15:20 STOPPED: parts [3] failed twice - see x\n")
    rc, out = run("check", "zz-st-cl3")
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and "python -m studio.render_parts zz-st-cl3 --only 3" in v and "Not started" not in v,
       "a refused cloud attempt (nothing rented), then a local part 3 that failed twice: the local verdict (--only 3)")
    job("zz-st-cl4", "render", stages=stg("STOPPED: cloud render - Stopped (stopped on the page) - the rented box was deleted."))
    jw("zz-st-cl4", "out/cloud/state.json", dict(stopped_cl, at=now - 60))
    with open(os.path.join(PROJ, "zz-st-cl4", "render.log"), "w", encoding="utf-8") as fh:
        fh.write("09:00 built 4 parts - rendering 2 at a time\n09:05 STOPPED: parts [2] failed twice - see x\n")
    rc, out = run("check", "zz-st-cl4")
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and "the cloud render stopped" in v and "--only" not in v,
       "the cloud run IS the request's render (its STOPPED: cloud render line) after an older local stop: the cloud verdict")
    src = open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read()
    ok("python -m app.status check <slug>" in src, "CLAUDE.md tells Claude to use it when a member asks if a video is stuck")

    print("4. a footage run that finished but whose process did not close (bug mwfjey50, 2026-11-15)")
    from studio.joblock import _alive as alive_
    # review 2026-11-15: a command Claude's Bash tool runs as printed - Git Bash (Windows) reads /F /T /PID as paths, the dash
    # options parse there and in cmd / PowerShell alike; on a Mac / Linux it ends the processes the fetch started too, as /T does
    stop = (lambda p_: f"taskkill -F -T -PID {p_}") if os.name == "nt" else (lambda p_: f"pkill -9 -P {p_}; kill -9 {p_}")
    late = {"YTA_STATUS_STUCK_S": "0"}               # (no 2 min to wait: each process here starts before its run's "started",
                                                     #  as a fetch's own process does - so no run of it can be 2 min old)
    job("zz-st-hung", "fetch")                       # a --detach fetch: its run says done, its process still runs
    hp = helper("zz-st-hung")
    top = HELPERS[-1].pid                            # (behind a .venv launcher: the launcher - its Python goes with it)
    t_ = time.time()
    jw("zz-st-hung", "fetch_run.json", {"pid": hp, "started": t_, "beat": t_, "ended": t_, "how": "done", "what": "fetch",
                                        "doing": "40/40 shots", "done": 40, "n": 40})
    rc, out = run("check", "zz-st-hung", env=late)
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and f"its process did not close (pid {top})" in out and stop(top) in v and "did not close" in v
       and "RUNNING" not in out and "running" not in v,
       f"a fetch whose run says done and whose process still runs: 'the fetch finished but its process did not close (pid N)' + "
       f"the command that stops it, as Claude's shell runs it ({stop(top)}) - never RUNNING ({v.strip()[:150]})")
    jw("zz-st-hung", "sources.json", {"3": {"kind": "card", "yt_skipped": True}, "9": {"platform": "library", "yt_skipped": True}})
    rc, out = run("check", "zz-st-hung", env=late)
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and stop(top) in v and "2 shots got a photo / library clip / card" in v.split(stop(top))[-1]
       and "python -m studio.fetch zz-st-hung --retry-skipped --detach" in v.split(stop(top))[-1],
       f"...with shots that got a stand-in because YouTube was skipped: after the stop command the verdict still gives their "
       f"--retry-skipped ({v.strip()[-150:]})")
    sh, m = claude_shell(), re.search(r"stop it: (.+?)(?= \(| - |$)", v)
    if not sh:
        print("  skip: no Git Bash on this PC - the printed command is not run in Claude's shell")
    else:
        r_ = subprocess.run(sh + [m.group(1) if m else "exit 9"], capture_output=True, text=True, encoding="utf-8", errors="replace",
                            timeout=60,
                            env={k: x for k, x in os.environ.items() if k not in ("MSYS_NO_PATHCONV", "MSYS2_ARG_CONV_EXCL")})
        ok(until(lambda: not alive_(hp) and not alive_(top), 15),
           f"...the command as printed ({m.group(1) if m else None}), run in Claude's Bash tool ({os.path.basename(sh[0])}), ends "
           f"that process and the Python it started (rc {r_.returncode}: {(r_.stdout + r_.stderr).strip()[:110]!r})")
    job("zz-st-hung2", "review")                     # the same under a console redo that waits on it (review/redo_run.json)
    fp = helper("zz-st-hung2")
    ftop = HELPERS[-1].pid
    rp = helper("zz-st-hung2")
    t_ = time.time()
    ok(rp not in (fp, ftop), f"(setup) the redo is a process of its own, not the fetch's (redo {rp}, fetch {fp} / {ftop})")
    jw("zz-st-hung2", "fetch_run.json", {"pid": fp, "started": t_, "beat": t_, "ended": t_, "how": "done",
                                         "what": "redo of shot(s) 4,7", "doing": "2/2 shots", "done": 2, "n": 2})
    jw("zz-st-hung2", "sources.json", {"4": {"file": "a", "redo_at": t_ - 500}, "7": {"file": "b", "redo_at": t_ - 450}})
    jw("zz-st-hung2", "review/redo_run.json", {"v": 1, "started": t_ - 905, "targets": [4, 7], "phase": "fetch", "pid": rp,
                                               "pid_at": t_, "pc": device_code(), "before": {"4": {"file": "a"}, "7": {"file": "b"}}})
    rc, out = run("check", "zz-st-hung2", env=late)
    v = out.split("VERDICT:")[-1]
    rl = next((ln for ln in out.splitlines() if ln.startswith("REDO:")), "")
    ok(rc == 0 and "did not close" in v and stop(ftop) in v and "running, not stuck" not in v and f"(pid {rp}" in rl
       and "did not close" in rl and "RUNNING" not in out and f"(pid {rp})" in v.split(stop(ftop))[-1],
       f"the redo is alive but its fetch's run says done while that process still runs: the REDO line says it waits on a fetch "
       f"that did not close, the verdict names the fetch and the command, then the redo goes on - never 'running, not stuck' "
       f"({rl[:110]} | {v.strip()[:150]})")
    jw("zz-st-hung2", "fetch_run.json", {"pid": fp, "started": t_, "beat": t_, "ended": t_, "how": "error: a test error",
                                         "what": "redo of shot(s) 4,7", "doing": "2/2 shots", "done": 2, "n": 2})
    rc, out = run("check", "zz-st-hung2", env=late)
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and stop(ftop) in v and f"(pid {rp})" in v.split(stop(ftop))[-1] and "studio.review redo" not in v
       and "carry on with" not in v,
       f"...its run ended with an error: stop it, then the redo waiting on it goes on by itself - never 'carry on with review "
       f"redo', which is refused while that redo runs ({v.strip()[-170:]})")
    job("zz-st-hung3", "review")                     # its redo is gone, its fetch did not close: stop it, then carry the redo on
    f3 = helper("zz-st-hung3")
    ftop3 = HELPERS[-1].pid
    t_ = time.time()
    jw("zz-st-hung3", "fetch_run.json", {"pid": f3, "started": t_, "beat": t_, "ended": t_, "how": "done",
                                         "what": "redo of shot(s) 4,7", "doing": "2/2 shots", "done": 2, "n": 2})
    jw("zz-st-hung3", "sources.json", {"4": {"file": "a2", "redo_at": t_}, "7": {"file": "b"}})
    jw("zz-st-hung3", "review/redo_run.json", {"v": 1, "started": t_ - 905, "targets": [4, 7], "phase": "fetch", "pid": 999999,
                                               "pid_at": t_ - 905, "pc": device_code(),
                                               "before": {"4": {"file": "a"}, "7": {"file": "b"}}})
    rc, out = run("check", "zz-st-hung3", env=late)
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and "REDO: STOPPED" in out and stop(ftop3) in v
       and "carry on with: python -m studio.review redo zz-st-hung3 --detach" in v.split(stop(ftop3))[-1],
       f"its redo stopped (its process is gone) and its fetch did not close: stop it, then carry the redo on with review redo "
       f"--detach - its bookkeeping included ({v.strip()[-170:]})")
    job("zz-st-reuse2", "render")                    # an old finished run's pid that a newer step of this video got (Windows
    r2 = helper("zz-st-reuse2", "-m", "studio.render_parts")    # reuses pids): that render's Python, started after the run
    t_ = time.time()
    jw("zz-st-reuse2", "fetch_run.json", {"pid": r2, "started": t_ - 3600, "beat": t_ - 3500, "ended": t_ - 3500, "how": "done",
                                          "what": "fetch", "doing": "40/40 shots", "done": 40, "n": 40})
    rc, out = run("check", "zz-st-reuse2")
    ok(rc == 0 and "FOOTAGE: done" in out and "did not close" not in out and "kill" not in out
       and "VERDICT: running, not stuck - the render runs" in out,
       f"an old finished run whose pid a render of this video got since: done, the render runs - never 'did not close' nor a "
       f"command that would stop the render ({out.split('VERDICT:')[-1].strip()[:130]})")
    rc, out = run_noprocs("zz-st-reuse2")
    ok(rc == 0 and "FOOTAGE: done" in out and "did not close" not in out and "kill" not in out,
       f"...the same on a PC that could not list its processes: never a stop command for a process that started after the run "
       f"({out.split('VERDICT:')[-1].strip()[:110]})")
    job("zz-st-noproc", "fetch")                     # this run's own process, on a PC that could not list its processes
    np_ = helper("zz-st-noproc")
    t_ = time.time()
    jw("zz-st-noproc", "fetch_run.json", {"pid": np_, "started": t_, "beat": t_, "ended": t_, "how": "done", "what": "fetch",
                                          "doing": "40/40 shots", "done": 40, "n": 40})
    rc, out = run_noprocs("zz-st-noproc", env=late)
    ok(rc == 0 and "FOOTAGE: done" in out and "kill" not in out and "could not check" in out,
       f"a finished run whose process still runs on a PC that could not list its processes: 'could not check' - no stop command "
       f"on a guess ({next((x for x in out.splitlines() if 'could not' in x), out[-120:])[:150]})")
    job("zz-st-fresh", "fetch")                      # its run ended a moment ago: a process still closing is no hang yet
    fr_ = helper("zz-st-fresh")
    t_ = time.time()
    jw("zz-st-fresh", "fetch_run.json", {"pid": fr_, "started": t_, "beat": t_, "ended": t_, "how": "done", "what": "fetch",
                                         "doing": "40/40 shots", "done": 40, "n": 40})
    rc, out = run("check", "zz-st-fresh")
    ok(rc == 0 and "FOOTAGE: done" in out and "did not close" not in out,
       "a fetch whose run ended a moment ago and whose process is still closing: done, no 'did not close' (it gets 2 min)")

    print("5. a rushes catalog run with --detach (review 2026-11-15): app.status check follows it too")
    job("zz-st-cat", "fetch")
    jw("zz-st-cat", "fetch_run.json", {"pid": 999999, "started": now - 9000, "beat": now - 8000, "what": "fetch",
                                       "doing": "5/40 shots", "done": 5, "n": 40})          # (an older footage run that stopped)
    ci = len(HELPERS)
    helper("zz-st-cat", "-u", "-m", "studio.rushes", "catalog")
    with open(os.path.join(PROJ, "zz-st-cat", "rushes.log"), "w", encoding="utf-8") as fh:
        fh.write("\n--- 2026-11-14 09:00:00 -u -m studio.rushes catalog zz-st-cat old_film\nold_film 12 takes\n12 takes, 10 usable "
                 "(no big face, not dark, real frame rate) -> projects\\zz-st-cat\\pool\\cat\\cat_NN.jpg\n"
                 "\n--- 2026-11-15 10:00:00 -u -m studio.rushes catalog zz-st-cat film_a film_b\nfilm_a 37 takes\n")
    rc, out = run("check", "zz-st-cat")
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and "RUSHES: the catalog runs" in out and "running, not stuck - the rushes catalog runs" in v and "studio.fetch" not in v,
       f"a detached rushes catalog that runs: RUSHES + 'running, not stuck' - never the older stopped fetch's carry-on ({v.strip()[:120]})")
    with contextlib.suppress(Exception):
        HELPERS[ci].kill()
        os.kill(KIDS[ci], signal.SIGTERM)
    until(lambda: not alive_(KIDS[ci]) and not alive_(HELPERS[ci].pid), 15)
    rc, out = run("check", "zz-st-cat")
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and "RUSHES: STOPPED" in out
       and "carry on with: python -m studio.rushes catalog zz-st-cat film_a film_b --detach" in v,
       f"its process gone, no end line in its log's last run: STOPPED + the command that carries it on, with its films ({v.strip()[:150]})")
    with open(os.path.join(PROJ, "zz-st-cat", "rushes.log"), "a", encoding="utf-8") as fh:
        fh.write("film_b 40 takes\n77 takes, 60 usable (no big face, not dark, real frame rate) -> projects\\zz-st-cat\\pool\\cat\\cat_NN.jpg\n")
    rc, out = run("check", "zz-st-cat")
    v = out.split("VERDICT:")[-1]
    ok(rc == 0 and "RUSHES: the catalog finished" in out and "rushes" not in v and "python -m studio.fetch zz-st-cat --detach" in v,
       f"its last run has its end line: finished - the verdict goes on to what is left (the stopped fetch) ({v.strip()[:120]})")

    print("6. (2026-11-23) the member's taste (BETA): show's TASTE block, rules, done's TASTE APPLIED + the one-time line")
    from studio import taste as TS, sounddesign as SDN
    tj = lambda slug, **o: jw(slug, "job.json", {"slug": slug, "id": slug, "title": "Taste", "status": "running",   # noqa: E731
                                                 "options": {"runner": "claude", "style": "documentary", **o}})
    tj("zz-st-taste", niche="Warships", rules="No logos.")
    tj("zz-st-taste2")
    tj("zz-st-taste3")
    tj("zz-st-taste4")
    TS.add("I hate the quote wall", never="quote_wall", all_=True)
    TS.add("calm piano music", "sound", all_=True)
    TS.add("fewer animations", "graphics", slug="zz-st-taste")
    rc, out = run("show", "zz-st-taste")
    i_r, i_t, i_s = out.find("MEMBER RULES"), out.find("TASTE (BETA"), out.find("SOUND:")
    ok(rc == 0 and "Traceback" not in out and 0 <= i_r < i_t < i_s and TS.HEAD in out[i_t:i_s] and '"fewer animations"' in out[i_t:i_s]
       and "never the template quote_wall" in out[i_t:i_s] and '"calm piano music"' in out[i_t:i_s]
       and re.sub(r"=+\s*$", "", out[i_t:i_s]).rstrip().endswith("(the reaper-intelligence skill)") and "python -m studio.taste add" in out[i_t:i_s]
       and "python -m studio.taste forget last" in out[i_t:i_s] and not os.path.exists(os.path.join(PROJ, "zz-st-taste", TS.SNAP)),
       f"show: the TASTE block right after RULES (every line, the header), ending with the add / forget commands - and show "
       f"writes no snapshot ({out[i_t:i_t + 120]!r})")
    rc, out = run("show", "zz-st-pod")
    ok(rc == 0 and "NOT A CATALOG VIDEO" in out and "TASTE" not in out, "no TASTE block for another desk's request (a podcast: TOOLS)")
    rc, out = run("rules", "zz-st-taste")
    ok(rc == 0 and out.startswith("No logos.") and TS.HEAD in out and '"fewer animations"' in out, "rules: the taste lines under the rules")
    rc, out = run("rules", "zz-st-pod")
    ok(rc == 0 and '"calm piano music"' in out and "fewer animations" not in out and "quote_wall" not in out,
       "rules of another desk's request: only the sound lines (its sound pass hears them)")
    rc, out = run("show", "zz-st-taste2", env={"YTA_TASTE": "0"})
    ok(rc == 0 and "TASTE" not in out, "the taste off (YTA_TASTE=0): no TASTE block")
    rc, out = run("show", "zz-st-taste2")
    i_r, i_t = out.find("MEMBER RULES"), out.find("TASTE (BETA")
    ok(rc == 0 and 0 <= i_r < i_t and "FOLLOW THE STYLE" in out[i_r:i_t] and "it beats the style's defaults - the FOLLOW THE STYLE "
       "line above gives way to it; the planners get it by themselves" in out[i_t:i_t + 400],
       "(judge fix 6) no rules + a taste: show's TASTE header says the taste beats the style's defaults (FOLLOW THE STYLE gives way)")
    notaste = os.path.join(TASTE_TMP, "none")
    rc, out = run("rules", "zz-st-taste2")
    rc2, out2 = run("rules", "zz-st-taste2", env={"YTA_TASTE_DIR": notaste})
    ok(rc == 0 and out.startswith("(no rules given - follow the style, its graphics included, except where the member's taste below "
                                  "asks otherwise)\n\n" + TS.HEAD) and rc2 == 0 and out2 == "(no rules given - follow the style, its graphics included)",
       "(judge fix 6) rules with no rules: the taste below wins over 'follow the style'; no taste: the line byte for byte as before")

    def readers(slug, plan=True, sound=True, known=lambda n: True):
        """what a video's readers take, in this process, as the studio's steps do: Gemini / the planner agents (block plan), the
        graphics agents (block graphics), finish (never) - plan=False: a video planned before the update -, the sound pass
        (sounddesign.member_rules)"""
        r_ = os.path.join(PROJ, slug)
        if plan:
            TS.block(slug, "plan", root=r_)
            TS.block(slug, "graphics", root=r_)
            TS.never(slug, root=r_, known=known)
        if sound:
            SDN.member_rules(slug)

    def applied(slug, env=None):
        rc_, out_ = run("done", slug, f"{slug}/out/x.mp4", env=env)
        return rc_, out_, next((ln for ln in out_.splitlines() if ln.startswith("TASTE APPLIED: ")), "")

    def grp(ta, name):
        """one group of a TASTE APPLIED line ("" when it has none)"""
        body = ta[len("TASTE APPLIED: "):].rsplit(" - name it in the final report next to the rules", 1)[0]
        return next((p_[len(name) + 2:] for p_ in body.split(" | ") if p_.startswith(name + ": ")), "")
    TS.refresh("zz-st-taste")
    jw("zz-st-taste", "plan.json", {"style": "documentary", "shots": [{"id": 1, "start": 0.0, "kind": "video", "template": {"type": "lower_card"}}]})
    jw("zz-st-taste", os.path.join("sound", "cues.json"), {"music": {"file": "x.mp3", "mood": "calm piano", "by": "auto"}, "cues": []})
    readers("zz-st-taste")
    rc, out, ta = applied("zz-st-taste")
    ok(rc == 0 and out.endswith("done join") and ta.startswith("TASTE APPLIED: applied: never quote_wall (plan.json does not use it); "
                                                                '"calm piano music" (the music bed was picked by its mood: calm piano)')
       and ' | asked the planners for: "fewer animations"' in ta and ta.endswith("name it in the final report next to the rules"),
       f"done: TASTE APPLIED says 'applied' only for what code checked (a never-template the code dropped that plan.json does not "
       f"use, the bed's mood), 'asked the planners for' for what a planner got ({ta[:200]})")
    TS.refresh("zz-st-taste2")
    jw("zz-st-taste2", "plan.json", {"style": "documentary", "shots": [{"id": 1, "start": 0.0, "kind": "video",
                                                                        "template": {"type": "quote_wall"}}]})
    readers("zz-st-taste2")
    rc, out, ta = applied("zz-st-taste2")
    ok(rc == 0 and ta.startswith('TASTE APPLIED: not applied: never quote_wall (plan.json still uses it) | asked the sound pass for: '
                                 '"calm piano music" - name it') and not grp(ta, "applied") and not grp(ta, "asked the planners for"),
       f"a never-template the plan still uses (a hand edit): 'not applied'; a sound line the sound pass got, no music bed yet: 'asked "
       f"the sound pass for' ({ta[:160]})")

    # (judge fix 4) "asked the planners for" only for a line a planner really got: (a) the plan cap cut a line, (b) never-rows name
    # only the template (they no longer crowd the preferences out), (c) a video no planner read the taste for - a hand-built Viet
    # Documentary, a video planned before the update - whose snapshot the sound pass wrote
    cap = os.path.join(TASTE_TMP, "cap")
    os.environ["YTA_TASTE_DIR"] = cap
    tj("zz-st-taste5")
    jw("zz-st-taste5", "plan.json", {"style": "documentary", "shots": [{"id": 1, "start": 0.0, "kind": "video"}]})
    long6 = [("pace", "slower cuts in every one of my videos, at least four seconds a shot so the viewer can actually take it in"),
             ("graphics", "show a clean map whenever the narrator names a country or a city, with the place name in big white letters"),
             ("graphics", "fewer animations overall, let the real footage breathe instead of covering it with text and number cards"),
             ("footage", "prefer real archive footage and old photos over modern stock clips whenever the story is about the past"),
             ("other", "keep the colours muted and dark in all my videos, nothing neon or bright orange, it does not fit my channel"),
             ("other", "always end on a slow fade to black after the last sentence, never a hard cut straight to the end screen")]
    for area_, t_ in long6:
        TS.add(t_, area_, all_=True)
        time.sleep(0.01)
    readers("zz-st-taste5", sound=False)
    r5 = os.path.join(PROJ, "zz-st-taste5")
    pb5, gb5 = TS.block("zz-st-taste5", "plan", root=r5), TS.block("zz-st-taste5", "graphics", root=r5)
    sent5 = [t_ for _, t_ in long6 if t_ in pb5 or t_ in gb5]
    cut5 = [t_ for _, t_ in long6 if t_ not in sent5]
    rc, out, ta = applied("zz-st-taste5", env={"YTA_TASTE_DIR": cap})
    ok(rc == 0 and pb5.count("\n- ") == 5 and cut5 and all(t_ not in grp(ta, "asked the planners for") for t_ in cut5)
       and all(f'"{t_}" (over the planners\' room)' in grp(ta, "not sent") for t_ in cut5)
       and all(t_ in grp(ta, "asked the planners for") for t_ in sent5),
       f"(a) 6 long lines, the plan block keeps 5: a line no planner block carries is 'not sent (over the planners' room)', never "
       f"'asked the planners for' ({len(cut5)} cut)")
    shutil.rmtree(cap, ignore_errors=True)
    tj("zz-st-taste6")
    jw("zz-st-taste6", "plan.json", {"style": "documentary", "shots": [{"id": 1, "start": 0.0, "kind": "video"}]})
    for nm_ in ("quote_wall", "ft_bignum", "lower_card", "glass_stat"):
        TS.add(f"I really never want to see the {nm_} animation again in any of my videos please, it looks cheap", never=nm_, all_=True)
        time.sleep(0.01)
    TS.add("slower cuts, at least four seconds a shot", "pace", all_=True)
    time.sleep(0.01)
    TS.add("show a clean map whenever a place is named", "graphics", all_=True)
    readers("zz-st-taste6", sound=False)
    pb6 = TS.block("zz-st-taste6", "plan", root=os.path.join(PROJ, "zz-st-taste6"))
    rc, out, ta = applied("zz-st-taste6", env={"YTA_TASTE_DIR": cap})
    ok(rc == 0 and "slower cuts" in pb6 and "clean map" in pb6 and "it looks cheap" not in pb6 and "- never the template glass_stat" in pb6
       and grp(ta, "asked the planners for") == '"show a clean map whenever a place is named"; "slower cuts, at least four seconds a shot"'
       and all(f"never {nm_} (plan.json does not use it)" in grp(ta, "applied") for nm_ in ("quote_wall", "ft_bignum", "lower_card", "glass_stat")),
       f"(b) 4 long never-lines + 2 preferences: the plan block names only the templates, so the preferences reach the planners - "
       f"'asked the planners for' them, the never-lines the code dropped 'applied' ({ta[:150]})")
    shutil.rmtree(cap, ignore_errors=True)
    tj("zz-st-taste7", style="hookdoc")
    jw("zz-st-taste7", "edit.json", {"shots": []})
    tj("zz-st-taste8")
    jw("zz-st-taste8", "plan.json", {"style": "documentary", "shots": [{"id": 1, "start": 0.0, "kind": "video"}]})
    TS.add("fewer animations, let the footage breathe", "graphics", all_=True)
    TS.add("calm piano music", "sound", all_=True)
    rc0, out0 = run("show", "zz-st-taste7", env={"YTA_TASTE_DIR": cap})
    readers("zz-st-taste7", plan=False)
    readers("zz-st-taste8", plan=False)
    rc, out, ta = applied("zz-st-taste7", env={"YTA_TASTE_DIR": cap})
    rc2, out2, ta2 = applied("zz-st-taste8", env={"YTA_TASTE_DIR": cap})
    i_t = out0.find("TASTE (BETA")
    ok(rc0 == 0 and "Viet Documentary is built by hand - no planner reads these lines: follow them yourself when you write edit.json"
       in out0[i_t:i_t + 500] and "the planners get it by themselves" not in out0
       and rc == 0 and not grp(ta, "asked the planners for") and grp(ta, "asked the sound pass for") == '"calm piano music"'
       and ta.split(" | ")[-1].startswith("for you to follow by hand (Viet Documentary is built by hand in edit.json")
       and '"fewer animations, let the footage breathe"' in ta.split(" | ")[-1]
       and rc2 == 0 and not grp(ta2, "asked the planners for") and grp(ta2, "asked the sound pass for") == '"calm piano music"'
       and grp(ta2, "not sent") == '"fewer animations, let the footage breathe" (this video was not planned with it)',
       f"(c) the sound pass alone read the taste (it wrote the snapshot): a hand-built Viet Documentary - show says Claude follows "
       f"the lines itself, done lists them for Claude by hand -, a video planned before the update - 'not sent' -, never 'asked "
       f"the planners for' ({ta2[:170]})")

    # (judge fix 5) a never-line on an overlay type (add refuses it: a hand-written taste.json) or on a typo is never 'applied'
    shutil.rmtree(cap, ignore_errors=True)
    os.makedirs(cap)
    mk = lambda i_, nm_, t_: {"id": i_, "text": t_, "area": "graphics", "never": nm_, "niche": "*", "label": "all your long videos",   # noqa: E731
                              "style": None, "by": "member", "src": "chat", "slug": None, "made": 1.0, "hidden": False}
    json.dump({"v": 1, "told": "2026-11-23", "undo": [], "items": [mk("ov000001", "lower_third", "I hate the lower thirds"),
                                                                   mk("ov000002", "quote_wal", "never the quote wall")]},
              open(os.path.join(cap, "taste.json"), "w", encoding="utf-8"))
    tj("zz-st-taste9")
    jw("zz-st-taste9", "plan.json", {"style": "documentary", "shots": [
        {"id": 1, "start": 0.0, "kind": "video", "overlays": [{"type": "lower_third", "text": "USS Missouri", "at": 0.5}]},
        {"id": 2, "start": 4.0, "kind": "video", "template": {"type": "quote_wall", "text": "x"}}]})
    from studio import plan_gemini as PG
    readers("zz-st-taste9", sound=False, known=PG.known_template)
    rc, out, ta = applied("zz-st-taste9", env={"YTA_TASTE_DIR": cap})
    ok(rc == 0 and not grp(ta, "applied") and grp(ta, "not applied") == ("never lower_third (plan.json still uses it); never quote_wal "
                                                                          "(no template is called that - check the name in plan.json)"),
       f"a never-line whose name is an overlay of plan.json, or a typo: 'not applied', never 'applied' ({ta[:170]})")

    # (judge fix 7) a member who used the taste (add, then forget) is never told about it: no one-time BETA line
    shutil.rmtree(cap, ignore_errors=True)
    tj("zz-st-taste10")
    TS.add("calm piano music under my voice", "sound", slug="zz-st-taste10")
    readers("zz-st-taste10")
    TS.forget("last")
    rc, out, ta = applied("zz-st-taste10", env={"YTA_TASTE_DIR": cap})
    ok(rc == 0 and TS.items() == [] and TS.told() and "TASTE (BETA)" not in out and TS.TELL not in out
       and grp(ta, "asked the sound pass for") == '"calm piano music under my voice"',
       f"add + forget: done never prints the one-time BETA line (add set told); the video planned with the line still names it "
       f"({out[-160:]!r})")
    os.environ["YTA_TASTE_DIR"] = os.path.join(TASTE_TMP, "taste")
    rc, out = run("done", "zz-st-taste4", "zz-st-taste4/out/x.mp4")
    ok(rc == 0 and "TASTE" not in out and out.endswith("done join"), "a video planned without the taste (no snapshot): done says nothing of it")
    empty = os.path.join(TASTE_TMP, "empty")
    jw("zz-st-taste3", TS.SNAP, {"v": 1, "slug": "zz-st-taste3", "made": 1.0, "niche": "*", "label": "all", "style": None,
                                 "guard": None, "items": []})
    rc, out = run("done", "zz-st-taste3", "zz-st-taste3/out/x.mp4", env={"YTA_TASTE_DIR": empty})
    rc2, out2 = run("done", "zz-st-taste3", "zz-st-taste3/out/x.mp4", env={"YTA_TASTE_DIR": empty})
    tw_ = json.load(open(os.path.join(empty, "taste.json"), encoding="utf-8")) if os.path.isfile(os.path.join(empty, "taste.json")) else {}
    ok(rc == 0 and TS.TELL in out and "TASTE APPLIED" not in out and rc2 == 0 and "TASTE (BETA)" not in out2 and tw_.get("told")
       and TS.TELL.startswith("TASTE (BETA): tell the member once, in one line: 'Tell me once how you like your edits (music, "
                              "animations, pacing) - I'll remember it for every next video.'"),
       "nothing remembered and never told: done prints the one-time BETA line ONCE (told is written), never again")
    broken = os.path.join(TASTE_TMP, "broken")
    os.makedirs(broken)
    open(os.path.join(broken, "taste.json"), "w").write("{not json")
    rc, out = run("show", "zz-st-taste4", env={"YTA_TASTE_DIR": broken})
    ok(rc == 0 and "Traceback" not in out and "TASTE (BETA): nothing remembered for this video yet" in out and "SOUND:" in out,
       "a broken taste.json never stops show (nothing remembered is said, the rest prints)")
finally:
    for pr in HELPERS:
        with contextlib.suppress(Exception):
            pr.kill()
            pr.wait(10)
    for k in KIDS:                                       # (the Python a .venv launcher started)
        with contextlib.suppress(Exception):
            os.kill(k, signal.SIGTERM)
    with contextlib.suppress(OSError):
        os.remove(TICKET)
    for n in NAMES:
        shutil.rmtree(os.path.join(PROJ, n), ignore_errors=True)
    shutil.rmtree(TASTE_TMP, ignore_errors=True)

print(("ALL OK" if not FAILED else f"FAILED {len(FAILED)} of") + f" ({N[0]} checks)")
for f in FAILED:
    print("  -", f)
sys.exit(1 if FAILED else 0)
