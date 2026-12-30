# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE.
"""Selftest: the video's time table (studio/timetable.py, video-time item 13, 2026-12-02) - offline, fake project folders only.

    python tools\\timetable_selftest.py      -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"
    TT_ONLY=2,5 ...                          only those sections

 1. MARKS: mark / span write one line per start / end with the PC's awake clock (an end writes timetable.json + timetable.txt);
    span says how a step ended (done, failed: <error>, stopped (exit 3), stopped by hand, cancelled) and lets its error go on
    unchanged; a tick; never a folder made, no lock file left, nothing in a folder that is no video's, nothing with
    YTA_TIMETABLE=0, marks but no table for another desk's request
 2. A PAGE / AUTOPILOT VIDEO (job.json stages + an Autopilot run log + its script request + the footage record + the marks of
    the steps that keep none): Footage and Replacement come from fetch_times.jsonl, the subject films' own time is taken out of
    the run they sit in, the table's footage time IS the delivery report's (studio.footage.times), the auto-approved review is
    hidden, the render = build -> join, wall = busy + asleep + gaps, the gaps named (the sourcing turn, the page's stage)
 3. AN OLDER CONSOLE VIDEO (no marks, no footage record): job.log lines across midnight (the day read back from the file's time)
    and progress.json - approximate (~); the ledger exact; a script written before the video shown, not counted
 4. A VIDEO STILL RUNNING / A STEP SKIPPED / A CRASH MID-STEP: a live footage run = running with its working time so far, a run
    cut off = STOPPED up to its last sign of life (and with its end once the next run wrote its line), an open mark of a dead
    process = STOPPED with no end written, "*" ends what a job left open, a start handed to agents, a render after delivery
 5. A PC THAT SLEPT: a footage run counts its WORKING seconds (as FOOTAGE SOURCES does), a marked step and a gap read the awake
    clock; a restart between two marks claims nothing; wall = busy + asleep + gaps
 6. THE EDITOR WINDOW: its Render button's run (editor_render.json) and the member's approval (job.json "editor") - the flow, the
    gap before the render, the EDITOR RENDER line (finished / STOPPED / cut off), the render's time from it when nothing finer
 7. THE AGENT STEPS' LEDGER (effort.json) paired as studio.effort.totals pairs it, the brain's effort, the assembly line
 8. THE HOOKS: studio.fetch (the subject films inside its run, the turn, the table at its end - and NO footage mark: the journal's
    own lines are read), app/jobs.py (a stage's start / end, the AI check, no replacement mark), studio.render_parts.run,
    studio.sounddesign, studio.plan_agents, studio.voices voiceover, studio.effort ledger, studio.autopilot (ready), app.status
    (check prints the TIMES block above its VERDICT - the VERDICT stays the last line - and writes nothing), studio.hookdoc (clips =
    the footage, build / render = the render: a real child process), studio.fastexport (its main writes the table as the export
    ends, done or stopped)
 9. NEVER A STOP: broken / missing sources, a project that does not exist, the cost of an end mark
10. THE DOCS: What's new, the suggestions map, the make-video skill, the new files' notices and line ends
11. A STEP THAT STOPPED AND RAN AGAIN: a page stage resumed after a failure (Resume) / after a studio restart (no end written) /
    cancelled - its runs, the wait a gap; a resumed render (build -> join); app/jobs.py stage() ticks a restart (pending again, or
    still 'running' from a studio that stopped); a console render killed then run again (its run counted and said, its start in
    the gap); the Editor window's run written as it ends (finished / STOPPED, never 'running (finishing)'); a page video's sound
    effects inside its render; your approval without the replacement inside it; app.editor's own reading of its run
12. A STOP THAT RAN NOTHING (a Resume the preflight / licence check stopped: pipeline() writes its error on the stage that ran last -
    a run ends at its FIRST end, an end the new studio wrote is no end of the old run; a Replace that failed in the review), a studio
    restart inside the page's render / join (the build and render before it stay known), the Script Reaper's voice-over spoken before
    the request, app.status check while a video is made (the step running now; --times: all of it), timetable.txt's written time,
    your approval said apart in the busy time, no job.log read for a Sound row it never holds; your approval when the Replace
    inside it failed / the video stopped / was cancelled: STOPPED, never FAILED with another step's error (that stays on its row)
13. ONE SLEEP COUNTED ONCE where two records of a step overlap - the console's redo (the ledger around its fetch child's journal
    line), the page's AI check (auto_qc's marks around the review agents' ledger events), the page's transcribe and planner-agents
    plan (a stage around its command's own span), the console's sound (the apply span inside the ledger's gaps -> apply) -, your
    approval around a Replace that slept, two steps side by side: a step that worked never reads 0 s, the PC asleep once,
    wall = busy + asleep + gaps, FOOTAGE SOURCES still agrees
14. THE OTHER FINISHES AND FLOWS: a Fast export (finished: the Render row from its own record, its sound pass inside it, the video
    finished by it - running - cut off - stopped with an error), a Cloud render (console; the page's run whose app.status done
    comes before its end), an Autopilot Short (the Shorts engine's rows, no 'before the time table' note), a script that came with
    the request, that note only for a flow that writes marks
15. A VIET DOCUMENTARY AND THE OTHER ROWS OF REVIEW 4: studio.hookdoc's video (Footage = its real clips, Plan = Claude's edit.json,
    Render = its build + render - never 'not run'; while it is made: its own order), the console's sound brief made before the
    render (Render 'not yet' while the video is made - 'not reached' once it stopped), a row's start / end from its counted runs (a
    redo's subject films with nothing to do), Autopilot's own voice-over uploaded on its card (said, and the gap that waited for it),
    its sound pass around a command that reads the awake clock (no 'sleep not known'), YTA_TIMETABLE=0 in app.status check
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time, types  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
with contextlib.suppress(Exception):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="timetable_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")     # (the Autopilot runs and the script requests: temp ones)
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "script_lab")
os.environ.pop("YTA_TIMETABLE", None)
os.environ["YTA_SOURCING_QUEUE"] = "0"                                 # (the fetch hook: no sourcing turn on this PC's queue)
os.environ["YTA_TEAM_HOME"] = os.path.join(TMP, "team")               # (Team mode: an unlinked team folder)
os.environ["YTA_NO_SUGGEST"] = "1"                                     # (app.status error / done: no NEXT STEP block, no ledger)
from studio import timetable as TT  # noqa: E402

PT = os.path.join(TMP, "projects")                                    # the fake project folders
REAL = os.path.join(ROOT, "projects")                                 # (the hooks that read ROOT/projects: zz-tt-* removed after)
REAL_NAMES = ("zz-tt-rp", "zz-tt-sd", "zz-tt-hd8")
ONLY = {x.strip() for x in os.environ.get("TT_ONLY", "").split(",") if x.strip()}
N, FAILED = [0], []
NOW = time.time()
BOOT = int(NOW - 600000)                                              # a PC start for the fake awake clocks
T = lambda minutes: NOW - minutes * 60                                # noqa: E731


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILED.append(what)


def proj(slug, job=None, base=PT, **files):
    d = os.path.join(base, slug)
    os.makedirs(d, exist_ok=True)
    if job is not None:
        json.dump(dict({"id": slug, "slug": slug, "title": slug, "created": T(400), "status": "running", "stage": "upload",
                        "options": {"runner": "claude"}}, **job), open(os.path.join(d, "job.json"), "w", encoding="utf-8"))
    for name, v in files.items():
        p = os.path.join(d, name.replace("__", "/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(v if isinstance(v, str) else json.dumps(v))
    return d


def jl(d, name, rows):
    with open(os.path.join(d, name), "a", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def marks(d, rows):
    jl(d, TT.MARKS, rows)


def read_marks(d):
    out = []
    try:
        for x in open(os.path.join(d, TT.MARKS), encoding="utf-8"):
            with contextlib.suppress(ValueError):
                out.append(json.loads(x))
    except OSError:
        pass
    return out


def steps_of(d, clock=False):
    return [(m["step"], m["ev"]) for m in read_marks(d) if clock or m["step"] != "clock"]


def row(tab, key):
    return next((r for r in tab["steps"] if r["key"] == key), None)


def near(a, b, tol=1.5):
    return a is not None and b is not None and abs(a - b) <= tol


def shots(n):
    return {"shots": [{"id": i, "kind": "clip", "start": i * 5.0} for i in range(1, n + 1)]}


def dead_pid():
    """the pid of a process that has ended (a new process given that pid later started after any mark written now)"""
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid


class Cancelled(Exception):
    pass


def section1():
    print("1. MARKS: mark / span / tick - one line each, an end writes the table; never a stop, never a folder")
    d = proj("zz-tt-marks", {"status": "running"})
    TT.mark("zz-tt-marks", "plan", "start", pdir=d, what="Gemini")
    ms = read_marks(d)
    ok(len(ms) == 1 and ms[0]["step"] == "plan" and ms[0]["ev"] == "start" and ms[0]["pid"] == os.getpid()
       and ms[0]["what"] == "Gemini" and near(ms[0]["t"], time.time(), 5),
       f"a start: one line {{t, step, ev, pid, what}} ({ms[:1]})")
    u, b = TT._clock()
    ok(u is None or (near(ms[0].get("u"), u, 5) and near(ms[0].get("b"), b, 5) and 0 < u <= time.time() - b + 5),
       f"...with the PC's awake clock and its start (awake {u and round(u / 3600, 1)} h of {b and round((time.time() - b) / 3600, 1)} h up)")
    ok(not os.path.exists(os.path.join(d, TT.JSON_OUT)), "a start writes no table")
    TT.mark("zz-tt-marks", "plan", "end", pdir=d, how="done")
    ok(os.path.isfile(os.path.join(d, TT.JSON_OUT)) and os.path.isfile(os.path.join(d, TT.TXT_OUT)),
       "an end writes timetable.json + timetable.txt into the video's folder")
    tab = json.load(open(os.path.join(d, TT.JSON_OUT), encoding="utf-8"))
    txt = open(os.path.join(d, TT.TXT_OUT), encoding="utf-8").read()
    ok(row(tab, "plan")["state"] == "skipped" and "TIME TABLE zz-tt-marks" in txt and "Plan" in txt,
       "the table read back: the plan that took under 2 s is 'skipped (nothing to do)', the text names it")
    with TT.span("zz-tt-marks", "render", pdir=d):
        pass
    ok(read_marks(d)[-1].get("how") == "done" and read_marks(d)[-2]["ev"] == "start", "span: start, then end how 'done'")
    err = RuntimeError("part 3 failed twice")
    try:
        with TT.span("zz-tt-marks", "render", pdir=d):
            raise err
    except RuntimeError as e:
        caught = e
    else:
        caught = None
    ok(caught is err and read_marks(d)[-1]["how"] == "failed: RuntimeError: part 3 failed twice",
       "span: the step's own error goes on unchanged, its end says 'failed: RuntimeError: ...'")
    for exc, want in ((SystemExit(3), "stopped (exit 3)"), (SystemExit(0), "done"), (SystemExit("no Gemini key"), "stopped: no Gemini key"),
                      (KeyboardInterrupt(), "stopped by hand"), (Cancelled(), "cancelled")):
        try:
            with TT.span("zz-tt-marks", "voice", pdir=d):
                raise exc
        except BaseException:                                       # noqa: BLE001
            pass
        ok(read_marks(d)[-1]["how"] == want, f"span: {type(exc).__name__}({getattr(exc, 'code', '')}) -> how '{want}'")
    os.remove(os.path.join(d, TT.JSON_OUT))
    TT.tick("zz-tt-marks", d)
    last = read_marks(d)[-1]
    ok(last["step"] == "clock" and last["ev"] == "tick" and not os.path.exists(os.path.join(d, TT.JSON_OUT)),
       "tick: the awake clock as one line (a step that keeps its own record calls it), no table")
    TT.tick("zz-tt-marks", d, write=True)
    ok(os.path.isfile(os.path.join(d, TT.JSON_OUT)), "tick(write=True): a step with its own record ended - the table is written")
    ok(not [f for f in os.listdir(d) if f.endswith((".lock", ".tmp"))], f"no lock or temp file is left in the video's folder ({sorted(os.listdir(d))})")
    gone = os.path.join(PT, "zz-tt-gone")
    TT.mark("zz-tt-gone", "render", "end", pdir=gone)
    TT.tick("zz-tt-gone", gone, write=True)
    ok(not os.path.exists(gone), "a mark for a project that does not exist makes no folder (a deleted project stays deleted)")
    bare = proj("zz-tt-bare")
    TT.mark("zz-tt-bare", "render", "start", pdir=bare)
    ok(os.listdir(bare) == [], "a folder that holds no request (a selftest's bare folder): nothing written")
    os.environ["YTA_TIMETABLE"] = "0"
    d0 = proj("zz-tt-off", {"status": "running"})
    TT.mark("zz-tt-off", "render", "end", pdir=d0)
    ok(not os.path.exists(os.path.join(d0, TT.MARKS)) and TT.write_table("zz-tt-off", d0) is None, "YTA_TIMETABLE=0: no marks, no table")
    os.environ.pop("YTA_TIMETABLE", None)
    dp = proj("zz-tt-pod", {"kind": "podcast", "status": "running"})
    TT.mark("zz-tt-pod", "transcribe", "end", pdir=dp)
    ok(read_marks(dp) and not os.path.exists(os.path.join(dp, TT.JSON_OUT)) and TT.check_lines("zz-tt-pod", dp) == [],
       "another desk's request (a podcast): its marks are kept, but no table and no TIMES block")
    with open(os.path.join(d, TT.MARKS), "a", encoding="utf-8") as fh:
        fh.write("{half a line\nnot json\n")
    TT.mark("zz-tt-marks", "sound", "start", pdir=d)
    ok(read_marks(d)[-1]["step"] == "sound" and TT.build("zz-tt-marks", d)["steps"], "a broken line in the marks file is skipped")
    old = TT.MARKS_MAX, TT.MARKS_KEEP
    TT.MARKS_MAX, TT.MARKS_KEEP = 2000, 1000
    try:
        for i in range(60):
            TT.mark("zz-tt-marks", "check", "start", pdir=d, what=f"x{i}")
        raw = open(os.path.join(d, TT.MARKS), encoding="utf-8").read()
        ok(len(raw) <= 2300 and raw.splitlines()[0].startswith("{") and json.loads(raw.splitlines()[-1])["what"] == "x59",
           f"a marks file past MARKS_MAX keeps its newest whole lines ({len(raw)} bytes)")
    finally:
        TT.MARKS_MAX, TT.MARKS_KEEP = old
    dx = proj("zz-tt-legacy", {"status": "done"})
    marks(dx, [{"t": T(50), "step": "footage", "ev": "start", "pid": 1}, {"t": T(10), "step": "footage", "ev": "end", "pid": 1},
               {"t": T(9), "step": "replace", "ev": "start", "pid": 1}, {"t": T(5), "step": "replace", "ev": "end", "pid": 1}])
    tx = TT.build("zz-tt-legacy", dx, NOW)
    ok(row(tx, "footage")["state"] == "not run" and row(tx, "replace")["state"] == "not run",
       "a footage / replacement MARK is never read: those steps have their own record (the footage runs' journal) - no second clock "
       "(a footage mark counts only from a Viet Documentary's own command: what 'hookdoc clips' - section 15)")


def page_fixture(slug="zz-tt-page"):
    """an Autopilot video the studio's own pipeline made (the shape of handoffs/2026-11-22-video-time.md's study)"""
    ap = os.path.join(TMP, "autopilot", "runs")
    os.makedirs(ap, exist_ok=True)
    os.makedirs(os.path.join(TMP, "script_lab", "requests"), exist_ok=True)
    stages = {"upload": {"status": "done", "ended": T(250)},
              "transcribe": {"status": "done", "started": T(240), "ended": T(240) + 0.3},
              "plan": {"status": "done", "started": T(240), "ended": T(230)},
              "fetch": {"status": "done", "started": T(229), "ended": T(100), "label": "Find footage"},
              "review": {"status": "done", "started": T(100), "ended": T(100) + 0.1},
              "build": {"status": "done", "started": T(99), "ended": T(90)},
              "render": {"status": "done", "started": T(90), "ended": T(40)},
              "join": {"status": "done", "started": T(40), "ended": T(35)}}
    redo = {"what": "redo of shot(s) 1,2", "started": int(T(138)), "ended": int(T(110)), "how": "done", "active": 1680, "n": 2, "done": 2,
            "proxies": 2, "kinds": {"video": {"n": 2, "s": 1500.0, "empty": 0, "empty_s": 0.0}}}
    d = proj(slug, {"title": "Why yachts", "created": T(251), "status": "done", "stage": "join", "audio": "voice.mp3", "stages": stages,
                    "options": {"autopilot": "run-" + slug, "runner": "autopilot", "voice": "clone:abc", "auto_approve": True}},
             **{"plan.json": shots(40), "fetch_run.json": dict(redo, pid=4002, beat=int(T(110)))})
    json.dump({"id": "run-" + slug, "created": T(320), "stage": "ready", "ready_at": T(20), "slug": slug, "render": "page",
               "script_rid": "rq-" + slug, "kit": {"title": "Why yachts"},
               "log": [[T(320), "script requested (10 min, format x)"], [T(300), "script ready: Why yachts"],
                       [T(299), "voice-over started in My voice"], [T(252), "voice-over ready (My voice)"],
                       [T(251), "render requested in Doc (the studio renders it)"], [T(34), "render done - sound pass next"],
                       [T(33), "sound pass started (try 1)"],
                       [T(20), "sound pass done (sound effects + music bed at -14 LUFS) - ready to download"]]},
              open(os.path.join(ap, f"run-{slug}.json"), "w"))
    json.dump({"id": "rq-" + slug, "created": T(320), "updated": T(302), "status": "done", "result": {"script": "s-" + slug}},
              open(os.path.join(TMP, "script_lab", "requests", f"rq-{slug}.json"), "w"))
    jl(d, TT.TIMES_FILE, [{"what": "fetch", "started": int(T(228)), "ended": int(T(150)), "how": "done", "active": 4680, "n": 40, "done": 40,
                           "proxies": 2, "kinds": {"video": {"n": 28, "s": 6000.0, "empty": 2, "empty_s": 600.0},
                                                   "image": {"n": 10, "s": 200.0, "empty": 0, "empty_s": 0.0}, "odd": {"n": 3, "s": 9.0}}}, redo])
    marks(d, [{"t": T(228), "step": "turn", "ev": "span", "pid": 4001, "since": T(229)},
              {"t": T(225), "step": "films", "ev": "start", "pid": 4001, "inner": True},
              {"t": T(220), "step": "films", "ev": "end", "pid": 4001, "how": "done"},
              {"t": T(149), "step": "check", "ev": "start", "pid": 4000},
              {"t": T(140), "step": "check", "ev": "end", "pid": 4000, "how": "done"}]
          + [tick_(v[w], k, e) for k, v in stages.items() for w, e in (("started", "running"), ("ended", "done")) if w in v])
    return d                                                # (app/jobs.py stage() ticks each stage's start / end: a page video of today)


def section2():
    print("2. A PAGE / AUTOPILOT VIDEO: job.json stages + the Autopilot run + its script request + the footage record + the marks")
    from studio import footage as FP
    d = page_fixture()
    tab = TT.build("zz-tt-page", d, NOW)
    r = {k: row(tab, k) for k in TT.KEYS}
    ok(r["script"]["state"] == "done" and near(r["script"]["secs"], 18 * 60) and r["script"]["src"] == ["script request"],
       f"script: its request's created -> saved (18 min - not when Autopilot noticed it, 20 min) ({r['script']})")
    ok(r["voice"]["state"] == "done" and near(r["voice"]["secs"], 47 * 60) and r["voice"]["src"] == ["Autopilot"],
       "voice-over: the run log's 'voice-over started' -> 'voice-over ready' (47 min)")
    ok(r["transcribe"]["state"] == "skipped", "transcribe: its stage took 0.3 s (the voice-over came with its word times) -> skipped")
    ok(r["plan"]["state"] == "done" and near(r["plan"]["secs"], 600) and r["plan"]["src"] == ["job.json"], "plan: its stage (10 min)")
    ok(near(r["films"]["secs"], 300) and r["films"]["src"] == ["marks"], "the subject films: their own marks inside the fetch (5 min)")
    ok(r["footage"]["src"] == [TT.TIMES_FILE] and near(r["footage"]["secs"], 4680 - 300) and r["footage"]["runs"] == 1
       and "subject films" in (r["footage"].get("note") or ""),
       f"footage: the run's own line in fetch_times.jsonl - its working 78 min without the subject films' 5 ({TT.dur(r['footage']['secs'])})")
    ok(near(r["check"]["secs"], 540) and r["check"]["src"] == ["marks"], "the AI check: the page's marks (9 min)")
    ok(r["replace"]["src"] == [TT.TIMES_FILE] and near(r["replace"]["secs"], 1680) and r["replace"]["runs"] == 1,
       "the replacement: the redo's own run in the record (28 min, one run - fetch_run.json's copy of it is not a second one)")
    ok(r["approval"] is None and r["assembly"] is None, "the auto-approved review (0.1 s): no 'Your approval' row; no assembly line: no row")
    ok(near(r["render"]["secs"], 64 * 60) and r["render"]["src"] == ["job.json"] and not r["render"]["approx"],
       "render: build -> join from job.json (1 h 04 min, exact)")
    ok(near(r["sound"]["secs"], 13 * 60) and r["sound"]["src"] == ["Autopilot"], "sound: the run log's sound pass (13 min)")
    rep = FP.times("zz-tt-page", proj=PT)
    f = tab["footage"]
    ok(rep.get("minutes") == 106.0 and f["report_min"] == rep["minutes"] and f["report_runs"] == 2 and f["agrees"] is True
       and near(f["footage_s"] + f["films_s"] + f["replace_s"], rep["minutes"] * 60, 1)
       and near(r["footage"]["secs"] + r["films"]["secs"] + r["replace"]["secs"], rep["minutes"] * 60, 1),
       f"the table's footage time IS the delivery report's: studio.footage.times says {rep.get('minutes')} min in {rep.get('runs')} runs = "
       f"Footage + Subject films + Replacement ({f})")
    ok(tab["video"] == "done" and near(tab["start"], T(320)) and near(tab["end"], T(20)) and near(tab["wall_s"], 300 * 60),
       "the wall time: the run's start -> ready (5 h 00 min)")
    ok(near(tab["busy_s"] + tab["asleep_s"] + tab["gap_s"], tab["wall_s"], 2) and tab["asleep_s"] < 5,
       f"busy + asleep + gaps = the wall time ({tab['busy_s']} + {tab['asleep_s']} + {tab['gap_s']})")
    g = {(x["after"], x["before"]): x for x in tab["gaps"]}
    ok(near((g.get(("voice", "transcribe")) or {}).get("secs"), 12 * 60) and 55 <= (g.get(("plan", "footage")) or {}).get("waited_turn", 0) <= 61
       and g.get(("replace", "render"), {}).get("stage") == "Find footage",
       "the gaps are named: 12 min between the voice-over and the page's start, the minute waited for the sourcing turn, the page's "
       f"'Find footage' stage after the replacement ({sorted(g)})")
    txt = "\n".join(TT.lines(tab))
    ok("WALL TIME" in txt and "5 h 00 min" in txt and "GAPS - " in txt and "between Voice-over and Transcribe" in txt
       and "~" not in txt.split("WALL TIME")[0] and "before the time table" not in txt and "asleep" not in txt,
       "the text: rows, WALL TIME 5 h 00 min, the GAPS lines; nothing approximate, no sleep claimed")
    ok(f"FOOTAGE SOURCES (the delivery report) counts {FP.dur(rep['minutes'])} in 2 runs" in txt and "DISAGREE" not in txt
       and "Footage 1 h 13 min + the subject films inside its runs 5 min 00 s + the replacement's own runs 28 min 00 s" in txt,
       "the text says it in one line: FOOTAGE SOURCES' 1 h 46 in 2 runs = Footage 1 h 13 + the films 5 min + the replacement 28 min")
    ok(TT.SCRIPT_WAIT in TT._row_words(r["script"]) and "(the PC's sleep inside it is not known)" in TT._row_words(r["script"])
       and "(the PC's sleep inside it is not known)" in TT._row_words(r["voice"]) and "not known" not in TT._row_words(r["plan"]),
       "the script row says its wait for a writer is inside it; the script and the Autopilot voice-over (no awake clock before the "
       "video's folder existed) say the PC's sleep inside them is not known - a page stage does not")
    ok(f.get("kinds") == {"video": {"n": 30, "s": 7500.0, "empty": 2, "empty_s": 600.0}, "image": {"n": 10, "s": 200.0, "empty": 0, "empty_s": 0.0}}
       and "FOOTAGE BY PLANNED KIND" in txt and "clips 30 shots in 2 h 05 min (4 min 10 s a shot; 2 ended empty: 10 min 00 s), photos 10 shots in "
       "3 min 20 s (20 s a shot)" in txt,
       "the runs' own count by planned kind (fetch_times.jsonl \"kinds\", every run added up): what a clip shot and a photo shot cost")
    w = TT.write_table("zz-tt-page", d)
    ok(w and open(os.path.join(d, TT.TXT_OUT), encoding="utf-8").read() == "\n".join(TT.lines(w, written=True)) + "\n"
       and json.load(open(os.path.join(d, TT.JSON_OUT), encoding="utf-8"))["slug"] == "zz-tt-page",
       "write_table: timetable.json + timetable.txt (the same lines, its header with the time it was written)")
    cl = TT.check_lines("zz-tt-page", d)
    ok(cl[0].startswith("TIMES (zz-tt-page") and cl[0].endswith(f"projects/zz-tt-page/{TT.TXT_OUT}):")
       and len(cl) == len(TT.lines(tab, TT.CHECK_GAPS)) and cl[1:3] == TT.lines(tab)[1:3],
       "check_lines: the TIMES block (its header names the file, its rows are the table's)")
    many = dict(tab, gaps=tab["gaps"] + [{"start": T(19) + 100 * i, "end": T(19) + 100 * i + 61 + i, "secs": 61.0 + i, "after": "sound",
                                          "before": None} for i in range(5)])
    short, full = TT.lines(many, TT.CHECK_GAPS), TT.lines(many)
    ok(len(full) - len(short) == len([g for g in many["gaps"] if g["secs"] >= 60]) - TT.CHECK_GAPS > 0
       and f"(the {TT.CHECK_GAPS} longest - projects/zz-tt-page/{TT.TXT_OUT} lists every one)" in "\n".join(short)
       and "12 min 00 s  between Voice-over and Transcribe" in "\n".join(short) and "longest" not in "\n".join(full),
       f"a video with many gaps: app.status check shows its {TT.CHECK_GAPS} longest (in time order), timetable.txt every one")
    d2 = proj("zz-tt-pagefall", {"status": "done", "stage": "join", "options": {"runner": "page"},
                                 "stages": {"fetch": {"status": "done", "started": T(100), "ended": T(40), "label": "Find footage"},
                                            "build": {"status": "done", "started": T(39), "ended": T(30)},
                                            "render": {"status": "done", "started": T(30), "ended": T(12)},
                                            "join": {"status": "done", "started": T(12), "ended": T(10)}}})
    marks(d2, [{"t": T(60), "step": "check", "ev": "start", "pid": 4000}, {"t": T(50), "step": "check", "ev": "end", "pid": 4000},
               {"t": T(11.5), "step": "sound", "ev": "start", "pid": 4005}, {"t": T(10.5), "step": "sound", "ev": "end", "pid": 4005}])
    t2 = TT.build("zz-tt-pagefall", d2, NOW)
    ok(row(t2, "footage")["src"] == ["job.json"] and near(row(t2, "footage")["secs"], 50 * 60)
       and "no finer record" in (row(t2, "footage").get("note") or "") and t2["footage"] is None,
       "a page video with no footage record (an old one): its 'Find footage' stage stands in - without the AI check's own 10 min")
    ok(near(row(t2, "render")["secs"], 28 * 60) and near(row(t2, "sound")["secs"], 60),
       "the page's final mix inside its join stage is the Sound row's minute - never counted in the render too (29 -> 28 min)")


def section3():
    print("3. AN OLDER CONSOLE VIDEO: job.log lines across midnight, progress.json, the console's ledger, a script written before")
    day2 = time.mktime(time.strptime(time.strftime("%Y-%m-%d", time.localtime(NOW - 86400)) + " 02:41:30", "%Y-%m-%d %H:%M:%S"))
    at = lambda hms, day=day2: time.mktime(time.strptime(time.strftime("%Y-%m-%d", time.localtime(day)) + " " + hms, "%Y-%m-%d %H:%M:%S"))  # noqa: E731
    log = "\n".join(["23:50:00  Claude started working on it", "23:51:00  Transcribe voice: WhisperX running", "23:55:00  Transcribe voice: 640 words",
                     "23:56:00  Plan shots: 4 planner agents", "00:10:00  Plan shots: 52 shots", "00:11:00  Find footage: 0/3 films downloaded",
                     "00:15:00  Find footage: 3/3 films downloaded", "00:16:00  Find footage: 1/52 shots - shot 1: clip 1/8",
                     "01:40:00  Find footage: 52 shots, 2 with nothing found", "01:45:00  Footage review: 52 shots on 2 sheets",
                     "02:00:00  Render video: 0/3 parts, 2 at a time", "02:40:00  Finish: clean - 600 s video ready", "02:41:00  All done."]) + "\n"
    led = {"v": 1, "events": [{"step": "review", "do": "split", "at": at("01:44:00")}, {"step": "review", "do": "merge", "at": at("01:52:00")}]}
    d = proj("zz-tt-old", {"status": "done", "stage": "join", "options": {"runner": "claude", "script_id": "s-old"}, "audio": None,
                           "created": at("23:40:00", day2 - 86400)}, **{"job.log": log, "effort.json": led})
    os.utime(os.path.join(d, "job.log"), (day2, day2))
    os.makedirs(os.path.join(TMP, "script_lab", "requests"), exist_ok=True)
    json.dump({"id": "rq-old", "created": at("10:00:00", day2 - 86400), "updated": at("10:25:00", day2 - 86400), "status": "done",
               "result": {"script": "s-old"}}, open(os.path.join(TMP, "script_lab", "requests", "rq-old.json"), "w"))
    tab = TT.build("zz-tt-old", d, NOW)
    r = {k: row(tab, k) for k in TT.KEYS}
    ok(r["transcribe"]["approx"] and near(r["transcribe"]["secs"], 240) and near(r["transcribe"]["start"], at("23:51:00", day2 - 86400)),
       f"transcribe from job.log (~, 4 min): its first line is read as the day BEFORE the file's time ({TT._hms(r['transcribe']['start'])})")
    ok(near(r["plan"]["secs"], 14 * 60) and near(r["plan"]["end"], at("00:10:00")), "plan across midnight: 23:56 -> 00:10 = 14 min")
    ok(near(r["films"]["secs"], 240) and r["films"]["approx"], "the rushes' 'films downloaded' lines are the subject films (4 min)")
    ok(near(r["footage"]["secs"], 84 * 60) and r["footage"]["approx"] and tab["footage"] is None,
       "footage: 00:16 -> 01:40 (1 h 24 min, ~) - no footage record, so no FOOTAGE SOURCES line")
    ok(r["check"]["src"] == ["effort.json"] and not r["check"]["approx"] and near(r["check"]["secs"], 480),
       "the AI check from the console's ledger (review split -> merge, 8 min, exact) - never the job.log line")
    ok(near(r["render"]["secs"], 40 * 60) and r["render"]["approx"], "render: 'Render video' -> 'Finish' lines (40 min)")
    ok(r["script"].get("before") and near(r["script"]["secs"], 25 * 60) and tab["video"] == "done"
       and near(tab["start"], at("23:50:00", day2 - 86400)) and near(tab["end"], at("02:41:00")),
       "a script written the day before (Script Reaper): its row says so, the wall time starts at 'Claude started working on it'")
    txt = "\n".join(TT.lines(tab))
    ok("~" in txt and "~ = approximate" in txt and "before the time table" in txt and "written before this video" in txt
       and "FOOTAGE SOURCES" not in txt,
       "the text marks the approximate times (~) and says the video started before the time table")
    TT.write_table("zz-tt-old", d)
    ok(json.load(open(os.path.join(d, TT.JSON_OUT), encoding="utf-8")).get("script_rid") == "rq-old", "the script request's id is kept in timetable.json")
    t0 = time.mktime(time.strptime(time.strftime("%Y-%m-%d", time.localtime(NOW)) + " 00:00:30", "%Y-%m-%d %H:%M:%S")) - 3600
    pg = {"started": t0, "steps": {"transcribe": {"pct": 100, "at": time.strftime("%H:%M", time.localtime(t0 + 300))},
                                   "plan": {"pct": 100, "at": time.strftime("%H:%M", time.localtime(t0 + 1500))},
                                   "footage": {"pct": 60, "at": time.strftime("%H:%M", time.localtime(t0 + 3000))}}, "current": "footage"}
    d2 = proj("zz-tt-prog", {"status": "running"}, **{"progress.json": pg})
    tab2 = TT.build("zz-tt-prog", d2, t0 + 3300)
    r2 = {k: row(tab2, k) for k in TT.KEYS}
    ok(r2["transcribe"]["approx"] and abs(r2["transcribe"]["secs"] - 300) <= 60 and abs(r2["plan"]["secs"] - 1200) <= 60
       and r2["footage"]["state"] == "not yet" and r2["sound"]["state"] == "not yet",
       "progress.json alone: each step at 100 % from the step before's end to its own last update (~, minutes); a step under 100 %: not yet")


def section4():
    print("4. A VIDEO STILL RUNNING, A STEP SKIPPED, A CRASH MID-STEP")
    me, dead = os.getpid(), dead_pid()
    d = proj("zz-tt-run", {"status": "running", "stage": "fetch"},
             **{"plan.json": shots(30), "fetch_run.json": {"pid": me, "started": int(T(40)), "beat": int(T(0.2)), "what": "fetch",
                                                           "active": 2380, "n": 30, "done": 12, "doing": "12/30 shots"}})
    marks(d, [{"t": T(60), "step": "video", "ev": "start", "pid": 5000},
              {"t": T(59), "step": "voice", "ev": "start", "pid": 5001}, {"t": T(50), "step": "voice", "ev": "end", "pid": 5001, "how": "done"},
              {"t": T(49), "step": "transcribe", "ev": "start", "pid": 5002}, {"t": T(45), "step": "transcribe", "ev": "end", "pid": 5002},
              {"t": T(44), "step": "plan", "ev": "start", "pid": 5003}, {"t": T(44) + 0.5, "step": "plan", "ev": "end", "pid": 5003},
              {"t": T(40), "step": "turn", "ev": "span", "pid": me, "since": T(40) - 0.5},
              {"t": T(40) + 1, "step": "films", "ev": "start", "pid": me, "inner": True},
              {"t": T(40) + 1.4, "step": "films", "ev": "end", "pid": me}])
    tab = TT.build("zz-tt-run", d, NOW)
    r = {k: row(tab, k) for k in TT.KEYS}
    ok(r["footage"]["state"] == "running" and near(r["footage"]["secs"], 2380, 3) and tab["current"] == "footage"
       and r["footage"]["src"] == [TT.RUN_FILE],
       f"a footage run going on (fetch_run.json: its process lives): running, its WORKING time so far ({r['footage']['secs']} s)")
    ok(r["plan"]["state"] == "skipped" and r["films"]["state"] == "skipped" and r["check"]["state"] == "not yet"
       and r["sound"]["state"] == "not yet" and r["script"]["state"] == "not run",
       "a step done in 0.5 s: skipped; the steps after the running one: not yet; before it: not run")
    ok(tab["video"] == "running" and tab["end"] is None and near(tab["wall_s"], 3600, 3),
       "the video's wall time so far: from its start mark to now")
    txt = "\n".join(TT.lines(tab))
    ok("running 39 min" in txt and "so far" in txt and "FOOTAGE SOURCES" not in txt,
       "the text: 'running 39 min', the wall time 'so far' (no FOOTAGE SOURCES line before the run has its line)")
    rl = TT.running_lines(PT, NOW)
    ok(any("zz-tt-run: Footage running 39 min" in x for x in rl) and rl[0].startswith("VIDEOS BEING MADE"),
       f"running_lines: the video, its step and for how long ({[x for x in rl if 'zz-tt-run' in x]})")
    d2 = proj("zz-tt-crash", {"status": "running", "stage": "render"})
    marks(d2, [{"t": T(30), "step": "render", "ev": "start", "pid": dead}])
    tab2 = TT.build("zz-tt-crash", d2, NOW)
    r2 = row(tab2, "render")
    txt2 = "\n".join(TT.lines(tab2))
    ok(r2["state"] == "stopped" and r2["end"] is None and "STOPPED - no end written" in txt2 and "kill" not in txt2,
       "a crash mid-step: an open run whose process is gone - STOPPED, no end written (never 'running')")
    rl2 = TT.running_lines(PT, NOW)
    ok(any("zz-tt-crash: " in x for x in rl2) and not any("zz-tt-crash: Render running" in x for x in rl2),
       "running_lines: a dead render is never 'Render running'")
    d3 = proj("zz-tt-fr", {"status": "running", "stage": "fetch"},
              **{"fetch_run.json": {"pid": dead, "started": int(T(90)), "beat": int(T(70)), "what": "fetch", "active": 1200, "doing": "12/40 shots"}})
    t3 = TT.build("zz-tt-fr", d3, NOW)
    r3 = row(t3, "footage")
    ok(r3["state"] == "stopped" and r3.get("last_sign") == int(T(70)) and near(r3["secs"], 1200) and r3["src"] == [TT.RUN_FILE]
       and "last sign of life" in "\n".join(TT.lines(t3)),
       "a footage run cut off (no end, its process gone): STOPPED, counted up to its last sign of life (20 min)")
    d3b = proj("zz-tt-cut", {"status": "done", "stage": "join"}, **{"plan.json": shots(30)})
    jl(d3b, TT.TIMES_FILE, [{"what": "fetch", "started": int(T(200)), "ended": int(T(170)), "how": "cut off - no end written", "active": 1800, "n": 30},
                            {"what": "fetch", "started": int(T(160)), "ended": int(T(100)), "how": "done", "active": 3600, "n": 30, "done0": 10}])
    t3b = TT.build("zz-tt-cut", d3b, NOW)
    ok(row(t3b, "footage")["state"] == "done" and row(t3b, "footage")["runs"] == 2 and near(row(t3b, "footage")["secs"], 5400)
       and t3b["footage"]["agrees"] is True and t3b["footage"]["report_runs"] == 2,
       "the cut-off run's line (written by the run after it) and the run that carried on: Footage 1 h 30 min (2 runs) - as the report")
    with open(os.path.join(d3b, TT.TIMES_FILE), "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"what": "fetch", "started": int(T(200)), "ended": int(T(170)), "how": "cut off - no end written", "active": 1800,
                             "n": 30}) + "\n")
    r3c = row(TT.build("zz-tt-cut", d3b, NOW), "footage")
    ok(r3c["state"] == "stopped" and near(r3c["end"], T(170)) and "STOPPED (cut off - no end written)" in TT._row_words(r3c),
       "a video whose last footage run was cut off: 30 min 00 s - STOPPED (cut off - no end written)")
    d4 = proj("zz-tt-star", {"status": "error", "stage": "fetch"})
    marks(d4, [{"t": T(20), "step": "check", "ev": "start", "pid": me}, {"t": T(10), "step": "*", "ev": "end", "pid": me, "how": "failed: boom"}])
    r4 = row(TT.build("zz-tt-star", d4, NOW), "check")
    ok(r4["state"] == "failed" and near(r4["secs"], 600) and "boom" in r4.get("how", ""),
       "the page's '*' end (an error in pipeline()) ends the AI check its job left open: FAILED, 10 min")
    d5 = proj("zz-tt-done-open", {"status": "done", "stage": "join"})
    marks(d5, [{"t": T(20), "step": "sound", "ev": "start", "pid": me}])
    ok(row(TT.build("zz-tt-done-open", d5, NOW), "sound")["state"] == "stopped",
       "a finished video with a run from before its end that never wrote one (a long-lived process): stopped, never running")
    marks(d5, [{"t": T(15), "step": "video", "ev": "end", "pid": 7, "how": "done"}, {"t": T(5), "step": "render", "ev": "start", "pid": me}])
    t5 = TT.build("zz-tt-done-open", d5, NOW)
    ok(row(t5, "render")["state"] == "running" and t5["going"] and t5["video"] == "done",
       "a render started AFTER the video was delivered, its process alive: running (the video is worked on again)")
    d6 = proj("zz-tt-hand", {"status": "running", "stage": "plan"})
    marks(d6, [{"t": T(30), "step": "plan", "ev": "start", "pid": dead, "handoff": True, "since": T(31)},
               {"t": T(29), "step": "films", "ev": "start", "pid": 5100}, {"t": T(20), "step": "films", "ev": "end", "pid": 5100}])
    r6 = row(TT.build("zz-tt-hand", d6, NOW), "plan")
    ok(r6["state"] == "running" and near(r6["secs"], 31 * 60, 3) and near(r6["start"], T(31)),
       "a plan handed to the planner agents (split: its process ended, the agents plan; the films download beside it): running, "
       "from the split's own start")
    proj("zz-tt-hand", **{"fetch_run.json": {"pid": me, "started": int(T(10)), "beat": int(T(1)), "what": "fetch", "active": 540}})
    t6 = TT.build("zz-tt-hand", d6, NOW)
    ok(row(t6, "plan")["state"] == "open" and "no end recorded" in TT._row_words(row(t6, "plan")) and row(t6, "footage")["state"] == "running",
       "...once the footage step started with no merge written: the plan is 'started - no end recorded', never running for ever")
    marks(d6, [{"t": T(12), "step": "plan", "ev": "end", "pid": 5200, "how": "done"}])
    ok(near(row(TT.build("zz-tt-hand", d6, NOW), "plan")["secs"], 19 * 60, 3),
       "the merge's end (another process) closes the split: 31 -> 12 min ago = 19 min")


def section5():
    print("5. A PC THAT SLEPT: the footage run's working time, the awake clock of a mark, a gap; a restart claims nothing")
    from studio import footage as FP
    u = 5000.0
    d = proj("zz-tt-sleep", {"status": "done", "stage": "join"}, **{"plan.json": shots(30)})
    jl(d, TT.TIMES_FILE, [{"what": "fetch", "started": int(T(380)), "ended": int(T(140)), "how": "done", "active": 3600, "n": 30, "done": 30,
                           "proxies": 0}])
    marks(d, [{"t": T(400), "step": "video", "ev": "start", "pid": 1, "u": u, "b": BOOT},
              {"t": T(399), "step": "plan", "ev": "start", "pid": 2, "u": u + 60, "b": BOOT},
              {"t": T(390), "step": "plan", "ev": "end", "pid": 2, "u": u + 600, "b": BOOT},
              {"t": T(380), "step": "turn", "ev": "span", "pid": 3, "since": T(380) - 1, "u": u + 1200, "b": BOOT},
              {"t": T(140) + 0.2, "step": "clock", "ev": "tick", "pid": 3, "u": u + 1200 + 3600, "b": BOOT},
              {"t": T(50), "step": "render", "ev": "start", "pid": 4, "u": u + 4800 + 60, "b": BOOT},
              {"t": T(20), "step": "render", "ev": "end", "pid": 4, "u": u + 4860 + 600, "b": BOOT, "how": "done"},
              {"t": T(19), "step": "video", "ev": "end", "pid": 5, "u": u + 5460 + 60, "b": BOOT, "how": "done"}])
    tab = TT.build("zz-tt-sleep", d, NOW)
    r = {k: row(tab, k) for k in TT.KEYS}
    rep = FP.times("zz-tt-sleep", proj=PT)
    ok(near(r["footage"]["secs"], 3600) and near(r["footage"].get("asleep_s"), 180 * 60, 2) and near(r["footage"]["start"], T(380))
       and near(r["footage"]["end"], T(140)),
       f"a footage run of 4 h on the clock with 1 h of work (the PC slept 3 h): Footage 1 h 00 min, the sleep said, never counted "
       f"({r['footage']['secs']} s, asleep {r['footage'].get('asleep_s')})")
    ok(rep.get("minutes") == 60.0 and tab["footage"]["agrees"] is True and near(tab["footage"]["footage_s"], 3600),
       "...the same hour FOOTAGE SOURCES gives (studio.footage.times: 60 min) - never the 4 h between its start and its end")
    ok(near(r["render"]["secs"], 600) and near(r["render"].get("asleep_s"), 1200),
       f"a render of 30 min on the clock whose marks' awake clock moved 10 min: Render 10 min, 20 min asleep ({r['render']})")
    ok(near(r["plan"]["secs"], 540) and not r["plan"].get("asleep_s"), "a step the PC was awake for: its whole 9 min, no sleep said")
    g = {(x["after"], x["before"]): x for x in tab["gaps"]}
    ok(near(g[("footage", "render")]["secs"], 90 * 60, 2) and near(g[("footage", "render")].get("asleep_s"), 89 * 60, 2)
       and not g[("plan", "footage")].get("asleep_s"),
       "the gap after the footage (90 min): the tick at the run's end and the render's start say the PC slept 89 min of it; the "
       "10-minute gap before the footage was no sleep")
    ok(near(tab["wall_s"], 381 * 60) and near(tab["busy_s"], (9 + 60 + 10) * 60, 3) and near(tab["asleep_s"], 200 * 60, 3)
       and near(tab["busy_s"] + tab["asleep_s"] + tab["gap_s"], tab["wall_s"], 2),
       f"wall 6 h 21 = steps busy 1 h 19 + the PC asleep inside a step 3 h 20 + gaps 1 h 42 ({tab['busy_s']}, {tab['asleep_s']}, {tab['gap_s']})")
    txt = "\n".join(TT.lines(tab))
    ok("1 h 00 min (+ 3 h 00 min the PC was asleep inside it: not counted)" in txt and "the PC asleep inside a step 3 h 20 min" in txt
       and "the PC was asleep for 1 h 29 min of it" in txt and "counts 1 h 00 - the same record" in txt,
       "the text says each of them: the row, the WALL TIME line, the gap, FOOTAGE SOURCES' 1 h 00")
    d2 = proj("zz-tt-restart", {"status": "done", "stage": "join"})
    marks(d2, [{"t": T(100), "step": "render", "ev": "start", "pid": 4, "u": 900000.0, "b": BOOT},
               {"t": T(40), "step": "render", "ev": "end", "pid": 9, "u": 120.0, "b": int(T(42))},
               {"t": T(30), "step": "sound", "ev": "start", "pid": 4, "u": 700.0, "b": int(T(42))},
               {"t": T(20), "step": "sound", "ev": "end", "pid": 4, "u": 1300.0 + 4000, "b": int(T(42))},
               {"t": T(18), "step": "transcribe", "ev": "start", "pid": 4}, {"t": T(10), "step": "transcribe", "ev": "end", "pid": 4}])
    t2 = TT.build("zz-tt-restart", d2, NOW)
    ok(near(row(t2, "render")["secs"], 3600) and not row(t2, "render").get("asleep_s"),
       "the PC restarted between a step's start and its end (another start of the PC): no sleep is claimed - its time on the clock")
    ok(near(row(t2, "sound")["secs"], 600) and not row(t2, "sound").get("asleep_s") and near(row(t2, "transcribe")["secs"], 480),
       "an awake clock that ran FASTER than the wall clock, a mark without the clock: no sleep claimed either")
    ok(TT._slept((T(10), 100.0, BOOT), (T(5), 400.0, BOOT)) == 0.0 and TT._slept((T(10), 100.0, BOOT), (T(5), 100.0 + 2.0, BOOT)) > 290
       and TT._slept((T(10), None, BOOT), (T(5), 400.0, BOOT)) is None and TT._slept((T(10), 100.0, BOOT), (T(5), 400.0, BOOT + 5000)) is None,
       "_slept: awake all along = 0, 5 minutes with a 2-second awake clock = asleep, no clock / another start of the PC = not known")
    d3 = proj("zz-tt-stage", {"status": "done", "stage": "join", "options": {"runner": "page"},
                              "stages": {"plan": {"status": "done", "started": T(200), "ended": T(80)}}},
              **{"effort.json": {"events": [{"step": "review", "do": "split", "at": T(70)}, {"step": "review", "do": "merge", "at": T(10)}]}})
    marks(d3, [{"t": T(200) + 0.01, "step": "clock", "ev": "tick", "pid": 1, "u": 100.0, "b": BOOT},
               {"t": T(80) + 0.01, "step": "clock", "ev": "tick", "pid": 1, "u": 100.0 + 1200, "b": BOOT},
               {"t": T(70) + 0.02, "step": "clock", "ev": "tick", "pid": 1, "u": 1300.0 + 600, "b": BOOT},
               {"t": T(10) + 0.02, "step": "clock", "ev": "tick", "pid": 1, "u": 1900.0 + 900, "b": BOOT}])
    t3 = TT.build("zz-tt-stage", d3, NOW)
    ok(near(row(t3, "plan")["secs"], 1200, 2) and near(row(t3, "plan").get("asleep_s"), 6000, 2)
       and near(row(t3, "check")["secs"], 900, 2) and near(row(t3, "check").get("asleep_s"), 2700, 2),
       "a page stage and a ledger step read the ticks written beside their start and end: Plan 20 min of 2 h, AI check 15 min of 1 h")


def section6():
    print("6. THE EDITOR WINDOW: its Render button's run (editor_render.json), the member's approval (job.json \"editor\")")
    dead = dead_pid()

    def fixture(slug, er, mk=True, end=True):
        d = proj(slug, {"status": "done" if end else "running", "stage": "join", "editor": {"approved_at": T(31)}},
                 **{"plan.json": shots(20), "editor_render.json": er})
        jl(d, TT.TIMES_FILE, [{"what": "fetch", "started": int(T(110)), "ended": int(T(70)), "how": "done", "active": 2400, "n": 20, "done": 20}])
        rows = [{"t": T(120), "step": "video", "ev": "start", "pid": 1}]
        if mk:
            rows += [{"t": T(30) + 2, "step": "render", "ev": "start", "pid": dead}]
        marks(d, rows)
        return d
    d = fixture("zz-tt-ed", {"at": round(T(30), 1), "pid": dead, "step": "done", "error": "", "note": "", "qc": "", "sound": "auto",
                             "video": "zz-tt-ed/out/zz-tt-ed_sd.mp4", "ended": round(T(5), 1)})
    marks(d, [{"t": T(12), "step": "render", "ev": "end", "pid": dead, "how": "done"},
              {"t": T(12) + 1, "step": "sound", "ev": "start", "pid": dead + 1}, {"t": T(7), "step": "sound", "ev": "end", "pid": dead + 1, "how": "done"},
              {"t": T(5), "step": "video", "ev": "end", "pid": 6, "how": "done"}])
    tab = TT.build("zz-tt-ed", d, NOW)
    txt = "\n".join(TT.lines(tab))
    g = {(x["after"], x["before"]): x for x in tab["gaps"]}
    ok("rendered from the Editor window" in tab["flow"] and tab["editor"]["run"]["step"] == "done" and near(tab["editor"]["approved"], T(31)),
       f"the flow says it: {tab['flow']}")
    ok(near(row(tab, "render")["secs"], 18 * 60 - 2, 2) and row(tab, "render")["src"] == ["marks"] and near(row(tab, "sound")["secs"], 5 * 60 - 1, 2)
       and row(tab, "sound").get("note") == "the automatic sound pass",
       "its render and its sound are the steps' own marks (18 min, 5 min) - the run's file adds which sound it was")
    ok(near(g[("footage", "render")].get("render_pressed"), T(30), 1) and "Render pressed in the Editor window at" in txt,
       "the 40-minute gap before the render is the member's: 'Render pressed in the Editor window at HH:MM:SS'")
    ok("EDITOR RENDER started" in txt and "finished" in txt and "its render, its sound and its delivery in 25 min 00 s" in txt,
       "the EDITOR RENDER line: the press -> its end, 25 min")
    d2 = fixture("zz-tt-ed2", {"at": round(T(30), 1), "pid": dead, "step": "stopped", "error": "render", "ended": round(T(25), 1), "sound": ""}, end=False)
    marks(d2, [{"t": T(25), "step": "render", "ev": "end", "pid": dead, "how": "stopped (render.log says why)"}])
    t2 = TT.build("zz-tt-ed2", d2, NOW)
    ok(row(t2, "render")["state"] == "stopped" and "STOPPED (render)" in "\n".join(TT.lines(t2))
       and "editor_render.log says why" in "\n".join(TT.lines(t2)),
       "a run that stopped at the render: the row says STOPPED, the EDITOR RENDER line its code (render) and its log")
    d3 = fixture("zz-tt-ed3", {"at": round(T(30), 1), "pid": dead, "step": "render", "error": "", "ended": None, "sound": ""}, end=False)
    t3 = TT.build("zz-tt-ed3", d3, NOW)
    ok(row(t3, "render")["state"] == "stopped" and t3["editor"]["run"]["error"] == "cut_off" and not t3["editor"]["run"]["on"]
       and "STOPPED (cut_off)" in "\n".join(TT.lines(t3)),
       "a run whose process is gone with no end written (a restart): cut off - never 'running'")
    d4 = fixture("zz-tt-ed4", {"at": round(T(30), 1), "pid": dead, "step": "done", "error": "", "sound": "designed", "ended": round(T(5), 1)}, mk=False)
    t4 = TT.build("zz-tt-ed4", d4, NOW)
    ok(row(t4, "render")["src"] == [TT.EDITOR_RUN] and near(row(t4, "render")["secs"], 25 * 60, 2)
       and "its sound and its delivery" in (row(t4, "render").get("note") or "") and row(t4, "sound")["state"] == "not run",
       "a render that left no marks (YTA_TIMETABLE=0 then): the run's own file stands in - 25 min with its sound and its delivery")
    d5 = proj("zz-tt-ed5", {"status": "running", "stage": "fetch", "editor": {"approved_at": T(3)}}, **{"plan.json": shots(20)})
    jl(d5, TT.TIMES_FILE, [{"what": "fetch", "started": int(T(50)), "ended": int(T(20)), "how": "done", "active": 1800, "n": 20, "done": 20}])
    marks(d5, [{"t": T(60), "step": "video", "ev": "start", "pid": 1}])
    t5 = TT.build("zz-tt-ed5", d5, NOW)
    ok(near(t5["gaps"][-1].get("approved"), T(3), 1) and "the timeline approved in the Editor window at" in "\n".join(TT.lines(t5))
       and "rendered from the Editor window" not in t5["flow"],
       "the member approved the timeline (no render yet): the gap after the footage says when")


def section7():
    print("7. THE AGENT STEPS' LEDGER (effort.json) as studio.effort.totals pairs it; the brain's effort; the assembly line")
    from studio import effort as EF
    A, B, C, D = T(200), T(180), T(160), T(150)
    ev = [{"step": "review", "do": "split", "at": T(230), "agents": 2}, {"step": "review", "do": "not_done", "at": T(215)},
          {"step": "review", "do": "split", "at": A, "agents": 2}, {"step": "review", "do": "merge", "at": A + 480, "misses": 6},
          {"step": "redo", "do": "start", "at": B, "shots": 6}, {"step": "redo", "do": "done", "at": B + 900, "new": 5},
          {"step": "look2", "do": "split", "at": B + 960, "agents": 1}, {"step": "look2", "do": "merge", "at": B + 1140},
          {"step": "cards", "do": "prompt", "at": C, "agents": 1}, {"step": "cards", "do": "apply", "at": C + 240},
          {"step": "sound", "do": "brief", "at": D, "agents": 1}, {"step": "gaps", "do": "gaps", "at": D + 660, "agents": 1},
          {"step": "gaps", "do": "apply", "at": D + 960}]
    d = proj("zz-tt-led", {"status": "done", "stage": "join"},
             **{"plan.json": shots(40), "effort.json": {"v": 1, "effort": "fast", "events": ev, "brain": {"effort": {
                 "effort": "fast", "why": "its first fetch worked 1 h 40 - 2.1 x the estimate", "at": round(T(205), 1), "basis": "1|x|done|-"}}}})
    jl(d, TT.TIMES_FILE, [{"what": "fetch", "started": int(T(320)), "ended": int(T(220)), "how": "done", "active": 6000, "n": 40, "done": 40},
                          {"what": "redo of shot(s) 1,2,3,4,5,6", "started": int(B) + 30, "ended": int(B) + 870, "how": "done", "active": 840,
                           "n": 6, "done": 6}])
    tab = TT.build("zz-tt-led", d, NOW)
    tot = EF.totals("zz-tt-led", d)["steps"]
    r = {k: row(tab, k) for k in TT.KEYS}
    ok(near(r["check"]["secs"], (tot["review"]["minutes"] + tot["look2"]["minutes"]) * 60, 4) and near(r["check"]["secs"], 480 + 180, 2)
       and r["check"]["runs"] == 2 and r["check"]["src"] == ["effort.json"],
       f"the AI check = the ledger's review + 2nd look, minute for minute (a split started again replaces the open one: {tot['review']['minutes']} "
       f"+ {tot['look2']['minutes']} min)")
    ok(near(r["replace"]["secs"], 900 + 240, 2) and near(r["replace"]["secs"], (tot["redo"]["minutes"] + tot["cards"]["minutes"]) * 60, 4)
       and r["replace"]["src"] == ["effort.json", TT.TIMES_FILE] and r["replace"]["runs"] == 2,
       "the replacement = review redo (its own fetch run is inside it: counted once) + the cards: 15 + 4 min")
    ok(near(r["sound"]["secs"], 960, 2) and near(r["sound"]["secs"], (tot["sound"]["minutes"] + tot["gaps"]["minutes"]) * 60, 4),
       "the sound: one designer has no merge - its span ends where the gap step starts, then gaps -> apply (16 min, as the ledger)")
    f = tab["footage"]
    ok(f["agrees"] is True and near(f["footage_s"], 6000) and near(f["replace_s"], 840) and near(f["report_min"], 114.0, 0.05),
       "FOOTAGE SOURCES still adds up from the record's own runs (100 + 14 min) - the review's side of the replacement is not footage time")
    txt = "\n".join(TT.lines(tab))
    ok(tab["effort"] == {"effort": "fast", "by": "brain", "why": "its first fetch worked 1 h 40 - 2.1 x the estimate", "at": round(T(205), 1)}
       and "EFFORT Faster (a lighter review) - by itself since" in txt and "2.1 x the estimate" in txt,
       "the brain's decision (effort.json \"brain\") is said with its why: EFFORT Faster - by itself since ...")
    d2 = proj("zz-tt-led2", {"status": "running", "stage": "review", "options": {"runner": "claude", "effort": "fast"}},
              **{"effort.json": {"v": 1, "effort": "fast", "events": [{"step": "review", "do": "split", "at": T(12), "agents": 2}]}})
    t2 = TT.build("zz-tt-led2", d2, NOW)
    ok(row(t2, "check")["state"] == "running" and near(row(t2, "check")["secs"], 720, 3) and t2["effort"] == {"effort": "fast", "by": "member"}
       and "the member's choice" in "\n".join(TT.lines(t2)),
       "a review whose agents are at work (split, no merge yet, the video being made): AI check running 12 min; Faster by the member")
    marks(d2, [{"t": T(4), "step": "render", "ev": "start", "pid": dead_pid()}, {"t": T(1), "step": "render", "ev": "end", "pid": 3}])
    r2 = row(TT.build("zz-tt-led2", d2, NOW), "check")
    ok(r2["state"] == "open" and r2["secs"] == 0 and "no end recorded" in TT._row_words(r2),
       "...and once the render started with no merge written: 'started - no end recorded' (never running for ever, never a guess)")
    d3 = proj("zz-tt-redo", {"status": "running", "stage": "fetch", "options": {"runner": "page"}},
              **{"effort.json": {"v": 1, "events": [{"step": "redo", "do": "start", "at": T(30), "shots": 3}]}})
    jl(d3, TT.TIMES_FILE, [{"what": "redo of shot(s) 4,5,6", "started": int(T(30)) + 3, "ended": int(T(22)), "how": "done", "active": 477, "n": 3}])
    r3 = row(TT.build("zz-tt-redo", d3, NOW), "replace")
    ok(r3["state"] == "done" and near(r3["secs"], 477, 2) and r3["src"] == [TT.TIMES_FILE],
       "the page's `review redo --plan-only` (a ledger start that never gets its end) + the redo's fetch: the fetch's run is the "
       "replacement - the open start is dropped, never 'running'")
    S = T(100)
    d4 = proj("zz-tt-line", {"status": "done", "stage": "join"},
              **{"plan.json": shots(30), "effort.json": {"v": 1, "events": [
                  {"step": "assembly", "do": "start", "at": S, "shots": 30, "parts": 3},
                  {"step": "review", "do": "split", "at": S + 600, "part": "p1", "agents": 1}, {"step": "review", "do": "merge", "at": S + 900, "part": "p1"},
                  {"step": "review", "do": "split", "at": S + 700, "part": "p2", "agents": 1}, {"step": "review", "do": "merge", "at": S + 1300, "part": "p2"},
                  {"step": "assembly", "do": "done", "at": S + 3000, "line_minutes": 50.0}]}})
    jl(d4, TT.TIMES_FILE, [{"what": "fetch", "started": int(S) + 5, "ended": int(S) + 1805, "how": "done", "active": 1800, "n": 30, "done": 30}])
    t4 = TT.build("zz-tt-line", d4, NOW)
    ok(row(t4, "assembly") and near(row(t4, "assembly")["secs"], 3000, 2) and row(t4, "render")["state"] == "inside"
       and "inside the assembly line" in "\n".join(TT.lines(t4)) and near(row(t4, "check")["secs"], 700, 2)
       and near(t4["busy_s"], 3000, 3),
       "the assembly line (its ledger span): its own row of 50 min, the parts' reviews overlap as they ran (p1 + p2 = 11 min 40 on "
       "the clock), Render is 'inside the assembly line' - never 'not run'; busy = the line's 50 min, counted once")
    txt4 = "\n".join(TT.lines(t4))
    ok("steps ran at the same time for" in txt4, "...and the WALL TIME line says the steps ran at the same time")


def section8_hooks():
    print("8. THE HOOKS: fetch, the page pipeline, render_parts, sounddesign, plan_agents, voices, effort, autopilot, app.status")
    cwd0 = os.getcwd()
    root = os.path.join(TMP, "fetchroot")
    os.makedirs(os.path.join(root, "projects"), exist_ok=True)
    df = proj("zz-tt-f", {"status": "running"}, base=os.path.join(root, "projects"))
    import studio
    from studio import fetch as F
    stub = types.SimpleNamespace(fetch_round=lambda *a, **k: None, plan_round=lambda *a, **k: None, round_done=lambda *a, **k: None)
    saved = {k: sys.modules.get(k) for k in ("studio.smartlib", "studio.communitylib")}
    saved_attr = {k: getattr(studio, k, None) for k in ("smartlib", "communitylib")}
    f_saved = F.subject_films, F._fetch_once, F._copies_done
    try:
        for k in ("smartlib", "communitylib"):
            sys.modules["studio." + k] = stub
            setattr(studio, k, stub)
        os.chdir(root)
        F.subject_films = lambda slug, say=None: time.sleep(0.05)
        F._fetch_once = lambda slug, redo=None, retry=False: time.sleep(0.05) or {}
        F._copies_done = lambda: None
        with contextlib.redirect_stdout(io.StringIO()):
            F.fetch("zz-tt-f")
        ms = steps_of(df, clock=True)
        ok(ms == [("turn", "span"), ("films", "start"), ("films", "end"), ("clock", "tick")],
           f"studio.fetch writes only what its journal does not keep: its turn, the subject films inside it, a tick at its end ({ms})")
        raw = read_marks(df)
        ok(raw[1].get("inner") is True and raw[0]["since"] <= raw[0]["t"] and not any(m["step"] in ("footage", "replace") for m in raw),
           "the films are marked inner, the turn carries when the wait began - and NO footage / replacement mark (no second clock)")
        rows = [json.loads(x) for x in open(os.path.join(df, TT.TIMES_FILE), encoding="utf-8")]
        ok(len(rows) == 1 and rows[0]["what"] == "fetch" and rows[0]["how"] == "done" and os.path.isfile(os.path.join(df, TT.JSON_OUT)),
           "the run's own line is the journal's (fetch_times.jsonl), and the table is written as the run ends")
        tf = json.load(open(os.path.join(df, TT.JSON_OUT), encoding="utf-8"))
        ok(row(tf, "footage")["src"] == [TT.TIMES_FILE] and row(tf, "footage")["state"] in ("done", "skipped") and row(tf, "films")["runs"] == 1,
           f"...and that table already holds the run that just ended (Footage from {row(tf, 'footage')['src']})")
        with contextlib.redirect_stdout(io.StringIO()):
            F.fetch("zz-tt-f", redo=[3, 7])
        rows = [json.loads(x) for x in open(os.path.join(df, TT.TIMES_FILE), encoding="utf-8")]
        ok(len(rows) == 2 and rows[1]["what"] == "redo of shot(s) 3,7" and row(TT.build("zz-tt-f", df), "replace")["src"] == [TT.TIMES_FILE],
           "a redo's fetch is the replacement step - read from its own line (its name says it is a redo)")

        def boom(slug, redo=None, retry=False):
            raise RuntimeError("YouTube said no")
        F._fetch_once = boom
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                F.fetch("zz-tt-f")
        except RuntimeError:
            pass
        tf = TT.build("zz-tt-f", df)
        ok(row(tf, "footage")["state"] == "failed" and "YouTube said no" in row(tf, "footage").get("how", "") and row(tf, "footage")["runs"] >= 1
           and steps_of(df, clock=True)[-1] == ("clock", "tick"),
           f"a fetch that fails: the journal's own end says why, the table reads it (FAILED: {row(tf, 'footage').get('how', '')[:50]}), "
           "the error goes on")
    finally:
        os.chdir(cwd0)
        F.subject_films, F._fetch_once, F._copies_done = f_saved
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
        for k, v in saved_attr.items():
            if v is None:
                with contextlib.suppress(AttributeError):
                    delattr(studio, k)
            else:
                setattr(studio, k, v)
    from app import jobs as J
    proj0 = J.PROJ
    jsaved = {k: getattr(J, k) for k in ("s_voice", "no_footage", "n_shots", "rotate_queries", "s_fetch", "_gemini_qc", "empty_searches")}
    from studio import headless as H
    h0 = H.available
    try:
        J.PROJ = PT
        dj = proj("zz-tt-jobs", {"status": "running", "stage": "upload", "stages": {k: {"label": v, "status": "pending", "pct": 0, "detail": ""}
                                                                                  for k, v in TT.LABELS.items()}})
        j = json.load(open(os.path.join(dj, "job.json"), encoding="utf-8"))
        J.stage(j, "plan", status="running", pct=0)
        J.stage(j, "plan", pct=40, detail="half")
        J.stage(j, "plan", status="running", detail="still")
        ok(steps_of(dj, clock=True) == [("clock", "tick")] and not os.path.exists(os.path.join(dj, TT.JSON_OUT)),
           "app.jobs.stage: a stage that STARTS gets one tick of the awake clock (its own started / ended stay the record); its "
           "progress updates write nothing")
        J.stage(j, "plan", status="done", pct=100)
        tj = json.load(open(os.path.join(dj, TT.JSON_OUT), encoding="utf-8"))
        ok(len(steps_of(dj, clock=True)) == 2 and row(tj, "plan")["src"] == ["job.json"],
           "...and a stage that ENDS: a tick + the table written (Plan from job.json's stage)")
        H.available = lambda: False
        J._gemini_qc = lambda jj, only=None: {"3": "a talking head", "5": "loose"}
        J.no_footage = lambda jj: [8]
        J.n_shots = lambda jj: 10
        J.rotate_queries = lambda *a, **k: None
        J.empty_searches = lambda *a, **k: None
        calls = []
        J.s_fetch = lambda jj, redo=None, **k: calls.append(redo)
        n0 = len(read_marks(dj))
        J.auto_qc(j)
        steps = [(x["step"], x["ev"]) for x in read_marks(dj)[n0:] if x["step"] != "clock"]
        ok(steps == [("check", "start"), ("check", "end")] and calls == [[3, 5, 8]],
           f"app.jobs.auto_qc: the AI check's start / end - and no mark for the replacement (its redo fetch keeps its own record) ({steps})")
        J.no_footage = lambda jj: [4]
        n0 = len(read_marks(dj))
        J.redo_empty(j)
        ok(not [x for x in read_marks(dj)[n0:] if x["step"] != "clock"], "the AI check off (redo_empty): nothing marked - the redo's fetch is the record")

        def qc_boom(jj, only=None):
            raise RuntimeError("no Gemini key")
        J._gemini_qc = qc_boom
        try:
            J.auto_qc(j)
        except RuntimeError as e:
            J._tt(j, "*", "end", how=f"failed: {str(e)[:140]}")          # (what pipeline() does when a stage raises)
        rc = row(TT.build("zz-tt-jobs", dj), "check")
        ok(rc["state"] == "failed" and "no Gemini key" in rc.get("how", "") and rc["runs"] >= 1,
           "an AI check that raises: pipeline()'s '*' end closes it as FAILED with the error's words")
        ok(not hasattr(J, "_s_voice") and J.s_voice.__doc__ and J.s_voice.__doc__.startswith("Script -> voice-over"),
           "app.jobs.s_voice is main's own again (the page's voice-over is its 'upload' stage - no second clock around it)")
    finally:
        J.PROJ = proj0
        for k, v in jsaved.items():
            setattr(J, k, v)
        H.available = h0
    from studio import voices as V
    v_saved = V.release_engine
    try:
        J.PROJ = PT
        dv = proj("zz-tt-voice", {"status": "running", "stage": "upload", "options": {"runner": "claude", "voice": "en-US-AndrewNeural"},
                                  "stages": {k: {"label": v, "status": "pending", "pct": 0, "detail": ""} for k, v in TT.LABELS.items()}})
        V.release_engine = lambda: None
        J.s_voice = lambda jj: jj.update(audio="voice.mp3", audio_seconds=61.0, voice_engine="stub")
        with contextlib.redirect_stdout(io.StringIO()):
            V.voiceover("zz-tt-voice")
        ok(steps_of(dv) == [("voice", "start"), ("voice", "end")] and read_marks(dv)[-1]["how"] == "done"
           and row(TT.build("zz-tt-voice", dv), "voice")["src"] == ["marks"],
           "studio.voices voiceover (the console's voice-over keeps no record of its own): its start / end")
    finally:
        J.PROJ = proj0
        J.s_voice = jsaved["s_voice"]
        V.release_engine = v_saved
    from studio import render_parts as RP
    rp_saved = RP._run, RP.other_render, RP.fast_export_running
    try:
        dr = proj("zz-tt-rp", {"status": "running"}, base=REAL)
        RP.other_render = lambda s: None
        RP.fast_export_running = lambda s: False
        RP._run = lambda slug, *a, **k: RP.run(slug, only=[2], doctor=False) if not a or a[-1] else True   # (the doctor: a render inside)
        RP.run("zz-tt-rp")
        ms = read_marks(dr)
        ok([(x["step"], x["ev"]) for x in ms] == [("render", "start"), ("render", "end")] and ms[-1]["how"] == "done",
           f"studio.render_parts.run: one start / end - the render doctor's render inside it adds no row ({[(x['step'], x['ev']) for x in ms]})")
        RP._run = lambda slug, *a, **k: False
        RP.run("zz-tt-rp")
        ok(read_marks(dr)[-1]["how"].startswith("stopped"), "a render that STOPPED (run False): its end says stopped")
    finally:
        RP._run, RP.other_render, RP.fast_export_running = rp_saved
    from studio import sounddesign as SD
    sd_saved = SD.auto, SD.brief
    try:
        ds = proj("zz-tt-sd", {"status": "running"}, base=REAL)
        SD.auto = lambda *a, **k: None
        SD.main(["auto", "zz-tt-sd", "zz-tt-sd/out/v.mp4", "--no-apply"])
        ok(steps_of(ds) == [("sound", "start"), ("sound", "end")], "studio.sounddesign auto: the sound pass's start / end")
        SD.brief = lambda *a, **k: None
        SD.main(["brief", "zz-tt-sd"])
        led = json.load(open(os.path.join(ds, "effort.json"), encoding="utf-8"))["events"]
        ok(steps_of(ds)[-2:] == [("sound", "start"), ("sound", "end")] and steps_of(ds, clock=True)[-1] == ("clock", "tick")
           and led[-1]["step"] == "sound" and led[-1]["do"] == "brief",
           "studio.sounddesign brief: the command's own start / end, then the ledger's event (the designers' time) with its tick")
        ts = TT.build("zz-tt-sd", ds)
        ok(row(ts, "sound")["state"] == "running" and row(ts, "sound")["src"] == ["effort.json", "marks"],
           "...the Sound row: running while the designers work (the ledger's brief has no merge yet)")
    finally:
        SD.auto, SD.brief = sd_saved
    from studio import plan_agents as PA
    pa_saved = PA.split, PA.merge
    cwd0 = os.getcwd()
    try:
        os.chdir(TMP)
        dpa = proj("zz-tt-pa", {"status": "running"}, base=PT)
        PA.split = lambda *a, **k: time.sleep(0.2)
        PA.merge = lambda slug: True
        PA.main(["split", "zz-tt-pa", "--subject", "yachts"])
        try:
            PA.main(["merge", "zz-tt-pa"])
        except SystemExit:
            pass
        ms = read_marks(dpa)
        ok([(x["step"], x["ev"]) for x in ms] == [("plan", "start"), ("plan", "end")] and ms[0].get("handoff") is True
           and ms[0]["since"] <= ms[0]["t"] - 0.15, "studio.plan_agents: split = the plan's start (from the split's own start, the "
                                                    "agents go on - handoff), merge = its end")
    finally:
        os.chdir(cwd0)
        PA.split, PA.merge = pa_saved
    from studio import effort as EF
    de = proj("zz-tt-eff", {"status": "running", "stage": "review"})
    EF.ledger("zz-tt-eff", "review", de, do="split", agents=2, shots=40)
    ok(steps_of(de, clock=True) == [("clock", "tick")] and not os.path.exists(os.path.join(de, TT.JSON_OUT))
       and len(json.load(open(os.path.join(de, "effort.json"), encoding="utf-8"))["events"]) == 1,
       "studio.effort.ledger: an agent step's event gets a tick of the awake clock beside it (the event itself is the record)")
    EF.ledger("zz-tt-eff", "review", de, do="merge", misses=3)
    te = json.load(open(os.path.join(de, TT.JSON_OUT), encoding="utf-8")) if os.path.exists(os.path.join(de, TT.JSON_OUT)) else {"steps": []}
    ok(row(te, "check") and row(te, "check")["src"] == ["effort.json"] and row(te, "check")["state"] in ("done", "skipped"),
       "...and its end event writes the table again (the AI check ended: merge)")
    from studio import autopilot as AP
    ap_saved = AP.PROJ
    try:
        AP.PROJ = PT
        da = page_fixture("zz-tt-ap")
        rp = os.path.join(TMP, "autopilot", "runs", "run-zz-tt-ap.json")
        r = json.load(open(rp, encoding="utf-8"))
        r.update(stage="sound", updated=1.0)
        r.pop("ready_at", None)
        json.dump(r, open(rp, "w", encoding="utf-8"))
        ok(TT.build("zz-tt-ap", da)["video"] == "running", "(an Autopilot run at its sound pass: the video is still being made)")
        AP._ready_now(r)
        AP.run_put(r)
        ta = json.load(open(os.path.join(da, TT.JSON_OUT), encoding="utf-8")) if os.path.exists(os.path.join(da, TT.JSON_OUT)) else {}
        ok(ta.get("video") == "done" and ta.get("end") and "run-zz-tt-ap" not in AP._TT_DUE,
           "studio.autopilot: the run made ready and saved - its video's table is written with the whole run (script -> ready)")
    finally:
        AP.PROJ = ap_saved
    from app import status as S
    s_proj = S.PROJ
    try:
        S.PROJ = PT
        page_fixture("zz-tt-st")
        snap = {f: os.path.getmtime(os.path.join(PT, "zz-tt-st", f)) for f in os.listdir(os.path.join(PT, "zz-tt-st"))}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            S.main(["check", "zz-tt-st"])
        out = buf.getvalue()
        last = out.strip().splitlines()[-1]
        ok(0 <= out.find("TIMES (zz-tt-st") < out.find("WALL TIME") < out.find("FOOTAGE SOURCES (") < out.rfind("VERDICT:")
           and last.startswith("VERDICT:") and out.count("VERDICT:") == 1 and "WALL TIME" not in out.split("VERDICT:")[-1],
           f"app.status check <slug>: the TIMES block above the VERDICT - the VERDICT stays the last line ({last[:60]})")
        ok(S.check("zz-tt-st")[-1].startswith("VERDICT:"), "...check()'s own last line stays the VERDICT (the render watch reads it)")
        after = {f: os.path.getmtime(os.path.join(PT, "zz-tt-st", f)) for f in os.listdir(os.path.join(PT, "zz-tt-st"))}
        ok(after == snap, "app.status check writes nothing (read only)")
        proj("zz-tt-live", {"status": "running", "stage": "plan"})
        marks(os.path.join(PT, "zz-tt-live"), [{"t": T(7), "step": "video", "ev": "start", "pid": 1},
                                               {"t": T(6), "step": "plan", "ev": "start", "pid": os.getpid()}])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            S.main(["check"])
        out = buf.getvalue()
        ok(out.startswith("VIDEOS BEING MADE") and "zz-tt-live: Plan running 6 min" in out and "zz-tt-st:" not in out,
           "app.status check (no slug): every video being made right now (a finished one is not listed)")
        proj("zz-tt-st2", {"status": "running", "stage": "plan"})
        with contextlib.redirect_stdout(io.StringIO()):
            S.main(["error", "zz-tt-st2", "the", "plan", "failed"])
        m = read_marks(os.path.join(PT, "zz-tt-st2"))
        ok(m and m[-1]["step"] == "video" and m[-1]["ev"] == "end" and m[-1]["how"] == "failed: the plan failed"
           and os.path.isfile(os.path.join(PT, "zz-tt-st2", TT.TXT_OUT)),
           "app.status error: the video's end (failed: <why>) and its table written")
        S._tt_mark("zz-tt-st2", "start")
        ok(read_marks(os.path.join(PT, "zz-tt-st2"))[-1]["ev"] == "start", "app.status start's mark: the video's start")
    finally:
        S.PROJ = s_proj
    # -- studio.hookdoc (a Viet Documentary - its own commands keep no record): clips = the footage, build / render = the render, each
    #    a span saying what ran - a real child process (its __main__ block); a build with no edit.json FAILS and says so, its error goes on
    dh = proj("zz-tt-hd8", {"status": "running", "stage": "upload", "options": {"runner": "claude", "style": "hookdoc"}}, base=REAL)
    rcs = [subprocess.run([sys.executable, "-m", "studio.hookdoc", c, "zz-tt-hd8"], cwd=ROOT, capture_output=True, text=True,
                          timeout=300).returncode for c in ("build", "clips")]
    hm = read_marks(dh)
    ok([(x["step"], x["ev"], x.get("what")) for x in hm] == [("render", "start", "hookdoc build"), ("render", "end", None),
                                                           ("footage", "start", "hookdoc clips"), ("footage", "end", None)]
       and hm[1]["how"].startswith("failed: FileNotFoundError") and hm[3]["how"] == "done" and rcs[0] != 0 and rcs[1] == 0
       and os.path.isfile(os.path.join(dh, TT.JSON_OUT)) and row(TT.build("zz-tt-hd8", dh), "render")["state"] == "failed",
       f"studio.hookdoc build / clips: their start / end as the Render / the Footage (a build with no edit.json: FAILED, its error goes "
       f"on), the table written as each ends ({[(x['step'], x['ev'], x.get('how', '')[:30]) for x in hm]}, rc {rcs})")
    hsrc = open(os.path.join(ROOT, "studio", "hookdoc.py"), encoding="utf-8").read().split('if __name__ == "__main__":')[-1]
    ok(hsrc.count("with _tt:") == 3 and hsrc.split("with _tt:")[-1].lstrip().startswith("render(a[1],")
       and "words(a[1], a[2]" in hsrc and "with _tt:\n            words(" not in hsrc,
       "...its render command runs inside the same span (the render); its words command (a transcript read) none")
    # -- studio.fastexport: an export finishes the video - no app.status done follows one: its main writes the table as it ends, done
    #    or stopped (once its lock is given back - never a running export of its own process)
    from studio import fastexport as FE
    fe_saved = FE.run, FE.PROJ
    try:
        FE.PROJ = PT
        dfe = proj("zz-tt-fe", {"status": "running", "stage": "upload"})
        marks(dfe, [mk(T(100), "video", "start", pid=2), mk(T(99), "plan", "start", pid=3), mk(T(95), "plan", "end", pid=3, how="done")])

        def run_ok(slug, **kw):
            p = os.path.join(FE.folder(slug), "manifest.json")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            json.dump({"v": 1, "kind": "fast", "seconds": 590, "stats": {"times": {"total": 600}}}, open(p, "w", encoding="utf-8"))
            FE.set_state(slug, state="ready", pct=100, detail="ready", pid=None, editor="premiere")
            return {}

        def run_bad(slug, **kw):
            FE.set_state(slug, state="error", error="the graphics of part(s) [2] could not be rendered", pid=None, editor="premiere")
            raise FE.FastExportError("the graphics of part(s) [2] could not be rendered")
        FE.run = run_ok
        with contextlib.redirect_stdout(io.StringIO()):
            rc = FE.main(["zz-tt-fe"])
        jp = os.path.join(dfe, TT.JSON_OUT)
        t = json.load(open(jp, encoding="utf-8")) if os.path.isfile(jp) else {"steps": []}
        r = row(t, "render") or {}
        ok(rc == 0 and t.get("video") == "done" and r.get("src") == ["fast export"] and near(r.get("secs"), 600, 3)
           and "still being made" not in open(os.path.join(dfe, TT.TXT_OUT), encoding="utf-8").readline(),
           f"studio.fastexport: an export that ends writes the video's table - Render from its own record, the video done (no "
           f"app.status done follows one) ({r.get('state')}, {t.get('video')})")
        dfe2 = proj("zz-tt-fe2", {"status": "running", "stage": "upload"})
        marks(dfe2, [mk(T(100), "video", "start", pid=2)])
        FE.run = run_bad
        with contextlib.redirect_stdout(io.StringIO()):
            rc2 = FE.main(["zz-tt-fe2"])
        jp2 = os.path.join(dfe2, TT.JSON_OUT)
        t2 = json.load(open(jp2, encoding="utf-8")) if os.path.isfile(jp2) else {"steps": []}
        r2 = row(t2, "render") or {}
        ok(rc2 == 2 and t2.get("video") == "running" and r2.get("state") == "no time" and "could not be rendered" in TT._row_words(r2),
           f"...one that stops writes it too: the stop on the Render row, the video still being made ({r2 and TT._row_words(r2)})")
    finally:
        FE.run, FE.PROJ = fe_saved


def section9():
    print("9. NEVER A STOP: broken or missing sources, a missing project, the cost of an end mark")
    d = proj("zz-tt-broken", {"status": "running"}, **{"effort.json": "{not json", "fetch_run.json": "[1, 2", "progress.json": "]",
                                                        "job.log": "garbage\n\x00\x01 99:99:99  x\n", "editor_render.json": "{\"at\": \"soon\"",
                                                        "fetch_times.jsonl": "{half\n[1, 2]\n\"text\"\n{\"started\": \"x\"}\n"})
    with open(os.path.join(d, "job.json"), "w", encoding="utf-8") as fh:
        fh.write("{broken")
    try:
        tab = TT.build("zz-tt-broken", d, NOW)
        good = isinstance(tab, dict) and len(tab["steps"]) >= 10 and tab["footage"] is None
    except Exception as e:                                          # noqa: BLE001
        good, tab = False, repr(e)
    ok(good, "broken job.json / effort.json / fetch_run.json / fetch_times.jsonl / editor_render.json / progress.json / job.log: a "
             f"table all the same (nothing recorded) {'' if good else tab}")
    try:
        fine = isinstance(TT.lines(TT.build("zz-tt-broken", d, NOW)), list)
        TT.write_table("zz-tt-broken", d)
    except Exception:                                               # noqa: BLE001
        fine = False
    ok(fine, "lines / write_table on broken sources: nothing raised")
    d1 = proj("zz-tt-odd", {"status": "done", "stages": "none", "options": ["x"], "editor": "yes", "created": "today"},
              **{"effort.json": {"events": [{"step": "review"}, "x", {"step": "review", "do": "merge", "at": "now"},
                                            {"step": ["review"], "do": "split", "at": NOW - 90}, {"step": "review", "do": ["split"], "at": NOW - 80},
                                            {"step": "review", "do": "split", "at": NOW - 70, "part": {"p": 1}}], "brain": "fast"},
                 "editor_render.json": {"at": 5, "step": 7, "pid": "x", "ended": "never"},
                 "fetch_run.json": {"started": NOW - 60, "beat": "x", "active": "long", "waited": [1], "pid": "p"}})
    jl(d1, TT.TIMES_FILE, [{"started": NOW - 500, "ended": NOW - 800, "active": -4, "what": 7, "how": None, "waited": {"net": "x"}}])
    try:
        t1 = TT.build("zz-tt-odd", d1, NOW)
        odd = isinstance(TT.lines(t1), list)
    except Exception as e:                                          # noqa: BLE001
        odd = repr(e)
    ok(odd is True, f"sources with the wrong kinds of values (a text where a number goes, a list where a dict goes): a table all the same ({odd})")
    try:
        TT.build("zz-tt-nowhere", os.path.join(PT, "zz-tt-nowhere"), NOW)
        TT.check_lines("zz-tt-nowhere", os.path.join(PT, "zz-tt-nowhere"))
        fine = TT.write_table("zz-tt-nowhere", os.path.join(PT, "zz-tt-nowhere")) is None
    except Exception:                                               # noqa: BLE001
        fine = False
    ok(fine and not os.path.exists(os.path.join(PT, "zz-tt-nowhere")), "a project that does not exist: nothing raised, nothing made")
    d2 = page_fixture("zz-tt-cost")
    os.remove(os.path.join(d2, TT.TIMES_FILE))
    os.remove(os.path.join(d2, "fetch_run.json"))                    # (no footage record: the fallback has to read job.log)
    j2 = json.load(open(os.path.join(d2, "job.json"), encoding="utf-8"))
    j2["stages"]["fetch"].pop("started")
    json.dump(j2, open(os.path.join(d2, "job.json"), "w", encoding="utf-8"))
    with open(os.path.join(d2, "job.log"), "w", encoding="utf-8") as fh:
        for i in range(60000):
            fh.write(f"12:{i // 1000 % 60:02d}:{i % 60:02d}  [fetch] shot {i}: clip 1/8 downloading 40 % at 2,950 KiB/s\n")
    t0 = time.perf_counter()
    TT.mark("zz-tt-cost", "sound", "end", pdir=d2, how="done")
    dt = time.perf_counter() - t0
    ok(dt < 1.5 and row(json.load(open(os.path.join(d2, TT.JSON_OUT), encoding="utf-8")), "footage")["approx"],
       f"an end mark on a video whose footage time has to come from a 4 MB job.log (its table written too) takes {dt * 1000:.0f} ms")
    d3 = page_fixture("zz-tt-cost2")
    t0 = time.perf_counter()
    for _ in range(20):
        TT.mark("zz-tt-cost2", "render", "start", pdir=d3)
    dt = (time.perf_counter() - t0) / 20
    ok(dt < 0.05, f"a start mark costs {dt * 1000:.2f} ms (one short line: it never slows a step)")


def section10():
    print("10. THE DOCS: What's new, the suggestions map, the make-video skill, the new files")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e.get("id") for e in wn]
    e = next((x for x in wn if x.get("id") == "2026-12-02-time-table"), {})
    fix0 = next((k for k, x in enumerate(wn) if str(x.get("title", "")).lower().startswith("fix")), len(wn))
    tx = json.dumps(e, ensure_ascii=False)
    ok(ids.count("2026-12-02-time-table") == 1 and 0 < ids.index("2026-12-02-time-table") < fix0 and len(e.get("items") or []) >= 2
       and e.get("try") and not any(ch in tx for ch in "—–‘’“”") and not any(w in tx for w in (".py", "studio.", "python", "--", "/api/", ".json")),
       "What's new: ONE entry for the time table among the features (above every Fix), plain words and plain punctuation, a try line")
    raw = open(os.path.join(ROOT, "library", "whatsnew.json"), "rb").read()
    ok(raw.count(b'"id": "2026-11-30-slow-run"') == 1 and raw.index(b'"id": "2026-11-30-slow-run"') < raw.index(b'"id": "2026-12-02-time-table"')
       < raw.index(b'"id": "2026-11-25-ai-assistant"'), "...right after the slow-video entries (the other news about a video's time)")
    ok("adds up to the one your delivery report gives" in tx and "is the same one your delivery report gives" not in tx,
       "...its footage time 'adds up to' the delivery report's (the Footage row is that time without the subject films and the "
       "replacement inside it - the table's FOOTAGE SOURCES line shows the split), never 'the same one'")
    mp = json.load(open(os.path.join(ROOT, "library", "suggest.json"), encoding="utf-8"))
    f = next((x for x in mp["features"] if x.get("key") == "time_table"), {})
    ok(f.get("kind") == "try" and "python -m app.status check <slug>" in f.get("yes", "") and "{footage}" in f.get("why_slow", "")
       and f.get("after", {}).get("video_done", 0) > 60 and "slow" not in f and len(f.get("say", "")) <= 45,
       "the suggestions map: 'Show me where the time went' - late among the things never used (no place of its own after a slow "
       "video: the time-savers keep their turns; its line then says the time the footage took), its yes = app.status check")
    mv = open(os.path.join(ROOT, ".claude", "skills", "make-video", "SKILL.md"), encoding="utf-8").read().replace("\r\n", "\n")
    body = mv[mv.index("\n---", 3) + 4:]
    at, rush = body.find("**Every step's time, in one table**"), body.find("- **Rushes first for named subjects")
    ok(0 < rush < at and "python -m app.status check <slug>" in body[at:at + 900] and "timetable.txt" in body[at:at + 900]
       and "FOOTAGE SOURCES" in body[at:at + 900],
       "the make-video skill tells where the table is read - after its 'Rushes first' rule (nothing added to what a compaction keeps)")
    ok("timetable.txt lists every one" in body[at:at + 1100] and "every gap of a minute or more" not in body[at:at + 1100]
       and "ran again" in body[at:at + 1100],
       "...it says check prints the LONGEST gaps (timetable.txt lists every one) and that a step run again is its runs, the wait a gap")
    ok("python -m app.status check <slug> --times" in body[at:at + 1400] and "the step running now" in body[at:at + 1400]
       and "first line says when" in body[at:at + 1400],
       "...and that while the video is made check prints only the step running now (--times: the whole table), timetable.txt its time")
    line1 = open(os.path.join(ROOT, "studio", "footage.py"), encoding="utf-8").readline()
    for rel in ("studio/timetable.py", "tools/timetable_selftest.py"):
        src = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        rawf = open(os.path.join(ROOT, rel), "rb").read()
        ok(src.startswith(line1) and "from yta_license import require as _yta_require; _yta_require()" in src[:9000]
           and src.index('"""') < src.index("_yta_require()") and rawf.count(b"\r\n") in (0, rawf.count(b"\n")),
           f"{rel}: the licence notice on line 1, its docstring, then the licence gate; its line ends never mixed")
    st = open(os.path.join(ROOT, "app", "status.py"), encoding="utf-8").read()
    ok("python -m app.status check <slug>" in st[:12000] and "every video being made right now" in st[:12000]
       and "TIMES: each step's start," in st[:12000], "app.status's own help names both: check <slug> (TIMES) and check alone")
    hooks = {"studio/fetch.py": ("_tt(slug, \"films\", \"start\", inner=True)", "_tt_end(slug)"),
             "app/jobs.py": ("_tt(j, \"check\", \"start\")", "stage=key, edge=status, again=again or None", "_TT_MINE.add((j.get(\"id\"), key))"),
             "app/editor_render.py": ("TT.write_table(slug, os.path.join(PROJ, slug))",),
             "studio/render_parts.py": ("TT.mark(slug, \"render\", ev",), "studio/sounddesign.py": ("TT.span(slug, \"sound\"",),
             "studio/voices.py": ("_TT.span(slug, \"voice\"",), "studio/transcribe.py": ("_TT.span(slug, \"transcribe\"",),
             "studio/plan_gemini.py": ("_TT.span(_slug, \"plan\"",), "studio/plan_agents.py": ("TT.mark(slug, \"plan\", ev",),
             "studio/rushes.py": ("_TT.span(slug, \"films\"",), "studio/effort.py": ("TT.tick(slug, d0, write=",),
             "studio/autopilot.py": ("TT.write_table(r[\"slug\"]",),
             "studio/hookdoc.py": ("_TT.span(a[1], \"footage\" if a[0] == \"clips\" else \"render\", pdir=P(a[1]), what=\"hookdoc \" + a[0])",),
             "studio/fastexport.py": ("finally:\n        _tt_table(slug)", "TT.write_table(slug, P(slug))")}
    miss = [f"{p}: {w}" for p, ws in hooks.items() for w in ws if w not in open(os.path.join(ROOT, *p.split("/")), encoding="utf-8").read()]
    ok(not miss, f"every hook is in its step's own code path {miss}")
    fsrc = open(os.path.join(ROOT, "studio", "fetch.py"), encoding="utf-8").read()
    ok('"footage", "start"' not in fsrc and fsrc.count("_tt(slug, step,") == 1 and 'step = "footage" if redo is None' not in fsrc
       and "finally:\n                    _JR.pop(\"jr\", None)\n                    _copies_done()" in fsrc.replace("\r\n", "\n"),
       "studio.fetch marks no footage start / end (its journal is the record) and main's teardown lines are as they were")


