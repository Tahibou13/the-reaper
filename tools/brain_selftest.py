"""The brain (studio/brain.py, 2026-12-01) - the one place that decides, per video and when each step starts, what runs by itself; the
owner: "full edit or light edit should be interswitchable between videos / the tool should know when to go full during a video and
when to go light if there is a slowdown or something blocking the video's process time" and "whatever is useful for the sourcing and
fast video should be automatic". A dry run, fully offline: a temp projects folder (fake fetch_times.jsonl / fetch_run.json /
estimates), the suggestions' ledger in that temp folder (never projects/.suggest.json), no NVIDIA check, no proxy read, no network.

    .venv\\Scripts\\python.exe tools\\brain_selftest.py      -> "ALL OK (N checks)" or the first failed check

 1. EFFORT - Full by default; Faster by itself only when THIS video's footage step ran slow (its first fetch worked >= max(60 min,
    1.5 x the ESTIMATE's footage minutes) - its own runs left out of this PC's pace) or was blocked (a run cut off, a wait of 10 min
    or more for the internet / YouTube - a wait going on now too -, a download lane YouTube blocked, shots YouTube was skipped for),
    or a long video (150+ shots) on a PC with no NVIDIA card and no download proxy. No pace measured on this PC yet (an NVIDIA PC,
    only this video's own runs - 2026-12-01 review): never slow from the clock alone - its shots at a minute a shot stand in (a
    188-shot first fetch of 70 min: Full), no shot count known: no time rule
 2. decided once per step and recorded (effort.json "brain"): the same footage facts = the same answer (no new decision), new facts =
    a new one, a Faster decision is never taken back by itself; ONE [brain] line when it turns Faster; the member's own choice always
    wins, a request with no choice yet (Autopilot) is never decided, a project with no request at all (hand-made, no job.json) stays
    Full with nothing recorded; a request sent from HOME with the effort box left as it was saves no choice, so the brain decides
    (effortpick.js run in node -> app/reqopts.py); studio.review reads it; the ledger keeps the record; the EFFORT block says the
    decision + the member's override command and never asks
 3. MORE PHOTOS - never chosen + a long video on this PC = on by itself (a Channel Autopilot video too since 2026-12-02 - the owner:
    "switch it on for autopilot too" -, not for commentary, GTA 6, no style, a style the Reaper builds - options.compose /
    composed_style -, a style that keeps its own footage); a 60-second sample answers like the full request it previews (--like), a
    full request whose sample was planned keeps that sample's look; the planner records it in job.json (image_first_by "brain"), and
    the page runner (app/jobs.py brain_kept) keeps that record when it saves an Autopilot job from memory and says it on the plan
    card (the console's planners too: card_detail); the member's off is kept and wins over everything - an Autopilot video the studio
    makes has no per-video choice yet (its BRAIN line says so, image-first refuses it with the real reason); show's MORE PHOTOS line,
    check's BRAIN line (before the VERDICT, never in the render watch, never for another desk's request; an Autopilot video's: more
    photos only, its effort Full)
 4. the BEFORE YOU PLAN question no longer offers more photos (its head says what is on by itself)
 5. the fetch journal keeps the seconds a run waited (fetch_run.json + fetch_times.jsonl "waited") - what the brain reads
 6. the docs: the make-video skill, the batch-queue skill, the chat-first skill (no effort question), CLAUDE.md, next-step.md (under
    3,500 characters); the new files' notices
 7. THE BALANCE (2026-12-02, behind YTA_BALANCE - OFF by default; its own deep test: tools/balance_selftest.py): with the switch off
    (this test's own env file) nothing of the above changes; with it on, the planner's prepare asks the balance instead of more photos
    (recorded, one [brain] line, the BALANCE block in the brief, no more-photos record), check's BRAIN line says it, the page runner
    keeps its record, the ESTIMATE counts clips x c + photos x p; the module text says how the timed A/B runs
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, re, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
with contextlib.suppress(Exception):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="brain_selftest_")
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ["YTA_TASTE_DIR"] = os.path.join(TMP, "taste")            # (show reads the member's taste: a temp one, never this PC's)
os.environ["YTA_SCENEMEM_DIR"] = os.path.join(TMP, "scenemem")
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        os.chdir(ROOT)
        shutil.rmtree(TMP, ignore_errors=True)
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


from studio import netproxy as NP                                 # noqa: E402
NP.ENV_FILE = os.path.join(TMP, ".env")                            # (THE BALANCE's switch - YTA_BALANCE - is read from here: off unless
open(NP.ENV_FILE, "w").write("")                                   #  section 7 turns it on; never this PC's .env)
os.environ.pop("YTA_BALANCE", None)
from app import status as STA                                     # noqa: E402
from studio import brain as B, effort as EF, suggest as SG, plan_gemini as PG   # noqa: E402

PJ = os.path.join(TMP, "projects")
os.makedirs(PJ)
STA.PROJ = PJ
SG.ROOT, SG.PROJ = TMP, PJ                                         # the suggestions' ledger: the temp one (app.status asks it only
SG._CACHE.clear()                                                  # when both folders are the same)
SG.CHECKS["no_gemini"] = lambda c: False                           # (this PC's keys and proxies are never read here)
SG.CHECKS["no_proxy"] = lambda c: True
STA._nvidia = lambda: False                                        # no NVIDIA card (never nvidia-smi here)
STA._procs = lambda slug: []                                       # (check: no process list asked of this PC)
B._proxy = lambda: False                                           # no download proxy on this PC
os.chdir(TMP)                                                      # studio.effort / review read projects/<slug> of the folder they run in
T0 = 1_800_000_000.0


def project(slug, options=None, shots=None, audio=240.0, status="waiting", title="The harbour at night", kind=None, base=None):
    d = os.path.join(base or PJ, slug)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    j = {"id": slug, "slug": slug, "title": title, "status": status, "created": T0, "audio_seconds": audio,
         "options": dict({"style": "documentary", "runner": "claude"}, **(options or {}))}
    if kind:
        j["kind"] = kind
    json.dump(j, open(os.path.join(d, "job.json"), "w", encoding="utf-8"))
    if shots:
        json.dump({"subject": "", "shots": [{"id": i, "kind": "video", "start": i * 4.0} for i in range(1, shots + 1)]},
                  open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
    return d


def row(what="fetch", mins=10.0, how="done", n=30, at=0.0, **kw):
    return dict({"what": what, "started": T0 + at, "ended": T0 + at + mins * 60 + 5, "how": how, "active": round(mins * 60), "n": n,
                 "done": n, "done0": 0}, **kw)


def times(slug, *rows_, base=None):
    with open(os.path.join(base or PJ, slug, "fetch_times.jsonl"), "a", encoding="utf-8") as fh:
        for r in rows_:
            fh.write(json.dumps(r) + "\n")


def run_file(slug, **d):
    json.dump(d, open(os.path.join(PJ, slug, "fetch_run.json"), "w", encoding="utf-8"))


def job(slug):
    return json.load(open(os.path.join(PJ, slug, "job.json"), encoding="utf-8"))


def say_of(fn, *a, **k):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        r = fn(*a, **k)
    return r, b.getvalue()


def run(*args):
    """python -m app.status <args> in this process -> (exit code, its output)"""
    b, code = io.StringIO(), 0
    with contextlib.redirect_stdout(b), contextlib.redirect_stderr(b):
        try:
            STA.main(list(args))
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            if not isinstance(e.code, int) and e.code:
                print(e.code)
    return code, b.getvalue()


HOME_JS = """
const fs = require("fs");
const btn = v => ({dataset: {v}, classList: {toggle() {}}, setAttribute() {}});
const box = {dataset: {k: "cat", kind: "video"}, innerHTML: "", bs: [btn("full"), btn("fast")]};
box.querySelectorAll = s => (s === ".effo button" ? box.bs : []);
global.t = k => k; global.th = k => k; global.window = global;
global.document = {readyState: "complete", head: {appendChild() {}}, getElementById: () => null, createElement: () => ({}),
                   querySelectorAll: s => (s === ".effbox[data-k]" ? [box] : []), addEventListener() {}};
