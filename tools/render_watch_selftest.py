"""Selftest: render watch (member-suggestions 4, 2026-11-23) - `python -m app.status watch <slug>`: QUIET by default since 2026-11-28
(the token audit's S2: every line it prints wakes the chat) - nothing until DONE (exit 0) / STOPPED (exit 3, a cloud box left: the
RunPod words) / NO CHANGE (exit 5) / the end after --max minutes (exit 4), then that one line; --every N (the member's "every 2
minutes"): one [watch] line now, then one a pass, NO CHANGE in the line; --once; a live cloud run's money and stall clock (app.status
watch / check, studio.cloud status); read-only - every project file byte-identical after; a key in a detail never printed; 5: a
20-minute fake render watched both ways (scaled 1:20) - its lines before / after. In-process, temp projects/_rw_* folders removed
after (studio.progress and the render lock read projects/ itself), fake progress.json / render.log / out/cloud/state.json + run.json;
YTA_WATCH_EVERY_S=0.2 (--every's pass), YTA_WATCH_POLL_S=0.2 (the quiet watch's look); app.status._procs (ONE PowerShell list of
the PC's processes - 10-17 s on a busy PC) is read once per project and kept, so the timing checks measure the watch, not
PowerShell (no check here starts or ends a process that names a project after its first look). No network.

    .venv\\Scripts\\python.exe tools\\render_watch_selftest.py      -> "ALL OK (N checks)"
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, hashlib, io, json, os, shutil, subprocess, sys, threading, time, uuid  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
with contextlib.suppress(Exception):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
os.environ.update(YTA_NO_AUTOPILOT="1", YTA_WATCH_EVERY_S="0.2", YTA_WATCH_POLL_S="0.2")
from app import status as STA  # noqa: E402
from studio import cloud as CL, progress as PG  # noqa: E402
_PROCS, _procs_real = {}, STA._procs


def _procs_once(slug):
    """the real process list of a project, read once (see the docstring)"""
    if slug not in _PROCS:
        _PROCS[slug] = _procs_real(slug)
    return _PROCS[slug]


STA._procs = _procs_once
PJ = os.path.join(ROOT, "projects")
TAG = "_rw_" + uuid.uuid4().hex[:6]
MADE, N = [], [0]
T_START = time.time() - 3600                                    # (one start for every progress.json: rewriting one leaves its bytes)
from studio import cloudkeys as CK  # noqa: E402
CK._values = lambda: ["rpa_" + "X" * 40]                       # (a saved Cloud render key, in this process only - never .env)
HELPER = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))     # (a live pid that is not this process: a fresh
#                                                                                         render lock of another process = "running")


def done_up(code):
    with contextlib.suppress(Exception):
        HELPER.kill()
    for d in MADE:
        shutil.rmtree(d, ignore_errors=True)
    sys.exit(code)


def ok(cond, what):
    N[0] += 1
    print(("  ok  " if cond else "FAILED: ") + what, flush=True)
    if not cond:
        done_up(1)


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh)


def proj(name, status="running", stage="render", detail=""):
    slug = f"{TAG}-{name}"
    root = os.path.join(PJ, slug)
    MADE.append(root)
    os.makedirs(root)
    jw(os.path.join(root, "job.json"), {"id": uuid.uuid4().hex[:8], "slug": slug, "title": name, "created": time.time(),
                                        "status": status, "stage": stage, "options": {"runner": "claude", "style": "documentary"},
                                        "stages": {"render": {"label": "Render video", "status": "running", "pct": 40, "detail": detail}}})
    return slug, root


def prog(slug, cur, pct, detail, started=None, base=0, overall_steps=None):
    steps = overall_steps or {"transcribe": {"pct": 100}, "plan": {"pct": 100}, "footage": {"pct": 100}, "linecheck": {"pct": 100},
                              "build": {"pct": 100}}
    steps = dict(steps, **{cur: {"pct": pct, "detail": detail}})
    jw(os.path.join(PJ, slug, "progress.json"), {"current": cur, "steps": steps, "started": started or T_START, "base": base})


def lock(root):
    p = os.path.join(root, f".render.{HELPER.pid}.lock")
    open(p, "w").write(str(HELPER.pid))
    return p


def snap(root):
    return {os.path.relpath(p, root): hashlib.md5(open(p, "rb").read()).hexdigest()
            for p in glob.glob(os.path.join(root, "**", "*"), recursive=True) + glob.glob(os.path.join(root, ".*")) if os.path.isfile(p)}


def run(slug, *args):
    """python -m app.status watch <slug> <args> in this process -> (exit code, its lines)"""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            STA.main(["watch", slug, *args])
            code = 0
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
    return code, [ln for ln in out.getvalue().splitlines() if ln.strip()]


try:
    # ================================================================ 1. a local render
    print("1. a local render: --once; --every: the first line at once, then one a pass, NO CHANGE in it; quiet: one line at the end")
    s1, r1 = proj("local")
    prog(s1, "render", 41, "3/12 parts done, p4 60%")
    lock(r1)
    before = snap(r1)
    t0 = time.time()
    code, lines = run(s1, "--once")
    ok(code == 0 and len(lines) == 1 and lines[0].startswith("[watch] ") and "render 41% (3/12 parts done, p4 60%)" in lines[0]
       and "| overall " in lines[0] and "left" in lines[0] and lines[0].endswith("| running") and time.time() - t0 < 30,
       f"--once: one line at once, the render's % / parts / time left, running ({lines})")
    code, lines = run(s1, "--every", "120", "--max", "0.1")    # (6 s: a pass reads the process list - 0.5-2 s on a busy PC; 2 passes at least)
    ok(code == 4 and len(lines) >= 3 and all("render 41%" in x for x in lines[:-1])
       and lines[-1] == "[watch] watch ended after 0.1 min - the render goes on by itself; start the watch again",
       f"--every (the member asked for updates): a line every pass, then 'watch ended' - exit 4 (the render goes on by itself) "
       f"({len(lines)} lines, exit {code})")
    code, lines = run(s1, "--every", "120", "--max", "0.1", "--quiet-min", "0.005")
    ok(code == 4 and any("| NO CHANGE for 0 min - python -m app.status check " + s1 in x for x in lines),
       f"--every: the same % + detail past the quiet window: NO CHANGE in the line, and the command that says why ({lines[-2:]})")
    ok(all(len(x) <= 300 for x in lines), "every line at most 300 characters")
    code, lines = run(s1, "--max", "0.05")
    ok(code == 4 and lines == ["[watch] watch ended after 0.05 min - the render goes on by itself; start the watch again"],
       f"QUIET (the default): nothing while the render runs - only 'watch ended' at --max, exit 4: start it again ({lines})")
    code, lines = run(s1, "--max", "0.5", "--quiet-min", "0.005")
    ok(code == 5 and len(lines) == 1 and "render 41% (3/12 parts done, p4 60%)" in lines[0]
       and lines[0].endswith("| NO CHANGE for 0 min - python -m app.status check " + s1),
       f"QUIET: the same % + detail past the quiet window ends the watch with ONE NO CHANGE line and the command that says "
       f"why - exit 5 ({lines})")
    prog(s1, "render", 41, "3/12 parts done, p4 60% rpa_" + "X" * 40)
    code, lines = run(s1, "--once")
    ok(code == 0 and "rpa_" + "X" * 40 not in lines[0], f"a RunPod-like key inside a detail is never printed ({lines[0][-90:]})")
    prog(s1, "render", 41, "3/12 parts done, p4 60%")
    # ================================================================ 2. STOPPED / DONE
    print("2. STOPPED (a failed part: the --only command, exit 3) and DONE (QC 100% / the request done: exit 0)")
    s2, r2 = proj("stopped")
    prog(s2, "render", 60, "6/10 parts done")
    open(os.path.join(r2, "render.log"), "w", encoding="utf-8").write(
        "10:00  built 10 parts\n10:20  STOPPED: parts [3] failed twice - fix them\n")
    code, lines = run(s2)
    ok(code == 3 and len(lines) == 1 and "STOPPED: the render stopped" in lines[0] and "--only 3" in lines[0],
       f"render.log 'STOPPED ... parts [3] failed' -> STOPPED with its carry-on (--only 3), exit 3 ({lines})")
    s3, r3 = proj("qc")
    prog(s3, "qc", 100, "QC passed")                       # (the render's process closed: no lock - 2026-11-24 review: this case
    code, lines = run(s3)                                 #  held a live lock before, a state that never lasts in a real run)
    ok(code == 0 and len(lines) == 1 and "DONE" in lines[0], f"QC at 100% and nothing runs: DONE, exit 0 ({lines})")
    s4, r4 = proj("done", status="done")
    j4 = json.load(open(os.path.join(r4, "job.json"), encoding="utf-8"))
    j4["video"] = f"{s4}/out/{s4}.mp4"
    jw(os.path.join(r4, "job.json"), j4)
    prog(s4, "qc", 100, "")
    code, lines = run(s4)
    ok(code == 0 and lines and lines[0].startswith("[watch] ") and "DONE - done - " + j4["video"] in lines[0],
       f"the request done: DONE with check()'s words, exit 0 ({lines})")
    # ---------------------------------------------------------------- 2b. (2026-11-24 review) DONE once nothing of the video runs
    print("2b. DONE once nothing of the video runs (its request still 'running', stand-ins left) - never on a re-render's old QC")
    s7, r7 = proj("ended")
    prog(s7, "render", 90, "9/10 parts done")
    lk7 = lock(r7)
    m7 = {}
    l7a, e7a = STA.watch_pass(s7, m7)
    os.remove(lk7)
    prog(s7, "qc", 100, "QC passed")
    l7b, e7b = STA.watch_pass(s7, m7)
    ok(e7a is None and e7b == 0 and "DONE" in l7b and "STOPPED" not in l7b,
       f"the render's process closed after QC 100% (its request still 'running': check() says idle): DONE, not STOPPED ({l7b})")
    l7c, e7c = STA.watch_pass(s7, {})
    ok(e7c == 0 and "DONE" in l7c, f"...and a watch started after that end: DONE on its first pass ({l7c})")
    jw(os.path.join(r7, "fetch_run.json"), {"how": "done", "started": time.time() - 900, "beat": time.time() - 600,
                                            "ended": time.time() - 600, "done": 10, "n": 10, "doing": "done", "pid": 999999})
    jw(os.path.join(r7, "sources.json"), {"3": {"yt_skipped": True, "platform": "photo", "file": "media/shot_3.jpg"}})
    kd = []
    STA.check(s7, kd)
    l7d, e7d = STA.watch_pass(s7, {})
    ok(kd[:1] == ["fetch_over"] and e7d == 0 and "DONE" in l7d and "--retry-skipped" not in l7d,
       f"stand-ins left by the footage step (check(): fetch_over) and the render done: DONE - never the fetch's retry after the "
       f"render ({kd[:1]}, {l7d})")
    s8, r8 = proj("rerender")
    prog(s8, "qc", 100, "QC passed")                       # (the video before this render)
    lk8 = lock(r8)
    m8 = {}
    l8a, e8a = STA.watch_pass(s8, m8)
    prog(s8, "render", 10, "1/10 parts done")
    l8b, e8b = STA.watch_pass(s8, m8)
    prog(s8, "qc", 100, "QC passed")
    l8c, e8c = STA.watch_pass(s8, m8)                      # (the new QC 100% while its process still closes: not DONE yet)
    os.remove(lk8)
    l8d, e8d = STA.watch_pass(s8, m8)
    ok(e8a is None and "DONE" not in l8a and e8b is None and e8c is None and e8d == 0 and "DONE" in l8d,
       f"a re-render: the old QC 100% on the first pass is not DONE, the new one is once its process closed ({l8a} / {l8d})")
    # (round 3) a re-render that finishes BETWEEN two passes (--every 300): progress.json written again = a fresh QC
    s10, r10 = proj("between")
    prog(s10, "qc", 100, "QC passed")
    lk10 = lock(r10)
    m10 = {}
    l10a, e10a = STA.watch_pass(s10, m10)
    time.sleep(0.05)
    prog(s10, "qc", 100, "QC passed (again)")                 # (its parts, its join, its QC - all between the two passes)
    os.remove(lk10)
    l10b, e10b = STA.watch_pass(s10, m10)
    ok(e10a is None and e10b == 0 and "DONE" in l10b,
       f"a re-render that finished between two passes (progress.json written again): DONE, never STOPPED ({l10b})")
    # (round 3) the first pass lands while THIS render closes: its QC written after its lock's start = fresh
    s11, r11 = proj("closing")
    p11 = os.path.join(r11, f".render.{HELPER.pid}.lock")
    open(p11, "w").write(f"{HELPER.pid} {time.time() - 600:.0f}")   # (it started 10 min ago)
    prog(s11, "qc", 100, "QC passed")                         # (its own QC, just now)
    m11 = {}
    l11a, e11a = STA.watch_pass(s11, m11)
    os.remove(p11)
    l11b, e11b = STA.watch_pass(s11, m11)
    ok(e11a is None and e11b == 0 and "DONE" in l11b,
       f"the first pass during this render's closing seconds (its QC newer than its lock's start): DONE once it closed ({l11b})")
    # (round 3) a console Cloud render run / resume is a render before it takes its lock
    s12, r12 = proj("cloudrun")
    prog(s12, "qc", 100, "QC passed")                         # (the video before this run)
    cl12 = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)", "-m", "studio.cloud", s12, "run", "--detach"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    try:
        k12 = []
        STA.check(s12, k12)
        l12, e12 = STA.watch_pass(s12, {})
    finally:
        cl12.kill()
    ok(k12[:1] == ["render_live"] and e12 is None and "DONE" not in l12,
       f"a console 'studio.cloud <slug> run' before its render lock: render_live - never DONE on the old QC ({k12[:1]}, {l12})")
    # ================================================================ 3. a cloud render
    print("3. a live Cloud render: % / parts back / the money so far / its stall clock / the box's own deadline; box_left: STOPPED")
    s5, r5 = proj("cloud", detail="cloud render: 5 of 10 parts back, 3 rendering")
    prog(s5, "render", 55, "cloud render: 5 of 10 parts back, 3 rendering")
    now = time.time()
    jw(os.path.join(r5, "out", "cloud", "state.json"), {"state": "rendering", "pid": os.getpid(), "at": now, "pct": 55,
                                                       "detail": "cloud render: 5 of 10 parts back, 3 rendering", "usd": 0.141,
                                                       "cap_usd": 0.9, "gpu": "RTX A5000", "provider": "runpod",
                                                       "progress_at": now - 185, "stall_s": 1260})
    jw(os.path.join(r5, "out", "cloud", "run.json"), {"runid": "r1", "box": {"id": "b1", "gpu": "RTX A5000", "provider": "runpod",
                                                                              "label": "yta-r1", "deadline": now + 3600, "state": "running"},
                                                       "parts": {str(i): {"state": "done" if i <= 5 else "rendering"} for i in range(1, 11)},
                                                       "history": []})
    before5 = snap(r5)
    code, lines = run(s5, "--once")
    hm = time.strftime("%H:%M", time.localtime(now + 3600))
    ok(code == 0 and "cloud render 55% (5 of 10 parts back, 3 rendering)" in lines[0]
       and "about $0.14 so far - never more than $0.90" in lines[0]
       and "last part 3 min ago (the studio deletes the box by itself after 21 min without one)" in lines[0]
       and f"the box deletes itself by {hm}" in lines[0],
       f"the live cloud run: its %, the parts back, the page's money words, the studio's own stall clock, the box's deadline ({lines})")
    ck = "\n".join(STA.check(s5))
    ok("CLOUD RENDER: running - cloud render: 5 of 10 parts back, 3 rendering - about $0.14 so far - never more than $0.90 - last part 3 "
       "min ago" in ck, "app.status check's CLOUD RENDER line carries the same two facts (its verdict words unchanged)")
    st_out = io.StringIO()
    with contextlib.redirect_stdout(st_out):
        with contextlib.suppress(SystemExit):
            CL.main([s5, "status"])
    ok("SPENT SO FAR: about $0.14 - never more than $0.90" in st_out.getvalue()
       and "LAST PROGRESS: 3 min ago - the studio deletes the box by itself after 21 min without progress" in st_out.getvalue(),
       f"studio.cloud <slug> status of the live run: SPENT SO FAR + LAST PROGRESS ({st_out.getvalue().strip()[-220:]})")
    ok(snap(r5) == before5 and snap(r1) == before, "read-only: every file of the watched projects byte-identical after the watch")
    s6, r6 = proj("boxleft", status="running", detail="STOPPED: cloud render - the box could not be confirmed deleted")
    prog(s6, "render", 70, "cloud render: stopped")
    jw(os.path.join(r6, "out", "cloud", "state.json"), {"state": "box_left", "pid": os.getpid(), "at": now,
                                                       "error": "the box could not be confirmed deleted", "usd": 0.2, "cap_usd": 0.9})
    jw(os.path.join(r6, "out", "cloud", "run.json"), {"runid": "r2", "box": {"id": "b2", "gpu": "RTX A5000", "provider": "runpod",
                                                                              "label": "yta-r2", "deadline": now + 600}, "history": []})
    code, lines = run(s6)
    ok(code == 3 and "STOPPED: the cloud render stopped" in lines[0]
       and lines[0].endswith("- a rented box may still be running - delete it in your RunPod console now"),
       f"a cloud box left behind: STOPPED + the RunPod words, exit 3 ({lines})")
    fin_out = io.StringIO()
    jw(os.path.join(r5, "out", "cloud", "state.json"), {"state": "done", "pid": os.getpid(), "at": now, "pct": 100, "usd": 0.31,
                                                       "cap_usd": 0.9})
    rj = json.load(open(os.path.join(r5, "out", "cloud", "run.json"), encoding="utf-8"))
    rj["box"].update(destroyed=now, state="deleted")             # (a finished run's box is gone: status never asks the provider)
    jw(os.path.join(r5, "out", "cloud", "run.json"), rj)
    with contextlib.redirect_stdout(fin_out):
        with contextlib.suppress(SystemExit):
            CL.main([s5, "status"])
    ok("SPENT SO FAR" not in fin_out.getvalue() and "LAST PROGRESS" not in fin_out.getvalue() and "STATE: done" in fin_out.getvalue(),
       "a finished cloud run's status lines unchanged (no SPENT SO FAR / LAST PROGRESS)")
    # (2026-11-24 review) the box deleted (joining / sound): no stall clock, no deadline; a new run building: never the last run's money
    jw(os.path.join(r5, "out", "cloud", "state.json"), {"state": "joining", "pid": os.getpid(), "at": now, "pct": 96,
                                                       "detail": "cloud render: joining the parts", "usd": 0.31, "cap_usd": 0.9,
                                                       "progress_at": now - 185, "stall_s": 1260})
    code, lines = run(s5, "--once")
    ok(code == 0 and "cloud render 96% (joining the parts)" in lines[0] and "about $0.31 so far" in lines[0]
       and "last part" not in lines[0] and "deletes itself" not in lines[0],
       f"joining after the box was deleted: the money of this run, no stall clock, no deadline ({lines[0]})")
    jw(os.path.join(r5, "out", "cloud", "state.json"), {"state": "building", "pid": os.getpid(), "at": now, "pct": 2,
                                                       "detail": "cloud render: building the parts", "usd": 0.31, "cap_usd": 0.9})
    code, lines = run(s5, "--once")
    ok(code == 0 and "cloud render 2% (building the parts)" in lines[0] and "$" not in lines[0],
       f"a new run building (no box yet): never the last run's money ({lines[0]})")
    j6 = json.load(open(os.path.join(r6, "job.json"), encoding="utf-8"))
    j6.update(status="done", video=f"{s6}/out/{s6}.mp4")
    jw(os.path.join(r6, "job.json"), j6)
    code, lines = run(s6)
    ok(code == 0 and "DONE" in lines[0] and lines[0].endswith("- a rented box may still be running - delete it in your RunPod console now"),
       f"a box left behind and the request done: DONE + the RunPod words, exit 0 ({lines})")
    s9, r9 = proj("cloudstop")
    os.remove(os.path.join(r9, "job.json"))
    jw(os.path.join(r9, "out", "cloud", "state.json"), {"state": "stopped", "pid": None, "at": time.time() + 1, "error": "Stopped."})
    code, lines = run(s9)
    ok(code == 3 and "STOPPED: the cloud render ended (stopped): Stopped." in lines[0],
       f"a cloud run that stopped since the watch began, on a project with no job.json: STOPPED, exit 3 ({lines})")
    # ================================================================ 4. the docs
    print("4. the docs: the make-video rule, the editor-export pointer, detach's line, What's new, the Prompt guide")
    mv = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read()
    ee = open(os.path.join(ROOT, ".claude", "skills", "editor-export", "SKILL.md"), encoding="utf-8").read()
    dt = open(os.path.join(ROOT, "studio", "detach.py"), encoding="utf-8").read()
    ok("python -m app.status watch <slug>" in mv and "Monitor tool" in mv and "silent until DONE, STOPPED or NO CHANGE" in mv
       and '"every 2 minutes" = `--every 120`' in mv and "--every 300" in mv and "`watch <slug> --max 9` in the foreground" in mv
       and "every 2 minutes, unasked" not in mv and "The progress is on the page (My videos)" in mv,
       "make-video's Speed rules: the quiet watch (the Monitor tool on app.status watch: one line at its end), the progress on "
       "the page, the 2-minute lines only on the member's words, the no-monitor fallback")
    ok("app.status watch" in ee and "quiet until DONE or STOPPED" in ee and "SPENT SO FAR" in ee and "LAST PROGRESS" in ee,
       "editor-export's Cloud render: the pointer (quiet; the 2-minute line on the member's words)")
    ok("python -m app.status watch {slug}" in dt and 'if module in ("studio.render_parts", "studio.cloud"):' in dt
       and "quiet until DONE / STOPPED / NO CHANGE" in dt and "every 2 min" in dt,
       "a --detach render's start says how to get its end in the chat (quiet; the 2-minute line on the member's words) - a "
       "render's only (2026-11-24 review)")
    wn_ = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids_ = [e_["id"] for e_ in wn_]
    fix_ = min([i for i, e_ in enumerate(wn_) if str(e_.get("title", "")).startswith(("Fix:", "Fixes:"))] or [len(wn_)])
    qw = wn_[ids_.index("2026-11-28-quiet-render-watch")] if "2026-11-28-quiet-render-watch" in ids_ else {}
    ok(qw and ids_.index(qw["id"]) < fix_ and "every 2 minutes" in json.dumps(qw) and "My videos" in json.dumps(qw) and qw.get("try")
       and not any(x in json.dumps(qw) for x in (".py", "studio.", "app.status", "--every", "/api/")),
       "What's new: the quiet watch among the features (above every Fix) in plain words - it speaks when done / stopped / stuck, "
       "the progress on the page, \"every 2 minutes\" for the lines")
    gd_ = open(os.path.join(ROOT, "app", "static", "guide", "index.html"), encoding="utf-8").read()
    gi_ = gd_[gd_.find("Is my video stuck or just slow?"):]
    gi_ = gi_[:gi_.find('<div class="item">')]
    ok("waits quietly and tells you once" in gi_ and "in My videos" in gi_ and "every 2 minutes" in gi_
       and "posts a short line every 2 minutes on its own" not in gd_,
       "the members' Prompt guide: during a render Claude is quiet until done / stopped / stuck, the progress in My videos, "
       "'every 2 minutes' for the lines - never 'a line every 2 minutes on its own'")
    # ================================================================ 5. the before / after number: a 20-minute fake render
    print("5. a 20-minute fake render watched both ways (scaled 1:20: 1 min = 3 s): the lines that wake the chat")
    SCALE = 3.0                                               # (seconds a minute of the fake render takes here)

    def fake_render(slug, root, minutes=20, parts=10):
        lk = lock(root)
        t0 = time.time()
        while (time.time() - t0) / SCALE < minutes:
            k = int((time.time() - t0) / SCALE / minutes * parts)
            prog(slug, "render", int(100 * k / parts), f"{k}/{parts} parts done")
            time.sleep(SCALE * 1.7)                           # (a part about every 2 min: the render's own pace)
        os.remove(lk)
        prog(slug, "qc", 100, "QC passed")

    counts = {}
    for how, args_, env_ in (("before", ["--every", "120"], {"YTA_WATCH_EVERY_S": f"{2 * SCALE:g}"}),
                             ("after", [], {"YTA_WATCH_POLL_S": f"{2 * SCALE:g}"})):   # (both look every 2 minutes, scaled)
        s_, r_ = proj("twenty-" + how)
        prog(s_, "render", 0, "0/10 parts done")
        keep_ = {k_: os.environ.get(k_) for k_ in env_}
        os.environ.update(env_)
        th_ = threading.Thread(target=fake_render, args=(s_, r_), daemon=True)
        th_.start()
        try:                                                  # (the watch's own limits, scaled: --max 25 min, --quiet-min 10 min)
            counts[how] = run(s_, *args_, "--max", f"{25 * SCALE / 60:g}", "--quiet-min", f"{10 * SCALE / 60:g}")
        finally:
            th_.join(timeout=60)
            for k_, v_ in keep_.items():
                if v_ is None:
                    os.environ.pop(k_, None)
                else:
                    os.environ[k_] = v_
    (cb, lb), (ca, la) = counts["before"], counts["after"]
    ok(cb == 0 and ca == 0 and "DONE" in lb[-1] and len(la) == 1 and "DONE" in la[0] and len(lb) >= 6
       and not any("DONE" in x or "NO CHANGE" in x for x in lb[:-1]),
       f"a 20-minute render: before (a line every 2 min, the old default) {len(lb)} lines - each one wakes the chat; after (quiet) "
       f"{len(la)} line: DONE")
    print(f"  NUMBER item 1: a 20-min fake render watch printed {len(lb)} lines before (every 2 min) and {len(la)} after (quiet) - "
          f"each printed line wakes the chat once", flush=True)
finally:
    with contextlib.suppress(Exception):
        HELPER.kill()
    for d_ in MADE:
        shutil.rmtree(d_, ignore_errors=True)
ok(not any(os.path.isdir(d_) for d_ in MADE), "the temp projects are gone")
print(f"ALL OK ({N[0]} checks)")