def tick_(t, stage, edge, again=False, pid=1):
    """a tick app/jobs.py stage() writes beside a stage's edge (again: the stage started again after a stop)"""
    return dict({"t": t, "step": "clock", "ev": "tick", "pid": pid, "stage": stage, "edge": edge}, **({"again": True} if again else {}))


def section11():
    print("11. A STEP THAT STOPPED AND RAN AGAIN: a page stage resumed / restarted / cancelled, a run killed then run again, the Editor run")
    # -- a page plan that failed after 5 min and was resumed 6 h later (My videos' Resume): job.json keeps its FIRST start
    stg = {"upload": {"status": "done", "ended": T(410)}, "transcribe": {"status": "done", "started": T(405), "ended": T(401)},
           "plan": {"status": "done", "started": T(400), "ended": T(10)}, "fetch": {"status": "pending"}}
    d = proj("zz-tt-resume", {"status": "running", "stage": "fetch", "options": {"runner": "page"}, "stages": stg})
    marks(d, [tick_(T(405) + 0.01, "transcribe", "running"), tick_(T(401) + 0.01, "transcribe", "done"), tick_(T(400) + 0.01, "plan", "running"),
              {"t": T(395), "step": "*", "ev": "end", "pid": 1, "how": "failed: Gemini is overloaded"}, tick_(T(395) + 0.01, "plan", "error"),
              tick_(T(14) + 0.01, "plan", "running", again=True, pid=2), tick_(T(10) + 0.01, "plan", "done", pid=2)])
    tab = TT.build("zz-tt-resume", d, NOW)
    rp, txt = row(tab, "plan"), "\n".join(TT.lines(tab))
    g = next((x for x in tab["gaps"] if x["after"] == "plan" and x["before"] == "plan"), {})
    ok(rp["state"] == "done" and near(rp["secs"], 9 * 60) and rp["runs"] == 2 and near(rp["start"], T(400)) and near(rp["end"], T(10)),
       f"a page plan that failed after 5 min, resumed 6 h later (4 min): Plan 9 min (2 runs) - never the 6 h 30 between its first start and "
       f"its end ({TT._row_words(rp)})")
    ok(near(g.get("secs"), 381 * 60, 2) and (g.get("again") or {}).get("step") == "plan" and not g.get("stage")
       and "between two runs of Plan" in txt and "Plan started again at" in txt,
       "the 6 h 21 wait is a GAP between two runs of Plan, said 'Plan started again at HH:MM:SS (Resume, ...)' - never the page's stage")
    ok(near(tab["busy_s"], 13 * 60, 2) and near(tab["busy_s"] + tab["asleep_s"] + tab["gap_s"], tab["wall_s"], 2) and tab["marks"]
       and "before the time table" not in txt,
       f"steps busy 13 min (transcribe 4 + plan 9) = wall - gaps; a page video with only its stages' ticks is no video from before the "
       f"table ({tab['busy_s']} + {tab['gap_s']} = {tab['wall_s']})")
    # -- a page render that failed at part 3 (build -> render, 50 min), resumed 2 h 30 later (render -> join, 45 min)
    stg2 = {"upload": {"status": "done", "started": T(330), "ended": T(320)}, "build": {"status": "done", "started": T(300), "ended": T(290)},
            "render": {"status": "done", "started": T(290), "ended": T(60)}, "join": {"status": "done", "started": T(60), "ended": T(55)}}
    d2 = proj("zz-tt-resume-r", {"status": "done", "stage": "join", "options": {"runner": "page", "sfx": False}, "stages": stg2})
    marks(d2, [tick_(T(330), "upload", "running"), tick_(T(320), "upload", "done"), tick_(T(300), "build", "running"),
               tick_(T(290), "build", "done"), tick_(T(290) + 0.01, "render", "running"),
               {"t": T(250), "step": "*", "ev": "end", "pid": 1, "how": "failed: Render failed for part 3"}, tick_(T(250) + 0.01, "render", "error"),
               tick_(T(100), "render", "running", again=True, pid=2), tick_(T(60), "render", "done", pid=2),
               tick_(T(60) + 0.01, "join", "running", pid=2), tick_(T(55), "join", "done", pid=2)])
    t2 = TT.build("zz-tt-resume-r", d2, NOW)
    rr = row(t2, "render")
    g2 = next((x for x in t2["gaps"] if x["after"] == "render" and x["before"] == "render"), {})
    ok(near(rr["secs"], 95 * 60, 2) and rr["runs"] == 2 and rr["state"] == "done" and near(g2.get("secs"), 150 * 60, 2)
       and (g2.get("again") or {}).get("step") == "render",
       f"a page render resumed after its part 3 failed: Render 1 h 35 (build -> render 50 min + render -> join 45 min, 2 runs), the 2 h 30 "
       f"between them a gap ({TT._row_words(rr)})")
    ok(row(t2, "sound")["state"] == "not run", "(a page video Without sound effects whose final mix left no record: Sound 'not run')")
    # -- a page plan cut by a studio restart (no end written), Autopilot ran it again (job.json still said 'running')
    dp = dead_pid()
    stg3 = {"upload": {"status": "done", "ended": T(410)}, "plan": {"status": "done", "started": T(400), "ended": T(10)}}
    d3 = proj("zz-tt-restarted", {"status": "running", "stage": "fetch", "options": {"runner": "autopilot"}, "stages": stg3})
    marks(d3, [tick_(T(400), "plan", "running"), {"t": T(399), "step": "plan", "ev": "start", "pid": dp},
               tick_(T(200), "plan", "running", again=True, pid=2), {"t": T(199.9), "step": "plan", "ev": "start", "pid": 3},
               {"t": T(10.1), "step": "plan", "ev": "end", "pid": 3, "how": "done"}, tick_(T(10), "plan", "done", pid=2)])
    t3 = TT.build("zz-tt-restarted", d3, NOW)
    r3 = row(t3, "plan")
    ok(near(r3["secs"], 60 + 190 * 60, 3) and r3["runs"] == 2 and r3.get("cut") == 1 and not r3.get("dead")
       and "1 run of it STOPPED with no end written: counted up to its last sign of life" in TT._row_words(r3)
       and near(next((x["secs"] for x in t3["gaps"] if x["after"] == x["before"] == "plan"), 0), 199 * 60, 2),
       "a plan cut by a studio restart and run again: the run before counts up to its last sign of life (its planner's start, 1 min) - "
       "said, never the 3 h 19 wait (a gap) - and its planner's own start with no end is that same run, not one more")
    # -- a page stage the member cancelled: job.json keeps it 'running' with no end - the job's cancel ends it
    d4 = proj("zz-tt-cancel", {"status": "cancelled", "stage": "plan", "options": {"runner": "page"},
                               "stages": {"plan": {"status": "running", "started": T(60)}}})
    marks(d4, [tick_(T(60), "plan", "running"), {"t": T(45), "step": "*", "ev": "end", "pid": 1, "how": "cancelled"}])
    r4 = row(TT.build("zz-tt-cancel", d4, NOW), "plan")
    ok(r4["state"] == "stopped" and near(r4["secs"], 15 * 60) and near(r4["end"], T(45)) and "STOPPED (cancelled)" in TT._row_words(r4),
       f"a page stage the member cancelled: its run ends at the job's cancel - 15 min, STOPPED (cancelled) ({TT._row_words(r4)})")
    # -- the hook: app/jobs.py stage() ticks a restart (Resume / Try again: pending again; a new studio: still 'running')
    from app import jobs as J
    proj0 = J.PROJ
    try:
        J.PROJ = PT
        dj = proj("zz-tt-again", {"status": "running", "stage": "plan", "stages": {k: {"label": v, "status": "pending", "pct": 0, "detail": ""}
                                                                                 for k, v in TT.LABELS.items()}})
        j = json.load(open(os.path.join(dj, "job.json"), encoding="utf-8"))
        J.stage(j, "plan", status="running", pct=0)
        time.sleep(0.05)
        j["status"] = "error"
        J.stage(j, "plan", status="error", detail="boom")
        time.sleep(0.05)
        j["status"], j["stages"]["plan"]["status"] = "running", "pending"     # (My videos' Resume / Autopilot's Try again)
        J.stage(j, "plan", status="running", pct=0)
        J.stage(j, "plan", status="running", detail="still")                # (a progress line of the same run: nothing)
        time.sleep(0.05)
        J._TT_MINE.discard((j["id"], "plan"))                               # (a new studio: the stage still 'running' in job.json)
        J.stage(j, "plan", status="running", pct=0)
        time.sleep(0.05)
        J.stage(j, "plan", status="done", pct=100)
        ms = read_marks(dj)
        tks = [(m.get("stage"), m.get("edge"), bool(m.get("again"))) for m in ms if m["step"] == "clock"]
        ok(tks == [("plan", "running", False), ("plan", "error", False), ("plan", "running", True), ("plan", "running", True), ("plan", "done", False)],
           f"app.jobs.stage: a tick at each edge with its stage - a start AGAIN after a stop (Resume: pending again; a new studio: still "
           f"'running') says again, a progress line of the same run writes nothing ({tks})")
        ps = TT._stage_pieces(j, TT._marks(dj))["plan"]
        st_ = j["stages"]["plan"]
        ok(len(ps) == 3 and near(ps[0][0], st_["started"], 0.01) and ps[0][2].startswith("failed") and ps[1][1] is None and ps[1][2] == TT.NO_END
           and ps[2][3].get("again") and near(ps[2][1], st_["ended"], 0.01) and ps[2][2] == "done",
           "...and the table splits that stage at each restart: failed / no end written / done (job.json kept only its first start)")
    finally:
        J.PROJ = proj0
    # -- a console render killed (no end, no sign of life), then run again: its run stays in sight
    dead1, dead2 = dead_pid(), dead_pid()
    d5 = proj("zz-tt-rerun", {"status": "done", "stage": "join"})
    marks(d5, [{"t": T(200), "step": "video", "ev": "start", "pid": 11},
               {"t": T(199), "step": "plan", "ev": "start", "pid": 12}, {"t": T(190), "step": "plan", "ev": "end", "pid": 12, "how": "done"},
               {"t": T(100), "step": "render", "ev": "start", "pid": dead1},
               {"t": T(60), "step": "render", "ev": "start", "pid": dead2}, {"t": T(30), "step": "render", "ev": "end", "pid": dead2, "how": "done"},
               {"t": T(29), "step": "video", "ev": "end", "pid": 13, "how": "done"}])
    t5 = TT.build("zz-tt-rerun", d5, NOW)
    r5, txt5 = row(t5, "render"), "\n".join(TT.lines(t5))
    w5 = TT._row_words(r5)
    ok(r5["state"] == "done" and near(r5["secs"], 30 * 60) and r5["runs"] == 2 and near(r5["start"], T(60)) and r5.get("dead") == [round(T(100), 1)]
       and f"+ 1 run STOPPED with no end written (started {TT._clk(round(T(100), 1))} - its time is not known)" in w5 and "(2 runs)" not in w5,
       f"a console render killed (no end), then run again for 30 min: Render 30 min + 1 run STOPPED with no end written (started HH:MM:SS - "
       f"its time is not known); the start column is the counted run's ({w5})")
    g5 = next((x for x in t5["gaps"] if x.get("dead")), {})
    ok(g5.get("after") == "plan" and g5.get("before") == "render" and g5["dead"] == [{"step": "render", "at": round(T(100), 1)}]
       and f"a run of Render started {TT._clk(round(T(100), 1))} and wrote no end" in txt5,
       "the gap that holds the killed run's start names it - never 'no step ran' over the time it worked")
    # -- the Editor window's run: the table written as it ends (app.status done wrote it while the run said 'finishing')
    from app import editor_render as ER
    er0 = ER.PROJ
    try:
        ER.PROJ = PT
        de = proj("zz-tt-er", {"status": "running", "stage": "join", "options": {"runner": "claude"}, "editor": {"approved_at": T(31)}},
                  **{"plan.json": shots(10), "editor_render.json": {"at": round(T(30), 1), "pid": os.getpid(), "step": "starting"}})
        marks(de, [{"t": T(120), "step": "video", "ev": "start", "pid": 1}])
        out_ = os.path.join(de, "out")
        mid = []

        def steps(fail=()):
            def go(args, env=None):
                mod = args[3]
                os.makedirs(out_, exist_ok=True)
                if mod == "studio.render_parts" and "render" not in fail:
                    open(os.path.join(out_, "zz-tt-er.mp4"), "wb").write(b"\0" * 64)
                if mod == "studio.sounddesign":
                    open(os.path.join(out_, "zz-tt-er_sd.mp4"), "wb").write(b"\0" * 64)
                if mod == "app.status":                     # (app.status done: the video's end mark writes the table - this run's
                    TT.mark("zz-tt-er", "video", "end", pdir=de, how="done")       # own file says 'finishing', its process alive)
                    mid.append(open(os.path.join(de, TT.TXT_OUT), encoding="utf-8").read())
                    return 1 if "done" in fail else 0
                return 0
            return go
        rc = ER.run("zz-tt-er", steps=steps())
        txt6 = open(os.path.join(de, TT.TXT_OUT), encoding="utf-8").read()
        ok(rc == 0 and mid and "EDITOR RENDER" in mid[0] and "running (finishing)" in mid[0] and "running (" not in txt6
           and "its render, its sound and its delivery in 30 min" in txt6,
           "the Editor window's Render run: the table app.status done wrote said 'running (finishing)' - the run writes it again as it "
           "ends: 'finished ... its render, its sound and its delivery in 30 min'")
        rc2 = ER.run("zz-tt-er", steps=steps(fail=("done",)))
        txt7 = open(os.path.join(de, TT.TXT_OUT), encoding="utf-8").read()
        for f_ in os.listdir(out_):
            os.remove(os.path.join(out_, f_))
        rc3 = ER.run("zz-tt-er", steps=steps(fail=("render",)))
        txt8 = open(os.path.join(de, TT.TXT_OUT), encoding="utf-8").read()
        ok(rc2 == 1 and "STOPPED (check)" in txt7 and "running (" not in txt7 and rc3 == 1 and "STOPPED (render)" in txt8 and "running (" not in txt8,
           "...and a run that stopped (the last check refused the video / the render left no video): STOPPED (check) / STOPPED (render) - "
           "never 'running (sound)' for ever")
    finally:
        ER.PROJ = er0
    # -- a page video's sound effects are mixed into its render: Sound 'inside the render', never 'not run'
    stg6 = {"upload": {"status": "done", "started": T(300), "ended": T(290)}, "build": {"status": "done", "started": T(99), "ended": T(90)},
            "render": {"status": "done", "started": T(90), "ended": T(40)}, "join": {"status": "done", "started": T(40), "ended": T(35)}}
    d6 = proj("zz-tt-mix", {"status": "done", "stage": "join", "options": {"runner": "page"}, "stages": stg6})
    r6 = row(TT.build("zz-tt-mix", d6, NOW), "sound")
    d6b = proj("zz-tt-mix-ap", {"status": "done", "stage": "join", "options": {"runner": "autopilot", "autopilot": "run-none", "sound_pass": True},
                                "stages": stg6})
    ok(r6["state"] == "inside" and "inside the render (the page mixes its sound effects into the render: no time of its own)" in TT._row_words(r6)
       and row(TT.build("zz-tt-mix-ap", d6b, NOW), "sound")["state"] == "not run",
       "a page video with its sound effects on: Sound 'inside the render' (no step of its own) - an Autopilot one (its own sound pass): not that")
    # -- your approval with a Replace inside it: the member's own wait, the replacement's run its own row
    stg7 = dict(stg6, review={"status": "done", "started": T(150), "ended": T(110)}, build={"status": "done", "started": T(109), "ended": T(90)})
    d7 = proj("zz-tt-approve", {"status": "done", "stage": "join", "options": {"runner": "page"}, "stages": stg7}, **{"plan.json": shots(40)})
    jl(d7, TT.TIMES_FILE, [{"what": "fetch", "started": int(T(279)), "ended": int(T(170)), "how": "done", "active": 6540, "n": 40, "done": 40},
                           {"what": "redo of shot(s) 3,4,5", "started": int(T(140)), "ended": int(T(120)), "how": "done", "active": 1200, "n": 3}])
    t7 = TT.build("zz-tt-approve", d7, NOW)
    ok(near(row(t7, "approval")["secs"], 20 * 60, 2) and near(row(t7, "replace")["secs"], 20 * 60, 2)
       and "steps ran at the same time" not in "\n".join(TT.lines(t7)),
       "Your approval (40 min) with the member's Replace inside it (a 20-min redo run): 20 min of waiting + the replacement's own 20 min")
    # -- the Editor run is read the way the Editor window reads it (app.editor._render_state); its own reading failing: the file
    from app import editor as AE
    rs0 = AE._render_state
    try:
        AE._render_state = lambda d_, now=None: {"on": True, "step": "sound", "at": T(30), "error": "", "sound": "auto", "ended": None}
        e1 = TT._editor(d6, {}, NOW)["run"]

        def boom(d_, now=None):
            raise RuntimeError("no")
        AE._render_state = boom
        with open(os.path.join(d6, TT.EDITOR_RUN), "w", encoding="utf-8") as fh:
            json.dump({"at": round(T(30), 1), "step": "done", "ended": round(T(5), 1), "sound": "designed"}, fh)
        e2 = TT._editor(d6, {}, NOW)["run"]
    finally:
        AE._render_state = rs0
    ok(e1["on"] is True and e1["step"] == "sound" and e2["step"] == "done" and near(e2["ended"], T(5)) and e2["sound"] == "designed",
       "the Editor run as app.editor reads it (one rule: its process lives, or 'starting' just now) - its own reading failing, the file itself")