eval(fs.readFileSync(process.argv[2], "utf8"));
const got = []; EffortPick.add({append: (f, v) => got.push([f, v])}, "cat");
console.log(JSON.stringify(got));
"""                                                                  # (HOME's effort box, mounted and never clicked: what Send adds)


def brain_rec(slug):
    return (json.load(open(os.path.join(PJ, slug, "effort.json"), encoding="utf-8")).get("brain") or {}) \
        if os.path.exists(os.path.join(PJ, slug, "effort.json")) else {}


try:
    # ============================================================== 1. EFFORT: Full by default, Faster when THIS video ran slow / blocked
    print("1. effort: Full by default - Faster by itself only when this video's footage step ran slow or was blocked")
    project("pace1")                                               # this PC's pace: one finished 40-shot run at 1.0 min a shot
    times("pace1", row(mins=40, n=40, at=-90000))
    shot_s = STA._shot_s("documentary")[0]
    project("quiet", shots=30)
    e = B.effort("quiet")
    ok(e["effort"] == "full" and e["by"] == "brain" and "no footage run yet" in e["why"] and EF.for_project("quiet", record=False) == "full",
       f"no footage run yet: Full ({e['why']})")
    project("mid", shots=90, audio=90 * shot_s)                    # the ESTIMATE: about 90 shots x 1.0 = 1 h 30 -> slow from 2 h 15
    times("mid", row(mins=120, n=90))
    e1 = B.effort("mid")
    ok(e1["effort"] == "full" and "2 h 00, under 2 h 15" in e1["why"],
       f"a first fetch of 2 h 00 where this PC needs about 1 h 30: under 1.5 x - Full ({e1['why']})")
    shutil.rmtree(os.path.join(PJ, "mid"))                         # (its run would move this PC's pace for the next one)
    project("midslow", shots=90, audio=90 * shot_s)
    times("midslow", row(mins=140, n=90))
    e2 = B.effort("midslow")
    ok(e2["effort"] == "fast" and "2 h 20" in e2["why"] and "1.5 x the 1 h 30 this PC needs for about 90 shots" in e2["why"],
       f"...2 h 20: over 1.5 x the estimate - Faster ({e2['why']})")
    ok(STA._pace()[0] > 1.2 and STA._pace(skip=("midslow",))[0] < 1.2,
       f"this video's OWN slow run is left out of the pace it is measured against (with it: {STA._pace()[0]:.2f} min a shot - "
       f"it would have hidden its own slowness; without: {STA._pace(skip=('midslow',))[0]:.2f})")
    project("small", shots=20, audio=20 * shot_s)                  # 20 min estimated: 1.5 x is 30 min, the floor is an hour
    times("small", row(mins=45, n=20))
    e3 = B.effort("small")
    project("small2", shots=20, audio=20 * shot_s)
    times("small2", row(mins=61, n=20))
    ok(e3["effort"] == "full" and B.effort("small2")["effort"] == "fast" and "an hour or more" in B.effort("small2")["why"],
       "a short video: never slow under an hour of footage work (45 min: Full), an hour or more: Faster")
    project("redos", shots=30)
    times("redos", row(mins=20), row(what="redo of shot(s) 3,4", mins=70, n=2, at=5000))
    ok(B.effort("redos")["effort"] == "full", "only the FIRST fetch (and the runs that carried it on) is timed - a long redo is not")
    cases = {
        "cut": ([row(mins=12, how="cut off - no end written")], {}, "was cut off"),
        "ctrlc": ([row(mins=12, how="stopped by hand (Ctrl+C)")], {}, "was stopped by hand"),
        "net": ([row(mins=20, waited={"net": 900})], {}, "waited 15 min for the internet"),
        "yt": ([row(mins=20, waited={"yt": 720})], {}, "waited 12 min for YouTube"),
        "lane": ([row(mins=20)], {"started": T0, "ended": T0 + 1205, "how": "done", "what": "fetch",
                                  "lanes_out": [{"n": 2, "line": 2, "why": "blocked", "at": T0}]}, "YouTube blocked one of its download lanes"),
        "skip": ([row(mins=20)], {"started": T0, "ended": T0 + 1205, "how": "done", "what": "fetch", "skipped_yt": 3},
                 "YouTube was skipped for 3 of its shots"),
    }
    for slug, (rows_, rf, want) in cases.items():
        project(slug, shots=30)
        times(slug, *rows_)
        if rf:
            run_file(slug, **rf)
        e = B.effort(slug)
        ok(e["effort"] == "fast" and want in e["why"], f"blocked ({slug}): Faster - {e['why']}")
    project("calm", shots=30)
    times("calm", row(mins=20, waited={"net": 300}))
    run_file("calm", started=T0, ended=T0 + 1205, how="done", what="fetch", lanes_out=[{"n": 1, "line": 1, "why": "slow", "at": T0}])
    ok(B.effort("calm")["effort"] == "full",
       "a 5-minute internet wait and a lane set aside for being slow: no block (Full) - the review stays as it is")
    project("live", shots=30)                                      # a run going on now (this process's pid), the internet down 20 min
    hm20 = time.strftime("%H:%M", time.localtime(time.time() - 20 * 60))
    run_file("live", pid=os.getpid(), started=time.time() - 1800, beat=time.time(), what="fetch", active=1500, n=30, done=12,
             net_down=hm20)
    e = B.effort("live")
    ok(e["effort"] == "fast" and "for the internet" in e["why"], f"a wait going on now (a journal from before the waited record) counts "
                                                                 f"from its start - {e['why']}")
    project("long", shots=160)
    e_long = B.effort("long")
    B._proxy = lambda: True
    e_px = B.effort("long")
    B._proxy = lambda: False
    STA._nvidia = lambda: True
    e_gpu = B.effort("long")
    STA._nvidia = lambda: False
    project("long149", shots=149)
    ok(e_long["effort"] == "fast" and "160 shots" in e_long["why"] and e_px["effort"] == "full" and e_gpu["effort"] == "full"
       and B.effort("long149")["effort"] == "full",
       f"a long video (150+ shots) on a PC with no NVIDIA card and no download proxy: Faster ({e_long['why']}); a proxy, an NVIDIA "
       f"card or 149 shots: Full")
    # (2026-12-01 review) no pace measured on this PC yet - an NVIDIA PC before its first measured video, or only this video's own
    # runs on it: no ESTIMATE, and a long first fetch is never slow from the clock alone (its shots at a minute a shot stand in).
    # Each case alone on its own PC: its own projects folder, so no other video's run gives this PC a pace

    def lone(slug, shots, mins, audio, n=None):
        base = os.path.join(TMP, "pc_" + slug)
        os.makedirs(base)
        d = project(slug, shots=shots, audio=audio, base=base)
        times(slug, row(mins=mins, n=shots if n is None else n), base=base)
        real_proj, STA.PROJ = STA.PROJ, base
        try:
            return (STA.footage_est(slug, json.load(open(os.path.join(d, "job.json"), encoding="utf-8")), skip=(slug,))[1],
                    B.effort(slug, root=d))
        finally:
            STA.PROJ = real_proj
    STA._nvidia = lambda: True
    try:
        est188, e188 = lone("nv188", 188, 70, 1500.0)
        _, e300 = lone("nv300", 300, 70, 2400.0)
        _, e50 = lone("nv50", 50, 100, 400.0)
        _, e0 = lone("nvnone", None, 90, None, n=0)
    finally:
        STA._nvidia = lambda: False
    ok(est188 is None and e188["effort"] == "full" and "under 4 h 42" in e188["why"] and e300["effort"] == "full",
       f"an NVIDIA PC with no pace measured yet (no ESTIMATE): a 188-shot first fetch of 1 h 10 is no slow one - Full ({e188['why']}); "
       f"300 shots: Full")
    ok(e50["effort"] == "fast" and "at a minute a shot (no pace measured on this PC yet)" in e50["why"],
       f"...a run slower than that stand-in still is (50 shots, 1 h 40): Faster ({e50['why']})")
    ok(e0["effort"] == "full" and "never slow from the clock alone" in e0["why"],
       f"...no shot count known at all: no time rule - Full ({e0['why']})")

    # ============================================================== 2. once per step, recorded; the member wins; the review reads it
    print("2. decided once per step and recorded - never taken back by itself; the member's choice always wins")
    project("rec", shots=30)
    ok(EF.for_project("rec") == "full" and brain_rec("rec").get("effort", {}).get("effort") == "full"
       and brain_rec("rec")["effort"].get("basis") == "0",
       "a step starts (for_project): the decision is recorded in effort.json \"brain\" with the facts it saw")
    times("rec", row(mins=20))
    ok(EF.for_project("rec") == "full" and len(brain_rec("rec").get("log") or []) == 2 and "20 min" in brain_rec("rec")["effort"]["why"],
       "a footage run since: the next step decides again (Full, its why says the 20 min)")
    real_decide = B._decide
    B._decide = lambda *a: ("fast", "a decision that must never be made")
    try:
        same_ = EF.for_project("rec")
    finally:
        B._decide = real_decide
    ok(same_ == "full", "the same footage facts: the step reads the recorded answer - no new decision (another video finishing, a proxy "
                        "added, nothing flips it)")
    times("rec", row(what="--retry-missing", mins=3, n=4, at=9000, how="stopped by hand (Ctrl+C)"))
    v1, o1 = say_of(EF.for_project, "rec")
    v2, o2 = say_of(EF.for_project, "rec")
    ok(v1 == "fast" and o1.count("[brain]") == 1 and "Faster effort from here, by itself" in o1 and "python -m studio.effort rec full" in o1
       and v2 == "fast" and o2 == "",
       f"a run cut short since: the next step turns Faster and says so in ONE line - once ({o1.strip()[:150]})")
    open(os.path.join(PJ, "rec", "fetch_times.jsonl"), "w", encoding="utf-8").write(json.dumps(row(mins=5)) + "\n")
    ok(EF.for_project("rec") == "fast" and EF.decision("rec")["by"] == "brain",
       "a Faster decision is never taken back by itself, whatever comes after (no flapping)")
    project("mine_full", {"effort": "full"}, shots=30)
    times("mine_full", row(mins=10, how="cut off - no end written"))
    project("mine_fast", {"effort": "fast"}, shots=30)
    ok(EF.for_project("mine_full") == "full" and EF.decision("mine_full")["by"] == "member" and EF.for_project("mine_fast") == "fast"
       and not brain_rec("mine_full") and not brain_rec("mine_fast"),
       "the member's own choice wins (Full on a blocked video stays Full) - and the brain decides nothing for it")
    project("ap", {"autopilot": True, "runner": "autopilot"}, shots=200)
    bl_ap = B.lines("ap")
    ok(EF.for_project("ap") == "full" and EF.decision("ap")["by"] == "none" and not brain_rec("ap") and len(bl_ap) == 1
       and bl_ap[0].startswith("BRAIN: more photos off - planned with the usual mix of clips and photos; a Channel Autopilot video - its "
                               "effort is Full, today's process") and "studio.effort" not in bl_ap[0],
       f"a request with no effort choice yet (Channel Autopilot): Full as today, never decided - its BRAIN line says only its more photos "
       f"(2026-12-02) ({bl_ap[0][:120] if bl_ap else '-'})")
    from studio import review as RV
    project("rv", shots=30)
    times("rv", row(mins=12, how="cut off - no end written"))
    fast_rv, out_rv = say_of(RV._fast, "rv")
    ok(fast_rv is True and "[brain] rv: Faster effort" in out_rv and brain_rec("rv").get("effort", {}).get("effort") == "fast",
       "studio.review reads it when its step starts - that IS the switch in the middle of a video")
    EF.ledger("rv", "review", do="split", agents=2)
    L_rv = json.load(open(os.path.join(PJ, "rv", "effort.json"), encoding="utf-8"))
    ok(L_rv.get("brain", {}).get("effort", {}).get("effort") == "fast" and L_rv["events"][-1]["effort"] == "fast" and L_rv["effort"] == "fast",
       "the ledger keeps the brain's record, and its events say the effort the step ran with")
    project("ledg", shots=30)
    EF.for_project("ledg")                                         # (a step ran Full)
    times("ledg", row(mins=9, how="cut off - no end written"))     # (its footage was cut since - the next step has not started yet)
    EF.ledger("ledg", "redo", do="done", shots=3)
    ev_ = json.load(open(os.path.join(PJ, "ledg", "effort.json"), encoding="utf-8"))["events"][-1]
    peek_ = EF.for_project("ledg", record=False)
    _, said_ = say_of(EF.for_project, "ledg")
    ok(ev_["effort"] == "full" and peek_ == "fast" and "[brain] ledg: Faster" in said_,
       "the ledger's event says the effort its step RAN with (the recorded Full); show / check see what comes next (Faster); the next "
       "step records it")
    os.makedirs(os.path.join(PJ, "rv_p2"))                         # (a render part reads its parent's)
    ok(EF.for_project("rv_p2") == "fast" and not os.path.exists(os.path.join(PJ, "rv_p2", "effort.json")),
       "a render part reads its parent's decision (nothing written into the part)")
    ok(EF.for_project("no_such_project_here") == "full" and not os.path.exists(os.path.join(PJ, "no_such_project_here")),
       "no project: Full, nothing made")
    hm = os.path.join(PJ, "handmade")                              # (2026-12-01 review) a project with no request at all - hand-made (the
    os.makedirs(hm)                                                #  owner's counter videos, launch films): plan.json + runs, no job.json
    json.dump({"shots": [{"id": i, "kind": "video", "start": i * 4.0} for i in range(1, 201)]},
              open(os.path.join(hm, "plan.json"), "w", encoding="utf-8"))
    times("handmade", row(mins=90, n=200), row(what="--retry-missing", mins=12, n=40, at=6000, how="cut off - no end written"))
    STA._nvidia, B._proxy = (lambda: True), (lambda: True)
    try:
        fast_hm, out_hm = say_of(RV._fast, "handmade")
        dec_hm = EF.decision("handmade")
    finally:
        STA._nvidia, B._proxy = (lambda: False), (lambda: False)
    ok(fast_hm is False and dec_hm == {"effort": "full", "by": "none", "why": "no request here - Full, today's process"}
       and "[brain]" not in out_hm and not os.path.exists(os.path.join(hm, "effort.json")) and B.lines("handmade") == [],
       "a project with no request (hand-made: a 200-shot plan, a 90-min first fetch and a cut-off run, no job.json): Full as before the "
       "brain - its review never goes lighter by itself, nothing recorded, no [brain] line")
    # (2026-12-01 review) a request sent from HOME with the effort box left as it was (Full shown, never clicked): what HOME's Send
    # posts - effortpick.js run in node - through the builder /api/upload uses (app/reqopts.py catalog): no effort saved, the brain
    # decides (the box always sent "full" before: the brain never decided for a HOME video)
    node, sent = shutil.which("node"), []
    if node:
        hj = os.path.join(TMP, "home_eff.js")
        with open(hj, "w", encoding="utf-8") as f:
            f.write(HOME_JS)
        r = subprocess.run([node, hj, os.path.join(ROOT, "app", "static", "effortpick.js")], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
        try:
            sent = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            sent = None
    else:
        print("  (node is not installed: effortpick.js is not run here - tools/home_tab_selftest.py runs it)")
    from app import reqopts as RQ
    f_home = {"style": "documentary", "title": "Home video", "format": "long", "auto": "on", "voice": "en-US-GuyNeural",
              "script": "A short test script about the deep sea and its harbours. " * 6}
    f_home.update({k: v for k, v in (sent or [])})
    o_home = RQ.catalog(f_home.get)["opts"]
    project("home", o_home, shots=30)
    times("home", row(mins=12, how="cut off - no end written"))
    d_home = EF.decision("home")
    ok(sent == [] and "effort" not in o_home and d_home["by"] == "brain" and d_home["effort"] == "fast",
       f"a request sent from HOME with the effort box left as it was (Full shown, never clicked): no effort field, nothing saved - the "
       f"brain decides it (here Faster: {d_home['why']})" + (f" - the box sent {sent}" if sent else ""))
    c_, o_ = run("show", "rv")
    eb = o_[o_.index("EFFORT:"):].split("=" * 72)[0] if "EFFORT:" in o_ else ""
    ok(c_ == 0 and eb.startswith("EFFORT: FASTER - decided by itself (the member never chose; studio/brain.py): a footage run of this "
                                 "video was cut off") and '"near"' in eb and "ONE batch, one agent" in eb
       and "python -m studio.effort rv full|fast" in eb and "Never ask the member" in eb and "ASK" not in eb and len(eb.split("\n")[0]) > 200,
       "app.status show's EFFORT block: the decision and its why in ONE line, what Faster changes, the member's override - no question")
    c_, o_ = run("show", "quiet")
    ok("EFFORT: FULL - decided by itself (the member never chose; studio/brain.py): nothing slowed it so far" in o_ and "ASK THE MEMBER" not in o_,
       "...a video nothing slowed: Full, decided by itself, never asked")

    # ============================================================== 3. MORE PHOTOS: on by itself for a long video, the member's no wins
    print("3. more photos: on by itself for a long video when the member never chose - their no always wins")
    project("photo", audio=1500.0)                                 # a 25-min voice-over: about 188 shots
    mins_ = STA.footage_est("photo", job("photo"), skip=("photo",))[1]
    want = f"its footage would take about {STA._hm(mins_)} on this PC"
    p = B.image_first("photo")
    ok(p == {"on": True, "by": "brain", "why": want} and mins_ >= STA.LONG_MIN and "image_first" not in job("photo")["options"],
       f"never chosen + {want}: ON by itself - asking writes nothing")
    project("short", audio=240.0)
    ok(B.image_first("short")["on"] is False and B.image_first("short")["why"].startswith("its footage would take about")
       and B.image_first("short")["why"].endswith(" min on this PC"), f"a short video: off (its why says the time: {B.image_first('short')['why']})")
    offs = {"sample": {"sample": 60}, "nostyle": {"style": None}, "movie": {"style": "movie"},
            "gtastyle": {"style": "gta_guide"}, "stickman": {"style": "stickman_classic"},
            # (2026-12-01 review) the composer puts its style into options.style BEFORE the plan (studio/composer.py change /
            # apply_to): a composed style passes image_first_ok, so the no-style rule alone never saw it - and the compose tick
            "composed": {"style": "documentary", "composed_style": "documentary", "compose": True},
            "composed_only": {"style": "documentary", "composed_style": "documentary"},
            "compose_tick": {"style": "documentary", "compose": True}}
    got = {}
    for k, o in offs.items():
        project(f"p_{k}", o, audio=1500.0)
        got[k] = B.image_first(f"p_{k}")["on"]
    project("p_com", audio=1500.0)
    got["commentary"] = B.image_first("p_com", com=True)["on"]
    real_gta = B._gta
    B._gta = lambda slug, j: True
    got["gta6"] = B.image_first("photo")["on"]
    B._gta = real_gta
    ok(not any(got.values()) and B.image_first("p_composed")["why"] == "a style the Reaper builds for this video (its own measured rhythm)",
       f"never on by itself for a sample with no full request linked, no style (the Reaper builds it), a style the Reaper "
       f"composed (options.style = its id + composed_style) or will compose (the compose tick), a style that keeps its own footage, a "
       f"stickman look, a commentary or a GTA 6 video ({got})")
    # (2026-12-02, the owner: "switch it on for autopilot too") a Channel Autopilot video is decided like any other request: its page job
    # (runner "autopilot", options.autopilot = the run) and a console one (the run's id, runner "claude")
    project("ap_long", {"autopilot": "run-1", "runner": "autopilot"}, audio=1500.0)
    project("ap_console", {"autopilot": "run-2"}, audio=1500.0)
    project("ap_short", {"autopilot": "run-3", "runner": "autopilot"}, audio=240.0)
    project("ap_no", {"autopilot": "run-4", "runner": "autopilot", "image_first": False}, audio=1500.0)
    project("ap_movie", {"autopilot": "run-5", "runner": "autopilot", "style": "movie"}, audio=1500.0)
    pa = B.image_first("ap_long")
    ok(pa == {"on": True, "by": "brain", "why": want} and B.image_first("ap_console")["on"] is True
       and B.image_first("ap_short")["on"] is False and B.image_first("ap_no") == {"on": False, "by": "member", "why": "the member said no"}
       and B.image_first("ap_movie")["on"] is False,
       f"a Channel Autopilot video gets more photos by itself like any long video ({pa['why']}) - its page job and a console one; a short "
       f"one keeps its clips, the request's own no wins, a style that keeps its own footage stays off")
    sink_ap = []
    on_ap = PG.image_first({"id": "documentary", "plan": {}}, {}, job("ap_long")["options"], slug="ap_long", job=job("ap_long"),
                           com=False, log=sink_ap.append)
    o_ap = job("ap_long")["options"]
    ok(on_ap is True and o_ap.get("image_first") is True and o_ap.get("image_first_by") == "brain" and o_ap.get("image_first_why") == want
       and o_ap.get("autopilot") == "run-1" and len(sink_ap) == 1 and "[brain] more photos ON by itself" in sink_ap[0],
       "...the planner of its page job asks the brain: ON, recorded in job.json, said in ONE [brain] line (job.log on the page)")
    from app import jobs as JB
    real_jproj, JB.PROJ = JB.PROJ, PJ
    try:
        mem = {"id": "ap_long", "slug": "ap_long", "options": {"style": "documentary", "runner": "autopilot", "autopilot": "run-1"}}
        look = JB.brain_kept(mem)
        mem_no = {"id": "ap_long", "slug": "ap_long", "options": {"image_first": False, "runner": "autopilot", "autopilot": "run-1"}}
        look_no = JB.brain_kept(mem_no)
        mem_sh = {"id": "ap_short", "slug": "ap_short", "options": {"runner": "autopilot", "autopilot": "run-3"}}
        look_sh = JB.brain_kept(mem_sh)
    finally:
        JB.PROJ = real_jproj
    ok(look == f"more photos, by itself ({want})" and mem["options"].get("image_first") is True
       and mem["options"].get("image_first_by") == "brain" and mem["options"].get("image_first_why") == want
       and look_no == "" and mem_no["options"] == {"image_first": False, "runner": "autopilot", "autopilot": "run-1"}
       and look_sh == "" and "image_first" not in mem_sh["options"],
       f"the page runner keeps the record its planner wrote when it saves the job from memory (app/jobs.py brain_kept) and the plan card "
       f"says it ('{look[:70]}') - never over the member's own no in memory, nothing for a video it left off")
    from inspect import getsource as _gs
    sp_ = _gs(JB.s_plan)
    ok("brain_kept(j)" in sp_ and sp_.index("brain_kept(j)") < sp_.index('stage(j, "plan", detail='),
       "app/jobs.py s_plan keeps the record BEFORE its first save after the plan (the card's detail)")
    ck_ap = STA.check("ap_long")
    bl_ = [x for x in ck_ap if x.startswith("BRAIN")]
    ok(len(bl_) == 1 and bl_[0].startswith(f"BRAIN: more photos on - by itself: {want}; a Channel Autopilot video")
       and ck_ap[-1].startswith("VERDICT:"),
       f"app.status check on an Autopilot video: ONE BRAIN line with its more photos ({bl_[0][:110] if bl_ else '-'})")
    # (2026-12-02 review) the member's word on an Autopilot video: only while it waits for the Claude console - a video the studio
    # makes (queued / running in the page runner, its job saved from memory) has no per-video choice yet: never promised there
    project("ap_q", {"autopilot": "run-6", "runner": "autopilot"}, audio=1500.0, status="queued")
    bl_q = [x for x in STA.check("ap_q") if x.startswith("BRAIN")]
    c_q, o_q = run("image-first", "ap_q", "off")
    ok("the member's own choice always wins: python -m app.status image-first ap_long on|off before the plan" in bl_[0]
       and len(bl_q) == 1 and "Autopilot has no more-photos choice of its own yet" in bl_q[0] and "image-first ap_q on|off" not in bl_q[0]
       and c_q == 1 and "it is queued - image-first is chosen while a request waits for the Claude console" in o_q
       and "planned already" not in o_q and "Autopilot has no more-photos choice of its own yet" in o_q
       and "image_first" not in job("ap_q")["options"],
       "...an Autopilot video the studio makes (queued): its BRAIN line says it decides more photos by itself (no per-video choice yet) "
       "and image-first refuses it with the real reason (no plan yet) - one still waiting for the console takes the member's word")
    ok(PG.card_detail("ap_long", 120) == f"120 shots - more photos, by itself ({want})" and PG.card_detail("ap_short", 30) == "30 shots"
       and PG.card_detail("no_such_request", 5) == "5 shots",
       "the console's planners put the same words on the plan card (studio.plan_gemini card_detail = brain_kept's)")
    import studio.plan_agents as PA_
    src_pg = open(os.path.join(ROOT, "studio", "plan_gemini.py"), encoding="utf-8").read()
    ok("card_detail(_slug," in src_pg[src_pg.index('if __name__ == "__main__":'):] and "PG.card_detail(slug," in _gs(PA_.merge)
       and "card_words(j" in _gs(JB.brain_kept),
       "...plan_gemini's command and the planner agents' merge set that detail (an Autopilot video the console makes says it too)")
    project("p_no", {"image_first": False}, audio=1500.0)
    project("p_yes", {"image_first": True}, audio=240.0)
    ok(B.image_first("p_no") == {"on": False, "by": "member", "why": "the member said no"} and B.image_first("p_yes")["by"] == "member",
       "the member's own choice first: their no stays no on a long video, their yes stays yes on a short one")
    sink = []
    st = {"id": "documentary", "plan": {}}
    on1 = PG.image_first(st, {}, job("photo")["options"], slug="photo", job=job("photo"), com=False, log=sink.append)
    o_ph = job("photo")["options"]
    on2 = PG.image_first(st, {}, o_ph, slug="photo", job=job("photo"), com=False, log=sink.append)
    ok(on1 is True and on2 is True and o_ph.get("image_first") is True and o_ph.get("image_first_by") == "brain"
       and o_ph.get("image_first_why") == want and len(sink) == 1 and "[brain] more photos ON by itself" in sink[0],
       f"the planner asks (plan_gemini.image_first): ON, recorded in job.json (image_first_by brain + its why), said in ONE line - once "
       f"({sink[0][:110] if sink else '-'})")
    ok(PG.image_first({"id": "x", "plan": {"image_first": True}}, {"image_first": True}, {"image_first": False}, slug="p_no") is False
       and PG.image_first(st, {}, job("short")["options"], slug="short", job=job("short")) is False and "image_first" not in job("short")["options"],
       "the member's off beats a style's plan and an old plan.json's yes; a short video: off, nothing written")
    ok(PG.image_first(st, {}, {}, com=True, slug="p_com") is False and "image_first" not in job("p_com")["options"],
       "a commentary plan (the planner's own decision): never on by itself")
    from inspect import getsource
    ok("slug=slug" in getsource(PG.prepare) and "com=com" in getsource(PG.prepare),
       "prepare() - Gemini's plan and the planner agents' split / merge - asks with the video's slug and its commentary decision")
    # (2026-12-01 review) a 60-second sample previews its full video - chat-first makes the full request first (it waits), then the
    # sample --like it: the look the member approves is the look the full video gets
    shots1 = [{"id": 1, "kind": "video", "start": 0.0}]
    project("full_l", audio=1500.0)
    project("samp_l", {"sample": 60, "like": "full_l"}, audio=60.0, title="The harbour at night - 60-second sample")
    project("full_sh", audio=240.0)
    project("samp_sh", {"sample": 60, "like": "full_sh"}, audio=60.0)
    ps, pf = B.image_first("samp_l"), B.image_first("full_l")
    psh = B.image_first("samp_sh")
    ok(pf["on"] is True and ps == {"on": True, "by": "brain", "why": f"like the full video it previews (full_l): {pf['why']}"}
       and psh["on"] is False and psh["why"].startswith("a 60-second sample - like the full video it previews (full_sh): its footage"),
       f"a 60-second sample answers like the full request it previews: more photos when its long full video gets them ({ps['why']}), "
       f"clips when it does not")
    c_, o_s = run("show", "samp_l")
    sink_s = []
    on_s = PG.image_first(st, {}, job("samp_l")["options"], slug="samp_l", job=job("samp_l"), com=False, log=sink_s.append)
    ok(f"MORE PHOTOS: on by itself for this video (like the full video it previews (full_l): " in o_s and on_s is True
       and job("samp_l")["options"].get("image_first_by") == "brain" and len(sink_s) == 1,
       "...show says so before its plan, and its planner records it (job.json image_first_by brain) in one [brain] line")
    json.dump({"image_first": True, "shots": shots1}, open(os.path.join(PJ, "samp_l", "plan.json"), "w", encoding="utf-8"))
    project("full_p", audio=240.0)                                 # (a short full video whose sample the member asked photos for)
    project("samp_p", {"sample": 60, "like": "full_p", "image_first": True}, audio=60.0)
    json.dump({"image_first": True, "shots": shots1}, open(os.path.join(PJ, "samp_p", "plan.json"), "w", encoding="utf-8"))
    want_p = {"on": True, "by": "brain", "why": "like its 60-second sample, planned with more photos"}
    ok(B.image_first("full_l") == want_p and B.image_first("full_p") == want_p,
       "a full request whose 60-second sample was planned with more photos gets them too - also a short one whose sample had the "
       "member's own yes")
    project("full_c", audio=1500.0)                                # a long full request whose sample was planned with clips (before
    project("samp_c", {"sample": 60, "like": "full_c"}, audio=60.0)   # this rule, or the member's no on the sample)
    json.dump({"shots": shots1}, open(os.path.join(PJ, "samp_c", "plan.json"), "w", encoding="utf-8"))
    project("samp_o", {"sample": 60}, audio=60.0)                  # an older sample made first, its full request made --like it after
    json.dump({"shots": shots1}, open(os.path.join(PJ, "samp_o", "plan.json"), "w", encoding="utf-8"))
    project("full_o", {"like": "samp_o"}, audio=1500.0)
    project("full_x", audio=1500.0)                                # ...a sample replaced since (failed / cancelled) shows no look
    project("samp_x", {"sample": 60, "like": "full_x"}, audio=60.0, status="error")
    json.dump({"shots": shots1}, open(os.path.join(PJ, "samp_x", "plan.json"), "w", encoding="utf-8"))
    pc = B.image_first("full_c")
    ok(pc["on"] is False and pc["by"] == "brain" and "planned with clips" in pc["why"] and B.image_first("full_o")["on"] is False
       and PG.image_first(st, {}, job("full_c")["options"], slug="full_c", job=job("full_c")) is False
       and "image_first" not in job("full_c")["options"] and B.image_first("full_x")["on"] is True,
       f"a long full request whose 60-second sample was planned with clips keeps that look - never photos the member never saw "
       f"({pc['why']}); also one made --like its planned sample; a failed sample shows no look")
    c_, o_ = run("show", "photo")                                  # (recorded now - not planned yet: the member may still say no)
    ok(f"MORE PHOTOS: on by itself for this video ({want}) - stills with a slow move where the line allows; back to clips: python -m "
       f"app.status image-first photo off" in o_ and "IMAGE-FIRST: on (the member asked)" not in o_,
       "show: the MORE PHOTOS line with the member's way back - never the member's IMAGE-FIRST line")
    c_off, o_off = run("image-first", "photo", "off")
    c_, o_after = run("show", "photo")
    o_ph = job("photo")["options"]
    ok(c_off == 0 and o_ph.get("image_first") is False and "image_first_by" not in o_ph and "image_first_why" not in o_ph
       and "MORE PHOTOS" not in o_after and "never turned on by itself" in o_off
       and PG.image_first(st, {}, o_ph, slug="photo", job=job("photo")) is False,
       "their no: app.status image-first <slug> off keeps false (the brain's record goes) - no line, and the planner keeps it off")
    run("image-first", "photo", "on")
    c_, o_on = run("show", "photo")
    ok(job("photo")["options"].get("image_first") is True and "image_first_by" not in job("photo")["options"]
       and "IMAGE-FIRST: on (the member asked)" in o_on and "MORE PHOTOS" not in o_on,
       "their yes: the member's own IMAGE-FIRST line")
    project("planned", {"image_first": True, "image_first_by": "brain", "image_first_why": want}, audio=1500.0, status="running")
    json.dump({"image_first": True, "shots": [{"id": 1, "kind": "video", "start": 0.0}]}, open(os.path.join(PJ, "planned", "plan.json"), "w"))
    c_, o_pl = run("show", "planned")
    ok(f"MORE PHOTOS: on by itself for this video ({want}) - stills with a slow move where the line allows" in o_pl
       and "back to clips" not in o_pl,
       "after the plan: the line says it is on by itself (planned so - no way back offered there)")
    ck = STA.check("planned")
    bl = [x for x in ck if x.startswith("BRAIN")]
    ok(len(bl) == 1 and ck[-1].startswith("VERDICT:") and ck.index(bl[0]) < len(ck) - 1 and bl[0].startswith("BRAIN: effort Full")
       and f"more photos on - by itself: {want}" in bl[0] and "effort Full - by itself: nothing slowed it so far" in bl[0]
       and "python -m studio.effort planned full|fast" in bl[0] and "min a shot" not in bl[0] and "RUNNING" not in bl[0],
       f"app.status check: ONE BRAIN line before the VERDICT - effort + why, more photos + why, the member's commands ({bl[0][:160] if bl else '-'})")
    ok(not any(x.startswith("BRAIN") for x in STA.check("planned", [])),
       "...never in the render watch's passes (its check asks for the verdict's kind)")
    project("pod", kind="podcast", audio=1500.0)
    ok(not any(x.startswith("BRAIN") for x in STA.check("pod")), "...and never for another desk's request (a podcast)")
    ok("image_first" not in STA._like_fields("planned")[0] and STA._like_fields("p_no")[0].get("image_first") == "off",
       "--like never copies the brain's own yes as the member's; the member's no goes over")

    # ============================================================== 4. BEFORE YOU PLAN: what only the member can do
    print("4. the BEFORE YOU PLAN question: more photos is no question any more")
    project("lv", audio=1500.0)
    blk = SG.block(SG.LONG, slug="lv", job=job("lv"), record=False, extra={"estimate": "3.1 h"})
    keys = re.findall(r"on yes \[([a-z0-9_]+)\]", "\n".join(blk))
    ok(blk and "image_first" not in keys and "image-first" not in "\n".join(blk) and "more_lanes" in keys
       and "more photos for a long video" in blk[0] and "two clean takes from one clip" in blk[0],
       f"a long video on a PC with no proxy: download lanes are asked, more photos never (on by itself) - the head says so ({keys})")

    # ============================================================== 5. the fetch journal keeps the seconds a run waited
    print("5. the footage journal keeps how long a run waited (for the internet / YouTube) - after the wait too")
    from studio import fetch as F
    import time as _t
    os.makedirs(os.path.join(PJ, "jw"))
    clock, real_time = [T0], _t.time
    _t.time = lambda: clock[0]
    try:
        J = F._Journal("jw")
        F._NOW.clear()
        for dt, wait in ((0, {}), (30, {"net_down": "10:00"}), (30, {"net_down": "10:00"}), (30, {}),
                         (30, {"login_wait": {"since": "10:02", "lanes": "Proxy 1", "until": "10:20"}}), (5000, {"fmt_wait": {"since": "x"}})):
            clock[0] += dt
            for k in ("net_down", "login_wait", "fmt_wait"):
                F._NOW.pop(k, None)
            F._NOW.update(done=3, n=30, doing="3/30 shots", **wait)
            J._beat()
        F._NOW.clear()
        J.end("done", 0)
    finally:
        _t.time = real_time
    fr = json.load(open(os.path.join(PJ, "jw", F.RUN_FILE), encoding="utf-8"))
    rows_jw = [json.loads(x) for x in open(os.path.join(PJ, "jw", F.TIMES_FILE), encoding="utf-8")]
    ok(fr.get("waited") == {"net": 60, "yt": 30} and rows_jw[-1].get("waited") == {"net": 60, "yt": 30} and "net_down" not in fr,
       f"fetch_run.json and the run's fetch_times.jsonl line keep the WORKING seconds it waited (60 for the internet, 30 for a proxy "
       f"login - the PC asleep never counts) after the waits ended ({fr.get('waited')})")
    ok(B._waited(B._runs(os.path.join(PJ, "jw"))) == {"net": 1.0, "yt": 0.5}, "...the brain reads them")

    # ============================================================== 6. the docs + the new files
    print("6. the docs and the new files")
    rd = lambda *p: open(os.path.join(ROOT, *p), encoding="utf-8").read()
    mv, bq, core, nx = (rd(".claude", "skills", "make-video", "SKILL.md"), rd(".claude", "skills", "batch-queue", "SKILL.md"),
                        rd("CLAUDE.md"), rd(".claude", "rules", "next-step.md"))
    eff_sec = mv[mv.index("## Effort: Full vs Faster"):mv.index("## The member's footage choices")]
    long_b = mv[mv.index("- **A long video: BEFORE YOU PLAN**"):].split("\n", 1)[0]
    ok("When the member never chose, the brain decides; Claude never overrides it" in eff_sec and "studio/brain.py" in eff_sec
       and "ASK THE MEMBER" not in eff_sec and "Never change a request's effort yourself" not in mv
       and "app.status image-first <slug> on" not in long_b and "more photos for this long video" in long_b
       and "MORE PHOTOS: on by itself" in mv and "the brain decides it by itself - never asked" in bq,
       "the make-video skill: the brain decides when the member never chose (Claude never overrides it), more photos on by itself, the "
       "BEFORE YOU PLAN bullet asks only what the member can do; the batch-queue skill asks no effort either")
    ok("no choice saved = decided by itself" in core and "ask the member once" not in core and len(nx) < 3500,
       f"CLAUDE.md's EFFORT line says it is decided by itself; next-step.md stays small ({len(nx)} characters)")
    img_b = mv[mv.index("- **More photos, fewer clips (image-first)**"):].split("\n", 1)[0]
    ok("the box left as it was saves no choice" in eff_sec and "HOME's box never clicked" in eff_sec
       and "no pace measured on this PC yet: its shots at a minute a shot stand in" in eff_sec
       and "a style the Reaper builds" in img_b and "a 60-second sample answers like the full request it previews" in img_b
       and "never for a sample" not in img_b,
       "(2026-12-01 review) the make-video skill: HOME's box left as it was saves no choice (the brain decides), a PC with no pace "
       "yet is never slow from the clock alone; more photos: never for a style the Reaper builds, a sample answers like its full "
       "request and a full request keeps its planned sample's look")
    wn = json.loads(rd("library", "whatsnew.json"))
    wids = [e.get("id") for e in wn]
    fix0 = min([i for i, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))] or [len(wn)])
    wap = wn[wids.index("2026-12-02-autopilot-photos")] if "2026-12-02-autopilot-photos" in wids else {}
    ok("Channel Autopilot's videos too" in img_b and "never for Autopilot" not in mv
       and wap and wids.count(wap["id"]) == 1 and wids.index(wap["id"]) < fix0 and not wap["title"].startswith("Fix")
       and "Autopilot" in wap["title"] and len(wap["items"]) >= 3 and wap.get("try")
       and not any(w in json.dumps(wap) for w in ("brain.py", "image_first", "job.json", "options.")),
       "(2026-12-02) the make-video skill no longer leaves Autopilot out of more photos, and What's new has one feature entry in "
       "member words, among the features above the Fix block")
    cf = rd(".claude", "skills", "chat-first", "SKILL.md")
    asks = cf[cf.index("- Each choice ONCE per request"):cf.index("- Footage licence + matching")]
    rq3 = next((x for x in cf.splitlines() if x.startswith("3. **The request:**")), "")
    ok("Full (recommended) / Faster" not in cf and "  - never the effort (decided by itself);" in asks
       and "`--effort full|fast` only on their words" in rq3 and "`--effort full|fast`, `--rules" not in rq3
       and "- the voice, sound, effort (by itself unless they chose)," in cf and "asks once, at its start" not in cf,
       "(2026-12-01 review) the chat-first skill asks no effort any more: never among its reply buttons, `--effort` only on the "
       "member's own words, What I understood says it is decided by itself, no 'asks once, at its start' left for a batch")
    line1 = open(os.path.join(ROOT, "studio", "ownshot.py"), encoding="utf-8").readline()
    src = open(os.path.join(ROOT, "studio", "brain.py"), encoding="utf-8").read()
    doc_end = src.index('"""', src.index('"""') + 3) + 3           # (2026-12-02: THE BALANCE's module text made the docstring longer -
    ok(src.startswith(line1) and "from yta_license import require as _yta_require; _yta_require()" in src[doc_end:doc_end + 400]
       and src.index('"""') < src.index("_yta_require()"),       #  the gate is checked right after it, wherever it ends)
       "studio/brain.py: the licence notice on line 1, its docstring, then the licence gate")
    lone = [f for f in ("studio/brain.py", "tools/brain_selftest.py")
            if open(os.path.join(ROOT, f), "rb").read().count(b"\n") != open(os.path.join(ROOT, f), "rb").read().count(b"\r\n")]
    ok(not lone, f"the new files keep CRLF line ends {lone}")

    # ============================================================== 7. THE BALANCE (behind YTA_BALANCE - OFF by default)
    print("7. the balance: off by default - nothing above changes; on, it replaces more photos (tools/balance_selftest.py: the rest)")
    project("bl_long", audio=1500.0)
    ok(not B.balance_on() and B.balance("bl_long")["on"] is False and B.lines("bl_long")[0].count("more photos on - by itself") == 1
       and STA.footage_est("bl_long", job("bl_long")) == STA.footage_est("bl_long", job("bl_long"), plain=True),
       "the switch off (this test's env file has no YTA_BALANCE line): no balance, the BRAIN line and the ESTIMATE as today")
    open(NP.ENV_FILE, "w").write("YTA_BALANCE=1\n")
    try:
        sents_ = ["The harbour wakes before dawn.", "Cranes lift the first containers.", "The pilot boat races out.",
                  "A tanker turns in the channel."] * 30
        ws_ = [{"w": w, "s": round(i * 0.45, 2), "e": round(i * 0.45 + 0.35, 2)} for i, w in enumerate(" ".join(sents_).split())]
        project("bl_plan", audio=1500.0)
        json.dump({"duration": ws_[-1]["e"] + 0.5, "words": ws_}, open(os.path.join(PJ, "bl_plan", "words.json"), "w", encoding="utf-8"))
        sink7 = []
        P7 = PG.prepare("bl_plan", "documentary", "Harbour", log=sink7.append)
        o7 = job("bl_plan")["options"]
        bl7 = [x for x in sink7 if x.startswith("[brain] the balance")]
        ok(B.balance_on() and isinstance(P7.get("balance"), dict) and P7["image_first"] is False and "image_first" not in o7
           and isinstance(o7.get("balance"), dict) and o7["balance"]["clips"] == P7["balance"]["clips"] and len(bl7) == 1
           and not any("[brain] more photos ON" in x for x in sink7) and "THE BALANCE (this video on this PC" in P7["prompt"],
           f"the switch on: the planner's prepare asks the balance INSTEAD of more photos - recorded, ONE [brain] line, the BALANCE "
           f"block in the brief ({bl7[0][:120] if bl7 else '-'})")
        ck7 = [x for x in STA.check("bl_plan") if x.startswith("BRAIN")]
        bk7 = STA.balance_kinds("bl_plan", job("bl_plan"))
        ok(len(ck7) == 1 and "the balance (YTA_BALANCE) - clips on " in ck7[0] and "more photos" not in ck7[0]
           and bk7 and abs(bk7["minutes"] - (bk7["clips"] * bk7["c"] + bk7["photos"] * bk7["p"]) / 60.0) < 0.01,
           "...check's BRAIN line says the balance, the ESTIMATE = clips x c + photos x p")
        from app import jobs as JB7
        real7, JB7.PROJ = JB7.PROJ, PJ
        try:
            mem7 = {"id": "bl_plan", "slug": "bl_plan", "options": {"style": "documentary", "runner": "autopilot", "autopilot": "r7"}}
            JB7.brain_kept(mem7)
        finally:
            JB7.PROJ = real7
        ok(mem7["options"].get("balance", {}).get("clips") == o7["balance"]["clips"],
           "...the page runner (Channel Autopilot's page job) keeps the balance's record when it saves the job from memory")
    finally:
        open(NP.ENV_FILE, "w").write("")
    head7 = src[:src.index("import os as _yo")]
    ok(not B.balance_on() and "THE BALANCE (2026-12-02, behind ONE switch: YTA_BALANCE - OFF by default" in head7
       and "THE TIMED A/B" in head7 and "- **The balance (2026-12-02) - OFF, behind ONE switch `YTA_BALANCE`" in mv,
       "the module text and the make-video skill say what the balance does and how the owner's timed A/B runs it")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"ALL OK ({N[0]} checks)")