def section12():
    print("12. A STOP THAT RAN NOTHING, A RESTART INSIDE THE RENDER, THE SCRIPT REAPER'S VOICE-OVER, THE CHECK WHILE A VIDEO IS MADE")
    # -- a page plan that failed after 5 min; a Resume 6 h later stopped at once (the preflight check) - pipeline() wrote its error on
    #    the plan stage (job.json's 'ended' moved to it, a second error tick): the plan's run ends at its FIRST end, the stop ran nothing
    stg = {"upload": {"status": "done", "ended": T(410)}, "transcribe": {"status": "done", "started": T(405), "ended": T(401)},
           "plan": {"status": "error", "started": T(400), "ended": T(14)}, "fetch": {"status": "pending"}}
    first = [tick_(T(405) + 0.01, "transcribe", "running"), tick_(T(401) + 0.01, "transcribe", "done"), tick_(T(400) + 0.01, "plan", "running"),
             {"t": T(395), "step": "*", "ev": "end", "pid": 1, "how": "failed: Gemini is overloaded"}, tick_(T(395) + 0.01, "plan", "error")]
    pre = [{"t": T(14), "step": "*", "ev": "end", "pid": 1, "how": "failed: Preflight failed: ffmpeg is missing"},
           tick_(T(14) + 0.01, "plan", "error")]
    d = proj("zz-tt-prefl", {"status": "error", "stage": "plan", "error": "Preflight failed: ffmpeg is missing", "options": {"runner": "page"},
                             "stages": stg})
    marks(d, first + pre)
    tab = TT.build("zz-tt-prefl", d, NOW)
    rp, txt = row(tab, "plan"), "\n".join(TT.lines(tab))
    g = next((x for x in tab["gaps"] if x.get("stops")), {})
    ok(rp["state"] == "failed" and near(rp["secs"], 300) and rp["runs"] == 1 and near(rp["end"], T(395))
       and "FAILED (Gemini is overloaded)" in TT._row_words(rp) and "Preflight" not in TT._row_words(rp),
       f"a plan that failed after 5 min, resumed 6 h later and stopped at once by the preflight check (its error written on the plan "
       f"stage): Plan 5 min FAILED (Gemini is overloaded) - never 6 h 26 ({TT._row_words(rp)})")
    ok(near(tab["busy_s"], 9 * 60, 2) and near(tab["end"], T(14)) and near(g.get("secs"), 381 * 60, 2) and g.get("after") == "plan"
       and f"the video was started again and stopped at {TT._clk(round(T(14) + 0.01, 1))} before a step ran (failed: Preflight failed: ffmpeg is "
           f"missing)" in txt and near(tab["busy_s"] + tab["asleep_s"] + tab["gap_s"], tab["wall_s"], 2),
       "...the 6 h 21 wait is a GAP: the wall time reaches the stop and the gap names it (steps busy 9 min, never 6 h 30)")
    stg2 = dict(stg, plan={"status": "done", "started": T(400), "ended": T(7)}, fetch={"status": "running", "started": T(7)})
    d2 = proj("zz-tt-prefl2", {"status": "running", "stage": "fetch", "options": {"runner": "page"}, "stages": stg2})
    marks(d2, first + pre + [tick_(T(12), "plan", "running", again=True), tick_(T(7), "plan", "done"), tick_(T(7) + 0.01, "fetch", "running")])
    t2 = TT.build("zz-tt-prefl2", d2, NOW)
    r2, txt2 = row(t2, "plan"), "\n".join(TT.lines(t2))
    g2 = next((x for x in t2["gaps"] if x.get("after") == x.get("before") == "plan"), {})
    ok(r2["state"] == "done" and near(r2["secs"], 600, 2) and r2["runs"] == 2 and (g2.get("again") or {}).get("step") == "plan"
       and len(g2.get("stops") or []) == 1 and "before a step ran" in txt2 and "Plan started again at" in txt2,
       f"...and a third Resume that plans for 5 min: Plan 10 min (2 runs) - the gap between them names the stop and the restart "
       f"({TT._row_words(r2)})")
    # -- a studio restart in the middle of the plan (no end written), then a Resume that the licence check stopped: the end was written
    #    by the NEW studio - the plan's own run wrote none (counted up to its last sign of life), the stop ran nothing
    dp = dead_pid()
    stg3 = {"upload": {"status": "done", "ended": T(410)}, "plan": {"status": "error", "started": T(400), "ended": T(14)}}
    d3 = proj("zz-tt-prefl3", {"status": "error", "stage": "plan", "error": "Licence: ended", "options": {"runner": "page"}, "stages": stg3})
    marks(d3, [tick_(T(400), "plan", "running"), {"t": T(399), "step": "plan", "ev": "start", "pid": dp},
               {"t": T(14), "step": "*", "ev": "end", "pid": 2, "how": "failed: Licence: ended"}, tick_(T(14) + 0.01, "plan", "error", pid=2)])
    t3 = TT.build("zz-tt-prefl3", d3, NOW)
    r3, txt3 = row(t3, "plan"), "\n".join(TT.lines(t3))
    ok(r3["state"] == "stopped" and near(r3["secs"], 60, 2) and not r3.get("cut") and not r3.get("dead")
       and TT._row_words(r3) == f"1 min 00 s - STOPPED - no end written: counted up to its last sign of life ({TT._clk(T(399))})"
       and near(t3["end"], T(14)) and "stopped at" in txt3 and "(failed: Licence: ended)" in txt3,
       f"a plan cut by a studio restart, then a Resume the licence check stopped (its error written by the NEW studio): Plan 1 min "
       f"STOPPED - no end written (up to its last sign of life), never 6 h 26 FAILED; the stop is named in the gap ({TT._row_words(r3)})")
    # -- a Replace the member asked for in the review that failed: the error lands on the fetch stage (job.json 'ended' moved) - the
    #    footage stage's run still ends at its own end
    stg4 = {"upload": {"status": "done", "started": T(260), "ended": T(250)},
            "fetch": {"status": "error", "started": T(200), "ended": T(50), "label": "Find footage"}, "review": {"status": "running", "started": T(149)}}
    d4 = proj("zz-tt-review-x", {"status": "error", "stage": "fetch", "error": "redo failed: no network", "options": {"runner": "page"},
                                 "stages": stg4}, **{"plan.json": shots(20)})
    marks(d4, [tick_(T(260), "upload", "running"), tick_(T(250), "upload", "done"), tick_(T(200), "fetch", "running"), tick_(T(150), "fetch", "done"),
               tick_(T(149), "review", "running"), {"t": T(50), "step": "*", "ev": "end", "pid": 1, "how": "failed: redo failed: no network"},
               tick_(T(50) + 0.01, "fetch", "error")])
    lone = []
    ps = TT._stage_pieces(json.load(open(os.path.join(d4, "job.json"), encoding="utf-8")), TT._marks(d4), lone)
    t4 = TT.build("zz-tt-review-x", d4, NOW)
    ok(ps["fetch"] == [(T(200), T(150), "done", {})] and [(x["stage"], x["how"]) for x in lone] == [("fetch", "failed: redo failed: no network")]
       and near(row(t4, "footage")["secs"], 50 * 60, 2) and ps["review"][0][2] == "failed: redo failed: no network",
       f"a Replace that failed in the review (its error written on the fetch stage): Find footage keeps its own 50 min, never up to the "
       f"failure over the member's wait ({TT._row_words(row(t4, 'footage'))})")
    # -- ...your approval there: the member's wait did not fail - STOPPED, never FAILED with another step's error (FAILED stays on the
    #    Replacement row when its run is recorded); a review the member cancelled: STOPPED (cancelled)
    d4b = proj("zz-tt-review-y", {"status": "error", "stage": "fetch", "error": "The footage step stopped: no network",
                                  "options": {"runner": "page"}, "stages": stg4}, **{"plan.json": shots(20)})
    jl(d4b, TT.TIMES_FILE, [{"what": "fetch", "started": T(200), "ended": T(150), "how": "done", "active": 3000, "n": 20, "done": 20},
                            {"what": "redo of shot(s) 3,4", "started": T(60), "ended": T(50), "how": "error", "active": 600, "n": 2}])
    marks(d4b, read_marks(d4)[:-2] + [{"t": T(50), "step": "*", "ev": "end", "pid": 1, "how": "failed: The footage step stopped: no network"},
                                      tick_(T(50) + 0.01, "fetch", "error")])
    stg4c = dict(stg4, fetch={"status": "done", "started": T(200), "ended": T(150)}, review={"status": "cancelled", "started": T(149)})
    d4c = proj("zz-tt-review-z", {"status": "cancelled", "stage": "review", "options": {"runner": "page"}, "stages": stg4c})
    marks(d4c, read_marks(d4)[:5] + [{"t": T(30), "step": "*", "ev": "end", "pid": 1, "how": "cancelled"}])
    wa, wb = TT._row_words(row(t4, "approval")), TT._row_words(row(TT.build("zz-tt-review-y", d4b, NOW), "approval"))
    wr_ = TT._row_words(row(TT.build("zz-tt-review-y", d4b, NOW), "replace"))
    wc = TT._row_words(row(TT.build("zz-tt-review-z", d4c, NOW), "approval"))
    ok(wb.endswith("- STOPPED (the Replace inside it failed)") and wr_.endswith("- FAILED") and "FAILED" not in wa + wb + wc
       and wa.endswith("- STOPPED (the video stopped with an error during it: redo failed: no network)")
       and wc.endswith("- STOPPED (cancelled)") and ps["review"][0][2] == "failed: redo failed: no network",
       f"your approval when the Replace inside it failed: 'STOPPED (the Replace inside it failed)' - FAILED stays on the Replacement "
       f"row; no Replace run recorded: 'STOPPED (the video stopped with an error during it: ...)'; cancelled: 'STOPPED (cancelled)' - "
       f"never FAILED with another step's error ({wb} | {wa} | {wc})")
    # -- ...and a long error there (a Replace with no download lane: 140 characters): the words keep their one closing bracket
    LERR = ("redo failed: " + "no download lane is free " * 6)[:140]
    d4w = proj("zz-tt-review-w", {"status": "error", "stage": "fetch", "error": LERR, "options": {"runner": "page"}, "stages": stg4},
               **{"plan.json": shots(20)})
    marks(d4w, read_marks(d4)[:-2] + [{"t": T(50), "step": "*", "ev": "end", "pid": 1, "how": "failed: " + LERR},
                                      tick_(T(50) + 0.01, "fetch", "error")])
    wl = TT._row_words(row(TT.build("zz-tt-review-w", d4w, NOW), "approval"))
    ok(wl.endswith("- STOPPED (the video stopped with an error during it: " + LERR[:80].rstrip() + ")") and "((" not in wl
       and "FAILED" not in wl, f"...a long error (140 characters) is cut inside the one bracket - never 'STOPPED ((...' ({wl})")
    # -- a studio restart in the middle of the page's render / join (no end, no sign of life): the build and render before it stay known
    def render_case(slug, cut_at, again_at, end_at):
        stg5 = {"upload": {"status": "done", "started": T(330), "ended": T(320)}, "build": {"status": "done", "started": T(300), "ended": T(290)},
                "render": {"status": "done", "started": T(290), "ended": T(cut_at) if cut_at != 290 else T(end_at + 5)},
                "join": {"status": "done", "started": T(cut_at) if cut_at != 290 else T(end_at + 5), "ended": T(end_at)}}
        ms = [tick_(T(330), "upload", "running"), tick_(T(320), "upload", "done"), tick_(T(300), "build", "running"),
              tick_(T(290), "build", "done"), tick_(T(290) + 0.01, "render", "running")]
        if cut_at == 290:                                   # (the restart in the render, 40 min into it - Autopilot ran it again)
            ms += [tick_(T(again_at), "render", "running", again=True, pid=2), tick_(T(end_at + 5), "render", "done", pid=2),
                   tick_(T(end_at + 5) + 0.01, "join", "running", pid=2), tick_(T(end_at), "join", "done", pid=2)]
        else:                                               # (the restart in the join, after the render's 90 min)
            ms += [tick_(T(cut_at), "render", "done"), tick_(T(cut_at) + 0.01, "join", "running"),
                   tick_(T(again_at), "join", "running", again=True, pid=2), tick_(T(end_at), "join", "done", pid=2)]
        dd = proj(slug, {"status": "done", "stage": "join", "options": {"runner": "autopilot", "sfx": False}, "stages": stg5})
        marks(dd, ms)
        return TT.build(slug, dd, NOW)
    t5 = render_case("zz-tt-cut-render", 290, 100, 55)
    r5 = row(t5, "render")
    ok(near(r5["secs"], 55 * 60, 2) and r5["runs"] == 2 and r5.get("cut") == 1 and not r5.get("dead") and near(t5["busy_s"], 65 * 60, 2)
       and "1 run of it STOPPED with no end written: counted up to its last sign of life" in TT._row_words(r5),
       f"a studio restart in the page's render, run again: Render 55 min (the build's known 10 + the run again's 45, 2 runs - 1 of them "
       f"STOPPED, counted up to its last sign of life), steps busy 1 h 05 - never the build's minutes dropped ({TT._row_words(r5)})")
    t6 = render_case("zz-tt-cut-join", 200, 100, 95)
    r6 = row(t6, "render")
    ok(near(r6["secs"], 105 * 60, 2) and r6["runs"] == 2 and r6.get("cut") == 1 and near(t6["busy_s"], 115 * 60, 2),
       f"a studio restart in the join after a 90-min render, run again: Render 1 h 45 (build + render 1 h 40 known + the join's 5), steps "
       f"busy 1 h 55 - never 5 min ({TT._row_words(r6)})")
    stg7 = {"upload": {"status": "done", "started": T(330), "ended": T(320)}, "build": {"status": "done", "started": T(300), "ended": T(290)},
            "render": {"status": "running", "started": T(290)}, "join": {"status": "pending"}}
    d7 = proj("zz-tt-cut-last", {"status": "interrupted", "stage": "render", "options": {"runner": "page", "sfx": False}, "stages": stg7})
    marks(d7, [tick_(T(330), "upload", "running"), tick_(T(320), "upload", "done"), tick_(T(300), "build", "running"),
               tick_(T(290), "build", "done"), tick_(T(290) + 0.01, "render", "running")])
    r7 = row(TT.build("zz-tt-cut-last", d7, NOW), "render")
    ok(r7["state"] == "stopped" and near(r7["secs"], 600, 2) and near(r7["end"], T(290))
       and f"STOPPED - no end written: counted up to its last sign of life ({TT._clk(T(290))})" in TT._row_words(r7),
       f"...and a render cut by a restart that did not run again yet: its build's 10 min, STOPPED - no end written ({TT._row_words(r7)})")
    # -- the Script Reaper's Make the video: the voice-over was spoken BEFORE the request (studio.scripter.to_video), never 'not run'
    rq = os.path.join(TMP, "script_lab", "requests")
    os.makedirs(rq, exist_ok=True)
    json.dump({"id": "rq-sr", "created": T(400), "updated": T(380), "status": "done", "result": {"script": "s-sr"}},
              open(os.path.join(rq, "rq-sr.json"), "w", encoding="utf-8"))
    json.dump({"id": "000-bad", "status": "done", "result": "not a dict"}, open(os.path.join(rq, "000-bad.json"), "w", encoding="utf-8"))
    stg8 = {"upload": {"status": "done", "pct": 100, "detail": "3.1 MB"}, "transcribe": {"status": "done", "started": T(300), "ended": T(299.9)},
            "plan": {"status": "done", "started": T(299.9), "ended": T(295)}, "fetch": {"status": "running", "started": T(295)}}
    d8 = proj("zz-tt-sr", {"status": "running", "stage": "fetch", "audio": "voice.mp3", "stages": stg8,
                           "options": {"runner": "page", "voice": "clone:abc", "script_id": "s-sr"}})
    t8 = TT.build("zz-tt-sr", d8, NOW)
    d8b = proj("zz-tt-sr-own", {"status": "running", "stage": "fetch", "audio": "voice.mp3", "stages": stg8,
                                "options": {"runner": "page", "voice": "uploaded", "script_id": "s-sr"}})
    ok(t8.get("script_rid") == "rq-sr", "a request file whose result is no dict (read before the right one) never loses the script's request")
    os.remove(os.path.join(rq, "000-bad.json"))
    rv, rvb = row(t8, "voice"), row(TT.build("zz-tt-sr-own", d8b, NOW), "voice")
    ok(rv["state"] == "before" and "spoken before this video (the Script Reaper's voice-over)" in TT._row_words(rv)
       and "not run" not in TT._row_words(rv) and row(t8, "script").get("before")
       and rvb["state"] == "not run" and "nothing was spoken" in TT._row_words(rvb),
       f"the Script Reaper's Make the video: Voice-over 'spoken before this video' (its time is not in its records), never 'not run' - "
       f"the member's own recording there: nothing was spoken ({TT._row_words(rv)})")
    # -- app.status check while the video is made: only the step running now + the wall time; --times / a finished video: all of it
    short, full = TT.check_lines("zz-tt-sr", d8), TT.check_lines("zz-tt-sr", d8, full=True)
    ok(t8["going"] and len(short) == 4 and "check zz-tt-sr --times" in short[0] and short[2].lstrip().startswith("Footage")
       and "running" in short[2] and short[3].lstrip().startswith("WALL TIME") and len(full) > 12 and "Transcribe" in "\n".join(full)
       and "Transcribe" not in "\n".join(short),
       f"check_lines while the video is made: {len(short)} lines (the step running now, the wall time, where the whole table is) - "
       f"full=True: the whole table ({len(full)} lines)")
    from app import status as S
    s_proj = S.PROJ
    outs = []
    try:
        S.PROJ = PT
        for args in (["check", "zz-tt-sr"], ["check", "zz-tt-sr", "--times"]):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                S.main(args)
            outs.append(buf.getvalue())
    finally:
        S.PROJ = s_proj
    ts = [o.split("TIMES (", 1)[-1].split("VERDICT:")[0] for o in outs]
    ok(all(o.strip().splitlines()[-1].startswith("VERDICT:") for o in outs) and "Transcribe" not in ts[0] and "Transcribe" in ts[1]
       and "WALL TIME" in ts[0] and "WALL TIME" in ts[1],
       "app.status check <slug>: the short TIMES block while it is made, `--times` the whole table - the VERDICT stays the last line")
    # -- timetable.txt says when it was written (a table read later may be old); check builds it now: no such words
    TT.write_table("zz-tt-sr", d8)
    head = open(os.path.join(d8, TT.TXT_OUT), encoding="utf-8").readline().rstrip("\n")
    ok(re.search(r" \(written \d\d-\d\d \d\d:\d\d:\d\d\)$", head) and "(written" not in short[0] and "(written" not in full[0],
       f"timetable.txt's first line says when it was written ({head[-28:]}); app.status check's block (built now) does not")
    # -- the member's own wait for the Approve: inside the steps' busy time, said apart
    stg9 = {"upload": {"status": "done", "started": T(600), "ended": T(590)}, "fetch": {"status": "done", "started": T(589), "ended": T(560)},
            "review": {"status": "done", "started": T(560), "ended": T(80)}, "build": {"status": "done", "started": T(79), "ended": T(70)},
            "render": {"status": "done", "started": T(70), "ended": T(40)}, "join": {"status": "done", "started": T(40), "ended": T(38)}}
    t9 = TT.build("zz-tt-night", proj("zz-tt-night", {"status": "done", "stage": "join", "options": {"runner": "page"}, "stages": stg9}), NOW)
    ok(near(t9.get("approval_s"), 480 * 60, 2) and f"steps busy {TT.dur(t9['busy_s'])} (of it your approval 8 h 00 min: your own wait for "
       "the Approve)" in "\n".join(TT.lines(t9)) and t9["busy_s"] > t9["approval_s"],
       "a page video approved the next morning: 'steps busy 9 h 20 min (of it your approval 8 h 00 min: your own wait ...)' - never read "
       "as the studio's work (timetable.json: approval_s)")
    # -- a page video's sound inside its render: no job.log / progress.json read for a Sound row they can never hold
    stg10 = {"upload": {"status": "done", "started": T(300), "ended": T(290)}, "transcribe": {"status": "done", "started": T(289), "ended": T(285)},
             "plan": {"status": "done", "started": T(285), "ended": T(280)}, "fetch": {"status": "done", "started": T(280), "ended": T(100)},
             "review": {"status": "done", "started": T(100), "ended": T(100) + 0.1}, "build": {"status": "done", "started": T(99), "ended": T(90)},
             "render": {"status": "done", "started": T(90), "ended": T(40)}, "join": {"status": "done", "started": T(40), "ended": T(35)}}
    d10 = proj("zz-tt-mixlog", {"status": "done", "stage": "join", "options": {"runner": "page"}, "stages": stg10}, **{"plan.json": shots(20)})
    jl(d10, TT.TIMES_FILE, [{"what": "fetch", "started": int(T(279)), "ended": int(T(150)), "how": "done", "active": 7000, "n": 20, "done": 20}])
    marks(d10, [{"t": T(278), "step": "films", "ev": "start", "pid": 4001, "inner": True}, {"t": T(270), "step": "films", "ev": "end", "pid": 4001},
                {"t": T(149), "step": "check", "ev": "start", "pid": 4000}, {"t": T(140), "step": "check", "ev": "end", "pid": 4000}])
    calls = []
    lr0, pr0 = TT._log_runs, TT._progress_runs
    try:
        TT._log_runs = lambda d_: (calls.append("job.log"), ([], []))[1]
        TT._progress_runs = lambda d_: (calls.append("progress.json"), [])[1]
        t10 = TT.build("zz-tt-mixlog", d10, NOW)
    finally:
        TT._log_runs, TT._progress_runs = lr0, pr0
    ok(not calls and row(t10, "sound")["state"] == "inside",
       f"a page video with its sound effects in its render: Sound 'inside the render' - job.log / progress.json are not read for it {calls}")


def mk(t, step, ev, pid=1, slept=0.0, **kw):
    """a mark at t whose awake clock says the PC had slept `slept` seconds before it (one start of the PC: BOOT)"""
    return dict({"t": round(t, 3), "step": step, "ev": ev, "pid": pid, "u": round(t - BOOT - slept, 3), "b": BOOT}, **kw)


def tk(t, slept=0.0, pid=1, **kw):
    """a tick of the awake clock (kw: stage=, edge= for app/jobs.py stage())"""
    return mk(t, "clock", "tick", pid=pid, slept=slept, **kw)


def whole(tab):
    return near(tab["busy_s"] + tab["asleep_s"] + tab["gap_s"], tab["wall_s"], 2)


def section13():
    print("13. ONE SLEEP COUNTED ONCE: two records of one step that overlap (the redo, the AI check, transcribe, the agents' plan, the "
          "sound), your approval around a Replace, two steps side by side")
    SL = 30 * 60
    # -- the console's Replacement: studio.review redo writes the ledger's redo start / done around its studio.fetch child, whose
    #    journal line counts the run's WORKING seconds; the PC slept 30 min inside that fetch (50 min 10 s on the clock)
    rs_, fs_, fe_, rd_ = T(90), T(90) + 5, T(40), T(40) + 10
    d = proj("zz-tt-once-redo", {"status": "done", "stage": "join"},
             **{"plan.json": shots(30), "effort.json": {"v": 1, "events": [{"step": "redo", "do": "start", "at": round(rs_, 1)},
                                                                          {"step": "redo", "do": "done", "at": round(rd_, 1)}]}})
    jl(d, TT.TIMES_FILE, [{"what": "fetch", "started": T(150), "ended": T(110), "how": "done", "active": 2400, "n": 30, "done": 30},
                          {"what": "redo of shot(s) 3,4", "started": fs_, "ended": fe_, "how": "done", "active": (fe_ - fs_) - SL, "n": 2,
                           "done": 2}])
    marks(d, [mk(T(200), "video", "start", pid=2), mk(T(150) + 0.01, "turn", "span", pid=7, since=T(150)), tk(T(110) + 0.01, pid=7),
              tk(rs_ + 0.01, pid=5), mk(fs_ + 0.01, "turn", "span", pid=8, since=fs_), tk(fe_ + 0.01, SL, pid=8), tk(rd_ + 0.01, SL, pid=5),
              mk(T(35), "render", "start", pid=9, slept=SL), mk(T(20), "render", "end", pid=9, slept=SL, how="done"),
              mk(T(19), "video", "end", pid=10, slept=SL, how="done")])
    tab = TT.build("zz-tt-once-redo", d, NOW)
    r = row(tab, "replace")
    ok(near(r["secs"], 50 * 60 + 10 - SL, 2) and near(r.get("asleep_s"), SL, 2) and near(tab["asleep_s"], SL, 2) and whole(tab)
       and near(row(tab, "footage")["secs"], 2400) and tab["footage"]["agrees"] is True,
       f"the console's redo (the ledger's redo around its fetch child's journal line, the PC asleep 30 min in the fetch): Replacement "
       f"20 min 10 s + 30 min asleep - never 0 s; the PC asleep 30 min once; FOOTAGE SOURCES still agrees ({TT._row_words(r)}; asleep "
       f"{tab['asleep_s']})")
    # -- the page's AI check: auto_qc's check marks (the studio) around `studio.review agents`, whose split / merge write the ledger's
    #    review events (and their ticks); the PC slept 30 min inside the agents' check
    stg = {"upload": {"status": "done", "started": T(210), "ended": T(200)}, "fetch": {"status": "done", "started": T(200), "ended": T(88)},
           "review": {"status": "done", "started": T(88), "ended": T(88) + 0.1}, "build": {"status": "done", "started": T(87), "ended": T(80)},
           "render": {"status": "done", "started": T(80), "ended": T(60)}, "join": {"status": "done", "started": T(60), "ended": T(58)}}
    d = proj("zz-tt-once-qc", {"status": "done", "stage": "join", "options": {"runner": "page", "sfx": False, "auto_approve": True},
                               "stages": stg}, **{"plan.json": shots(30), "effort.json": {"v": 1, "events": [
                                   {"step": "review", "do": "split", "at": round(T(129), 1)}, {"step": "review", "do": "merge", "at": round(T(91), 1)}]}})
    jl(d, TT.TIMES_FILE, [{"what": "fetch", "started": T(199), "ended": T(131), "how": "done", "active": 68 * 60, "n": 30, "done": 30}])
    marks(d, [tk(T(210), stage="upload", edge="running"), tk(T(200), stage="upload", edge="done"), tk(T(200) + 0.01, stage="fetch", edge="running"),
              mk(T(199) + 0.01, "turn", "span", pid=7, since=T(199)), tk(T(131) + 0.01, pid=7), mk(T(130), "check", "start"),
              tk(T(129) + 0.01, pid=6), tk(T(91) + 0.01, SL, pid=6), mk(T(90), "check", "end", slept=SL, how="done"),
              tk(T(88), SL, stage="fetch", edge="done"), tk(T(88) + 0.01, SL, stage="review", edge="running"),
              tk(T(88) + 0.1, SL, stage="review", edge="done"), tk(T(87), SL, stage="build", edge="running"), tk(T(80), SL, stage="build", edge="done"),
              tk(T(80) + 0.01, SL, stage="render", edge="running"), tk(T(60), SL, stage="render", edge="done"),
              tk(T(60) + 0.01, SL, stage="join", edge="running"), tk(T(58), SL, stage="join", edge="done")])
    tab = TT.build("zz-tt-once-qc", d, NOW)
    r = row(tab, "check")
    ok(near(r["secs"], 600, 2) and near(r.get("asleep_s"), SL, 2) and near(tab["asleep_s"], SL, 2) and whole(tab)
       and near(row(tab, "render")["secs"], 29 * 60, 2),
       f"the page's AI check (auto_qc's marks around the review agents' ledger split -> merge, the PC asleep 30 min): AI check 10 min + "
       f"30 min asleep - never 0 s; the PC asleep once ({TT._row_words(r)}; asleep {tab['asleep_s']})")
    # -- the page's transcribe and its planner-agents plan: the stage (ticks by the studio) around its command's own span (marks)
    stg = {"upload": {"status": "done", "started": T(110), "ended": T(100)},
           "transcribe": {"status": "done", "started": T(100), "ended": T(60)}, "plan": {"status": "done", "started": T(60), "ended": T(20)},
           "fetch": {"status": "running", "started": T(20)}}
    d = proj("zz-tt-once-stage", {"status": "running", "stage": "fetch", "options": {"runner": "page"}, "stages": stg})
    marks(d, [tk(T(110) + 0.01, stage="upload", edge="running"), tk(T(100), stage="upload", edge="done"),
              tk(T(100) + 0.01, stage="transcribe", edge="running"), mk(T(100) + 1, "transcribe", "start", pid=2),
              mk(T(60) - 1, "transcribe", "end", pid=2, slept=SL, how="done"), tk(T(60), SL, stage="transcribe", edge="done"),
              tk(T(60) + 0.01, SL, stage="plan", edge="running"), mk(T(60) + 1, "plan", "start", pid=3, slept=SL, what="planner agents (headless)"),
              mk(T(20) - 1, "plan", "end", pid=3, slept=2 * SL, how="done"), tk(T(20), 2 * SL, stage="plan", edge="done"),
              tk(T(20) + 0.01, 2 * SL, stage="fetch", edge="running")])
    tab = TT.build("zz-tt-once-stage", d, NOW)
    rt, rp = row(tab, "transcribe"), row(tab, "plan")
    ok(near(rt["secs"], 600, 2) and near(rt.get("asleep_s"), SL, 2) and near(rp["secs"], 600, 2) and near(rp.get("asleep_s"), SL, 2)
       and near(tab["asleep_s"], 2 * SL, 3) and whole(tab),
       f"the page's transcribe (its stage around studio.transcribe's span) and planner-agents plan (its stage around plan_agents run's "
       f"marks), 40 min each with 30 min asleep: 10 min each + 30 min asleep - never 0 s; the PC asleep 1 h once "
       f"({TT._row_words(rt)} | {TT._row_words(rp)})")
    # -- the console's sound: the ledger's sound brief -> merge, then gaps -> apply; `sounddesign apply`'s own span inside the latter,
    #    the PC asleep 30 min in the apply
    d = proj("zz-tt-once-sound", {"status": "done", "stage": "join"}, **{"effort.json": {"v": 1, "events": [
        {"step": "sound", "do": "brief", "at": round(T(60), 1)}, {"step": "sound", "do": "merge", "at": round(T(40), 1)},
        {"step": "gaps", "do": "gaps", "at": round(T(39), 1)}, {"step": "gaps", "do": "apply", "at": round(T(5) + 1, 1)}]}})
    marks(d, [mk(T(120), "video", "start", pid=2), mk(T(60) - 1, "sound", "start", pid=3), mk(T(60) - 0.5, "sound", "end", pid=3, how="done"),
              tk(T(60) + 0.01, pid=3), tk(T(40) + 0.01, pid=4), tk(T(39) + 0.01, pid=5), mk(T(35), "sound", "start", pid=6),
              mk(T(5), "sound", "end", pid=6, slept=SL, how="done"), tk(T(5) + 1.01, SL, pid=6), mk(T(4), "video", "end", pid=9, slept=SL, how="done")])
    tab = TT.build("zz-tt-once-sound", d, NOW)
    r = row(tab, "sound")
    ok(near(r["secs"], 20 * 60 + 4 * 60 + 1.5, 3) and near(r.get("asleep_s"), SL, 2) and near(tab["asleep_s"], SL, 2) and whole(tab),
       f"the console's sound (the apply span inside the ledger's gaps -> apply, the PC asleep 30 min in it): Sound 24 min + 30 min asleep "
       f"- never 9 min with 40 min asleep ({TT._row_words(r)})")
    # -- your approval (the page's review, wide) around a Replace whose fetch slept 30 min: the approval keeps its own minutes
    stg = {"upload": {"status": "done", "started": T(300), "ended": T(290)}, "fetch": {"status": "done", "started": T(290), "ended": T(200)},
           "review": {"status": "done", "started": T(200), "ended": T(40)}, "build": {"status": "done", "started": T(40), "ended": T(35)},
           "render": {"status": "done", "started": T(35), "ended": T(20)}, "join": {"status": "done", "started": T(20), "ended": T(18)}}
    d = proj("zz-tt-once-approve", {"status": "done", "stage": "join", "options": {"runner": "page", "sfx": False}, "stages": stg},
             **{"plan.json": shots(20)})
    jl(d, TT.TIMES_FILE, [{"what": "fetch", "started": T(290), "ended": T(200), "how": "done", "active": 5400, "n": 20, "done": 20},
                          {"what": "redo of shot(s) 3,4", "started": T(100), "ended": T(50), "how": "done", "active": 1200, "n": 2, "done": 2}])
    marks(d, [tk(T(300), stage="upload", edge="running"), tk(T(290), stage="upload", edge="done"), tk(T(290) + 0.01, stage="fetch", edge="running"),
              tk(T(200), stage="fetch", edge="done"), tk(T(200) + 0.01, stage="review", edge="running"),
              mk(T(100) + 0.01, "turn", "span", pid=8, since=T(100)), tk(T(50) + 0.01, SL, pid=8), tk(T(40), SL, stage="review", edge="done"),
              tk(T(40) + 0.01, SL, stage="build", edge="running"), tk(T(35), SL, stage="build", edge="done"),
              tk(T(35) + 0.01, SL, stage="render", edge="running"), tk(T(20), SL, stage="render", edge="done"),
              tk(T(20) + 0.01, SL, stage="join", edge="running"), tk(T(18), SL, stage="join", edge="done")])
    tab = TT.build("zz-tt-once-approve", d, NOW)
    ra, rr = row(tab, "approval"), row(tab, "replace")
    ok(near(ra["secs"], 110 * 60, 2) and not ra.get("asleep_s") and near(rr["secs"], 1200, 2) and near(rr.get("asleep_s"), SL, 2)
       and near(tab["asleep_s"], SL, 2) and near(tab.get("approval_s"), 110 * 60, 2) and whole(tab) and tab["footage"]["agrees"] is True,
       f"your approval (160 min) around a Replace whose fetch slept 30 min: approval 1 h 50 (its own minutes, no sleep), Replacement 20 min "
       f"+ 30 min asleep, the PC asleep 30 min once - never 1 h ({TT._row_words(ra)} | {TT._row_words(rr)}; asleep {tab['asleep_s']})")
    # -- two steps side by side (the subject films downloading beside the plan) through ONE sleep: each row its own working time, the
    #    WALL line counts the sleep once (and says the steps ran at the same time)
    d = proj("zz-tt-once-side", {"status": "done", "stage": "join"})
    marks(d, [mk(T(130), "video", "start", pid=2), mk(T(120), "films", "start", pid=3, what="download"), mk(T(110), "plan", "start", pid=4),
              mk(T(70), "plan", "end", pid=4, slept=SL, how="done"), mk(T(60), "films", "end", pid=3, slept=SL, how="done"),
              mk(T(50), "video", "end", pid=5, slept=SL, how="done")])
    tab = TT.build("zz-tt-once-side", d, NOW)
    rf, rp = row(tab, "films"), row(tab, "plan")
    ok(near(rf["secs"], 30 * 60, 2) and near(rp["secs"], 10 * 60, 2) and near(tab["asleep_s"], SL, 2) and near(tab["busy_s"], 30 * 60, 2)
       and whole(tab) and "steps ran at the same time for 10 min 00 s" in "\n".join(TT.lines(tab)),
       f"the films downloading beside the plan through one 30-min sleep: Subject films 30 min, Plan 10 min, the PC asleep 30 min once "
       f"(never 1 h), steps busy 30 min - they ran at the same time for 10 min ({tab['busy_s']}, {tab['asleep_s']})")


def section14():
    print("14. THE OTHER FINISHES AND FLOWS: Fast export, Cloud render, an Autopilot Short, a script with the request, the 'before' note")
    fast = "out__fast__"
    # -- a console video finished by a Fast export to Premiere Pro (40 min): no app.status done follows one
    d = proj("zz-tt-fast", {"status": "running", "stage": "upload"},
             **{fast + "zz-tt-fast_fast_premiere__manifest.json": {"v": 1, "kind": "fast", "seconds": 2390,
                                                                   "stats": {"times": {"build": 300, "total": 2400}}}})
    os.utime(os.path.join(d, "out", "fast", "zz-tt-fast_fast_premiere", "manifest.json"), (T(20), T(20)))
    marks(d, [mk(T(200), "video", "start"), mk(T(190), "plan", "start", pid=2), mk(T(180), "plan", "end", pid=2, how="done")])
    tab = TT.build("zz-tt-fast", d, NOW)
    r, rs = row(tab, "render"), row(tab, "sound")
    ok(near(r["secs"], 2400) and near(r["start"], T(60)) and near(r["end"], T(20)) and r["src"] == ["fast export"] and r["state"] == "done"
       and "the Fast export to Premiere Pro" in TT._row_words(r) and rs["state"] == "inside"
       and TT._row_words(rs).startswith("inside the Fast export") and tab["video"] == "done" and not tab["going"]
       and near(tab["end"], T(20)) and tab["flow"].endswith("finished by its Fast export"),
       f"a console video finished by a Fast export: Render 40 min from its own record (its manifest's seconds up to its last write), "
       f"Sound inside it, the video done at its end - never 'not run' / still being made ({TT._row_words(r)} | {TT._row_words(rs)})")
    # -- a Fast export running now (its lock: '<pid> <start>', this process) / cut off (its process gone, the lock touched 10 min ago) /
    #    stopped with an error (state.json; its start is not recorded)
    d2 = proj("zz-tt-fast-run", {"status": "running", "stage": "upload"}, **{fast + "export.lock": f"{os.getpid()} {T(15):.0f}"})
    d3 = proj("zz-tt-fast-dead", {"status": "running", "stage": "upload"}, **{fast + "export.lock": f"{dead_pid()} {T(40):.0f}"})
    os.utime(os.path.join(d3, "out", "fast", "export.lock"), (T(10), T(10)))
    d4 = proj("zz-tt-fast-err", {"status": "running", "stage": "upload"},
              **{fast + "state.json": {"state": "error", "error": "the graphics of part(s) [2] could not be rendered", "at": T(5)}})
    for dd in (d2, d3, d4):
        marks(dd, [mk(T(200), "video", "start")])
    r2, r3, r4 = (row(TT.build(os.path.basename(dd), dd, NOW), "render") for dd in (d2, d3, d4))
    ok(r2["state"] == "running" and near(r2["secs"], 900, 2) and r3["state"] == "stopped" and near(r3["secs"], 1800, 2)
       and near(r3.get("last_sign"), T(10), 2) and r4["state"] == "no time"
       and "a Fast export stopped at" in TT._row_words(r4) and "could not be rendered" in TT._row_words(r4),
       f"a Fast export running now (its lock): running 15 min; one whose process is gone: 30 min up to its lock's last touch, STOPPED; one "
       f"that stopped with an error: said, its start not recorded ({TT._row_words(r2)} | {TT._row_words(r3)} | {TT._row_words(r4)})")
    # -- a Cloud render: the console's run (out/cloud/run.json started -> ended, then the sound pass); the page's run (--finish), whose
    #    app.status done writes the table BEFORE the run writes its end
    cl = "out__cloud__"
    d5 = proj("zz-tt-cloud", {"status": "done", "stage": "join"},
              **{cl + "run.json": {"state": "done", "started": T(120), "ended": T(60)}, cl + "state.json": {"state": "done", "at": T(60)}})
    marks(d5, [mk(T(200), "video", "start"), mk(T(55), "sound", "start", pid=3), mk(T(50), "sound", "end", pid=3, how="done"),
               mk(T(49), "video", "end", pid=4, how="done")])
    d6 = proj("zz-tt-cloud-page", {"status": "done", "stage": "join"},
              **{cl + "run.json": {"state": "running", "started": T(90), "ended": T(300)},
                 cl + "state.json": {"state": "sound", "pid": os.getpid(), "at": T(4)}})
    marks(d6, [mk(T(200), "video", "start"), mk(T(8), "sound", "start", pid=3), mk(T(3), "sound", "end", pid=3, how="done"),
               mk(T(2), "video", "end", pid=5, how="done")])
    t5, t6 = TT.build("zz-tt-cloud", d5, NOW), TT.build("zz-tt-cloud-page", d6, NOW)
    r5, r6 = row(t5, "render"), row(t6, "render")
    ok(near(r5["secs"], 3600) and r5["src"] == ["cloud render"] and "rented GPU" in TT._row_words(r5) and near(row(t5, "sound")["secs"], 300)
       and r6["state"] == "done" and near(r6["end"], T(2)) and near(r6["secs"], 83 * 60, 2) and not t6["going"] and t6["video"] == "done",
       f"a Cloud render: the console's run 1 h 00 from its own record (never 'not run'); the page's run delivered by its app.status done "
       f"before it wrote its end: done at the video's end, its sound pass its own row ({TT._row_words(r5)} | {TT._row_words(r6)})")
    # -- an Autopilot Short (a plain project: autopilot.json, no job.json): the Shorts engine's steps are not timed here - said so,
    #    never 'not run', and no 'before the time table' note
    runs = os.path.join(TMP, "autopilot", "runs")
    os.makedirs(runs, exist_ok=True)
    json.dump({"id": "run-zz-tt-short", "kind": "shorts", "slug": "zz-tt-short", "stage": "ready", "created": T(60), "ready_at": T(5),
               "kit": {"title": "A short"}, "render": "claude",
               "log": [[T(60), "Short script requested (length measured from the format default)"], [T(50), "Short script ready: A short (45 s)"],
                       [T(49), "render requested in Fact (waits for the Claude console)"], [T(5), "ready to download (finished in the Claude console)"]]},
              open(os.path.join(runs, "run-zz-tt-short.json"), "w", encoding="utf-8"))
    d7 = proj("zz-tt-short", None, **{"autopilot.json": {"run": "run-zz-tt-short", "kit": {"title": "A short"}}})
    t7 = TT.write_table("zz-tt-short", d7) or {}
    txt7 = "\n".join(TT.lines(t7)) if t7 else ""
    eng = [x for x in t7.get("steps") or [] if x["state"] == "engine"]
    ok(t7 and near(row(t7, "script")["secs"], 600) and len(eng) == len(TT.KEYS) - 1 - len(TT.OPTIONAL)
       and all(TT._row_words(x) == "made by the Shorts engine - not timed here" for x in eng) and "not run" not in txt7
       and "before the time table" not in txt7 and "the Shorts engine made the Short then" in txt7 and t7["video"] == "done",
       f"an Autopilot Short: its script timed, every other row 'made by the Shorts engine - not timed here', the gap after the script "
       f"names it, no 'started before the time table' note ({len(eng)} engine rows)")
    # -- a script that came with the request (app.status new --script, HOME's script box, the chat): never 'not run'
    d8 = proj("zz-tt-given", {"status": "done", "stage": "join", "audio": None, "options": {"runner": "claude", "voice": "clone:x"}},
              **{"script.txt": "Hello world."})
    marks(d8, [mk(T(100), "video", "start"), mk(T(99), "voice", "start", pid=2), mk(T(90), "voice", "end", pid=2, how="done"),
               mk(T(10), "video", "end", pid=4, how="done")])
    t8 = TT.build("zz-tt-given", d8, NOW)
    ok(TT._row_words(row(t8, "script")) == "came with the request (not timed here)" and near(row(t8, "voice")["secs"], 540),
       f"a script that came with the request: Script 'came with the request (not timed here)' ({TT._row_words(row(t8, 'script'))})")
    # -- 'this video started before the time table' only for a flow that writes marks and has none (a job.json with no stage tick and
    #    no video mark): a console video with its video mark, a Short, a page video with its ticks - never
    d9 = proj("zz-tt-before", {"status": "done", "stage": "join"})
    marks(d9, [mk(T(30), "render", "start", pid=2), mk(T(20), "render", "end", pid=2, how="done")])
    t9 = TT.build("zz-tt-before", d9, NOW)
    ok(t9.get("unmarked") and "before the time table" in "\n".join(TT.lines(t9)) and not t8.get("unmarked") and not t7.get("unmarked")
       and not tab.get("unmarked") and "before the time table" not in "\n".join(TT.lines(t8)),
       "the 'started before the time table' note: a console video with marks of its steps but no video mark (started before the table) - "
       "yes; one with its video mark, a Short, a Fast export's video - no")


def section15():
    print("15. A VIET DOCUMENTARY, THE SOUND BRIEF BEFORE THE RENDER, A ROW'S COUNTED RUNS, AUTOPILOT'S OWN VOICE-OVER, YTA_TIMETABLE=0")
    # -- a Viet Documentary made in the Claude console (studio.hookdoc): clips = its footage, rushes = its films, edit.json = its plan
    #    (Claude writes it by hand), build + render = its render (80 min) - each with its own span, then the sound pass
    hd_opts = {"runner": "claude", "style": "hookdoc", "voice": "uploaded"}
    d = proj("zz-tt-hd", {"status": "done", "stage": "join", "audio": "in/vo.mp3", "options": hd_opts},
             **{"script.txt": "x", "edit.json": {"vo": "in/vo.mp3", "edit": []}})
    marks(d, [mk(T(300), "video", "start", pid=2),
              mk(T(299), "footage", "start", pid=3, what="hookdoc clips"), mk(T(285), "footage", "end", pid=3, how="done"),
              mk(T(280), "films", "start", pid=4, what="download"), mk(T(260), "films", "end", pid=4, how="done"),
              mk(T(259), "films", "start", pid=5, what="catalog"), mk(T(240), "films", "end", pid=5, how="done"),
              mk(T(200), "render", "start", pid=6, what="hookdoc build"), mk(T(195), "render", "end", pid=6, how="done"),
              mk(T(190), "render", "start", pid=7, what="hookdoc render"), mk(T(115), "render", "end", pid=7, how="done"),
              mk(T(110), "sound", "start", pid=8), mk(T(100), "sound", "end", pid=8, how="done"),
              mk(T(99), "video", "end", pid=9, how="done")])
    tab = TT.build("zz-tt-hd", d, NOW)
    w = {k: TT._row_words(row(tab, k)) for k in ("footage", "plan", "render", "films")}
    ok(near(row(tab, "footage")["secs"], 14 * 60) and "real clips" in w["footage"] and row(tab, "plan")["state"] == "by hand"
       and w["plan"] == "written by Claude (edit.json) - not timed here" and near(row(tab, "render")["secs"], 80 * 60)
       and row(tab, "render")["runs"] == 2 and "build and render (studio.hookdoc)" in w["render"] and near(row(tab, "films")["secs"], 39 * 60)
       and not any("not run" in x for x in w.values()) and whole(tab) and max(g["secs"] for g in tab["gaps"]) < 3600,
       f"a Viet Documentary (studio.hookdoc): Footage = its real clips, Plan 'written by Claude (edit.json)', Render = its build + render "
       f"(80 min) - never 'not run', and no unnamed hour where its render ran ({w['render']})")
    # -- ...while it is made, right after its real clips: its films, edit.json, render and sound come next in ITS order (not yet); it has
    #    no AI check and no replacement (not run)
    d2 = proj("zz-tt-hd-live", {"status": "running", "stage": "upload", "audio": "in/vo.mp3", "options": hd_opts}, **{"script.txt": "x"})
    marks(d2, [mk(T(60), "video", "start", pid=2), mk(T(59), "footage", "start", pid=3, what="hookdoc clips"),
               mk(T(50), "footage", "end", pid=3, how="done")])
    st2 = {k: row(TT.build("zz-tt-hd-live", d2, NOW), k)["state"] for k in ("transcribe", "films", "plan", "check", "replace", "render", "sound")}
    ok(st2 == {"transcribe": "not run", "films": "not yet", "plan": "not yet", "check": "not run", "replace": "not run", "render": "not yet",
               "sound": "not yet"},
       f"...while it is made, after its real clips: Subject films, Plan, Render and Sound 'not yet' (its own order), AI check and "
       f"Replacement 'not run' (none in its flow) ({st2})")
    # -- the console's sound brief, made BEFORE the render (the sound-design skill: the render starts while its designers work): the
    #    table the brief's end writes says Render 'not yet' while the video is made - 'not reached' once it stopped; a step before the
    #    brief with no record: not run
    def brief_first(slug, status):
        dd = proj(slug, {"status": status, "stage": "upload"}, **{"script.txt": "x"})
        marks(dd, [mk(T(200), "video", "start", pid=2), mk(T(199), "voice", "start", pid=3), mk(T(195), "voice", "end", pid=3, how="done"),
                   mk(T(190), "plan", "start", pid=4), mk(T(185), "plan", "end", pid=4, how="done"),
                   mk(T(5), "sound", "start", pid=7), mk(T(4.9), "sound", "end", pid=7, how="done")]
              + ([mk(T(4), "video", "end", pid=8, how="failed: stopped by hand")] if status == "error" else []))
        return TT.write_table(slug, dd) or {"steps": []}
    ta, tb = brief_first("zz-tt-brief", "running"), brief_first("zz-tt-brief-stop", "error")
    ok(row(ta, "render")["state"] == "not yet" and row(ta, "replace")["state"] == "not run" and row(ta, "footage")["state"] == "not run"
       and ta["video"] == "running" and row(tb, "render")["state"] == "not reached" and row(tb, "replace")["state"] == "not run",
       f"the sound brief made before the render: the table written at its end says Render 'not yet' while the video is made ('not "
       f"reached' once it stopped), the steps before the brief with no record 'not run' ({row(ta, 'render')['state']} / "
       f"{row(tb, 'render')['state']})")
    # -- a row starts and ends with its counted runs: a redo's fetch runs the subject films again with nothing to do (0.1 s, hours
    #    after them) - never the Subject films row's end
    d4 = proj("zz-tt-films-end", {"status": "done", "stage": "join"})
    marks(d4, [mk(T(300), "video", "start", pid=2), mk(T(290), "films", "start", pid=3, what="download"),
               mk(T(272), "films", "end", pid=3, how="done"), mk(T(250), "films", "start", pid=4, inner=True),
               mk(T(240), "films", "end", pid=4, how="done"), mk(T(100) + 0.3, "films", "start", pid=5, inner=True),
               mk(T(100) + 0.4, "films", "end", pid=5, how="done"), mk(T(50), "video", "end", pid=6, how="done")])
    r4 = row(TT.build("zz-tt-films-end", d4, NOW), "films")
    ok(near(r4["start"], T(290)) and near(r4["end"], T(240)) and r4["runs"] == 2 and near(r4["secs"], 28 * 60, 2) and r4["state"] == "done",
       f"a row's start / end are its counted runs': a redo's subject films with nothing to do (0.1 s, 2 h 20 later) are not its end "
       f"({TT._hms(r4['start'])} -> {TT._hms(r4['end'])}, {r4['runs']} runs, {TT._row_words(r4)})")
    # -- Autopilot: the member's own voice-over uploaded on the run's card (add_voice: 'your voice-over is in ...') - nothing was spoken:
    #    said on its row, and the gap that waited for it names it; its sound pass around studio.sounddesign (whose marks carry the
    #    awake clock): no 'sleep not known' note there - the script's run (no clock at its ends, nothing inside it) keeps it
    runs = os.path.join(TMP, "autopilot", "runs")
    os.makedirs(runs, exist_ok=True)
    json.dump({"id": "run-zz-tt-own", "slug": "zz-tt-own", "stage": "ready", "created": T(300), "ready_at": T(20), "render": "page",
               "voice": "own", "log": [[T(300), "script requested (10 min, format x)"], [T(280), "script ready: A title"],
                                       [T(200), "your voice-over is in (8.2 min) - render next"],
                                       [T(199), "render requested in Discovery (the studio renders it)"],
                                       [T(60), "render done - sound pass next"], [T(59), "sound pass started (try 1)"],
                                       [T(20), "sound pass done (sound effects + music bed at -14 LUFS) - ready to download"]]},
              open(os.path.join(runs, "run-zz-tt-own.json"), "w", encoding="utf-8"))
    stg = {"upload": {"status": "done", "pct": 100}, "transcribe": {"status": "done", "started": T(198), "ended": T(190)},
           "plan": {"status": "done", "started": T(190), "ended": T(180)}, "fetch": {"status": "done", "started": T(180), "ended": T(100)},
           "build": {"status": "done", "started": T(100), "ended": T(90)}, "render": {"status": "done", "started": T(90), "ended": T(65)},
           "join": {"status": "done", "started": T(65), "ended": T(61)}}
    d5 = proj("zz-tt-own", {"status": "done", "stage": "join", "audio": "voice.mp3", "stages": stg,
                            "options": {"runner": "autopilot", "autopilot": "run-zz-tt-own", "voice": "own", "sound_pass": True}})
    marks(d5, [tk(T(198), stage="transcribe", edge="running"), tk(T(190), stage="transcribe", edge="done"),
               tk(T(190) + 0.01, stage="plan", edge="running"), tk(T(180), stage="plan", edge="done"),
               mk(T(58), "sound", "start", pid=5), mk(T(21), "sound", "end", pid=5, how="done")])
    t5 = TT.build("zz-tt-own", d5, NOW)
    rv, rs = row(t5, "voice"), row(t5, "sound")
    gv = [g for g in t5["gaps"] if g.get("voice_in")]
    ok("your own recording, uploaded on the Autopilot card at" in TT._row_words(rv) and "nothing was spoken" in TT._row_words(rv)
       and len(gv) == 1 and near(gv[0]["voice_in"], T(200)) and "your own voice-over came in at" in TT._gap_words(gv[0]),
       f"Autopilot: the member's own voice-over uploaded on its card - said on its row, and the gap that waited for it names it "
       f"({TT._row_words(rv)})")
    ok(not rs.get("sleep_unknown") and "not known" not in TT._row_words(rs) and near(rs["secs"], 39 * 60, 2)
       and row(t5, "script").get("sleep_unknown") and "not known" in TT._row_words(row(t5, "script")),
       f"...its sound pass around the studio.sounddesign command (whose marks read the awake clock): no 'sleep not known' note - the "
       f"script's run (no clock at its ends, nothing inside it) keeps it ({TT._row_words(rs)})")
    ok(any(x.get("own") for x in TT._ap_runs({"log": [[T(10), "voice-over ready (your own voice-over (you upload it))"]]}))
       and not any(x.get("own") for x in TT._ap_runs({"log": [[T(10), "voice-over ready (Andrew)"]]})),
       "...a ready line naming the member's own voice-over (its label 'your own voice-over (you upload it)') is theirs too - a voice "
       "of the voice list is not")
    # -- YTA_TIMETABLE=0: no TIMES block in app.status check <slug>, and `check` alone is its usage line again (as before the table)
    from app import status as S
    s_proj = S.PROJ
    os.environ["YTA_TIMETABLE"] = "0"
    try:
        S.PROJ = PT
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            S.main(["check", "zz-tt-hd"])
        code = None
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                S.main(["check"])
        except SystemExit as e:
            code = e.code
        out = buf.getvalue()
        ok(TT.check_lines("zz-tt-hd", d) == [] and TT.running_lines(PT) == ["usage: python -m app.status check <slug> ..."]
           and "TIMES (" not in out and out.strip().splitlines()[-1].startswith("VERDICT:")
           and isinstance(code, str) and code.startswith("usage: python -m app.status check <slug>"),
           f"YTA_TIMETABLE=0: app.status check <slug> prints no TIMES block, `check` alone exits with its usage line as before ({code!r})")
    finally:
        os.environ.pop("YTA_TIMETABLE", None)
        S.PROJ = s_proj


SECTIONS = (("1", section1), ("2", section2), ("3", section3), ("4", section4), ("5", section5), ("6", section6), ("7", section7),
            ("8", section8_hooks), ("9", section9), ("10", section10), ("11", section11), ("12", section12), ("13", section13),
            ("14", section14), ("15", section15))
try:
    for name, fn in SECTIONS:
        if not ONLY or name in ONLY:
            try:
                fn()
            except Exception as e:                                  # noqa: BLE001 - a section that crashes is a failed check, the
                import traceback                                    # others still run
                traceback.print_exc(file=sys.stdout)
                ok(False, f"section {name} raised {type(e).__name__}: {str(e)[:200]}")
finally:
    shutil.rmtree(TMP, ignore_errors=True)
    for nm in REAL_NAMES:
        p = os.path.join(REAL, nm)
        if os.path.isdir(p) and nm.startswith("zz-tt-"):
            shutil.rmtree(p, ignore_errors=True)

if FAILED:
    print(f"FAILED: {len(FAILED)} of {N[0]} checks")
    for w in FAILED:
        print("  - " + w[:300])
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
