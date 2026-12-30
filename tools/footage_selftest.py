"""The member's footage choices (studio/footage.py, 2026-11-30): the licence (auto / cc / any) and the matching (exact / fast), saved
once for every next video, with a request's own choice first; a PC with no download proxy puts the community library first; every
finished video says where its footage came from. A member's post: "the search is too literal ... blocked from downloading videos
that are not Creative Commons"; the owner: "the user should have the option about the Creative Commons - it is their setting".

Its own folders only (a temp settings folder, a temp projects folder): never this PC's saved choices, never the network.

  .venv\\Scripts\\python.exe tools\\footage_selftest.py     -> "ALL OK (N checks)" or every failed check
"""
import json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="footage_selftest_")
os.environ["YTA_FOOTAGE_DIR"] = os.path.join(TMP, "footage")          # (before the import: the module reads it once)
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


def read(*p):
    try:
        return open(os.path.join(ROOT, *p), encoding="utf-8").read()
    except OSError:
        return ""


from studio import footage as FP                             # noqa: E402

CWD = os.getcwd()
try:
    # ------------------------------------------------------------ 1. the saved choices
    print("1. the saved choices")
    s = FP.settings()
    ok(s["licence"] == "auto" and s["match"] == "exact" and s["at"] == {}, "nothing saved = today's rules (licence auto, match exact)")
    FP.set_setting("licence", "any", now=1000.0)
    FP.set_setting("matching", "Faster", now=2000.0)
    s = FP.settings()
    ok(s["licence"] == "any" and s["match"] == "fast" and s["at"] == {"licence": 1000.0, "match": 2000.0}, "a choice is saved with its date; plain words work (matching Faster)")
    ok(FP.clean("license", "creative-commons") == ("licence", "cc") and FP.clean("match", "default") == ("match", "exact"), "other spellings land on the saved ones")
    bad = 0
    for k, v in (("licence", "free"), ("match", "sloppy"), ("speed", "fast"), ("licence", "")):
        try:
            FP.clean(k, v)
            bad += k == "licence" and v == ""                  # ("" = back to the default: allowed)
        except ValueError:
            bad += 1
    ok(bad == 4 or FP.clean("licence", "") == ("licence", "auto"), "an unknown setting or value is refused with a plain message")
    json.dump({"licence": "weird", "match": 7}, open(os.path.join(os.environ["YTA_FOOTAGE_DIR"], "settings.json"), "w"))
    ok(FP.settings()["licence"] == "auto" and FP.settings()["match"] == "exact", "a broken settings file reads as the defaults")

    # ------------------------------------------------------------ 2. a request's own choice first
    print("2. a request's own choice wins over the saved one")
    FP.set_setting("licence", "cc"); FP.set_setting("match", "exact")
    ok(FP.licence(job={"options": {}}) == "cc" and FP.matching(job={"options": {}}) == "exact", "no choice in the request: the saved one")
    ok(FP.licence(job={"options": {"license": "any"}}) == "any" and FP.matching(job={"options": {"match": "fast"}}) == "fast", "the request's own choice wins")
    ok(FP.licence(job={"options": {"license": "junk"}}) == "cc", "a junk value in a request = the saved one")
    ok(FP.by("x", "licence", {"options": {"license": "any"}}) == "request" and FP.by("x", "licence", {"options": {}}) == "setting", "who set it is said (request / setting)")
    FP.set_setting("licence", "auto"); FP.set_setting("match", "exact")
    os.remove(os.path.join(os.environ["YTA_FOOTAGE_DIR"], "settings.json"))
    ok(FP.show_lines("x", {"options": {}}) == [], "the defaults print no FOOTAGE line in app.status show")
    ln = FP.show_lines("x", {"options": {"license": "any", "match": "fast"}})
    ok(len(ln) == 2 and ln[0].startswith("FOOTAGE LICENCE:") and "never refuse" in ln[0] and ln[1].startswith("FOOTAGE MATCH:") and "hard misses" in ln[1],
       "every licence + Faster: two lines that tell Claude it is the member's choice (never refuse a clip for its licence; only the hard misses redone)")
    ln = FP.show_lines("x", {"options": {"license": "cc"}})
    ok(len(ln) == 1 and "Creative Commons" in ln[0], "Creative Commons only: its own line")
    ok(all(FP.SAY.get(k) for k in ("any", "cc", "fast")) and "claim" in FP.SAY["any"] and "monetised" in FP.SAY["any"],
       "each non-default choice has its one honest line (every licence: a claim, a block or a strike, monetised or not)")

    # ------------------------------------------------------------ 3. the request options (the page's form, the chat's flags)
    print("3. the request's options")
    from app import reqopts as RO
    g = lambda d: (lambda k: d.get(k))
    ok(RO.footage_licence(g({"license": "cc"})) == "cc" and RO.footage_licence(g({"license": "ANY"})) == "any"
       and RO.footage_licence(g({"license": "auto"})) is None and RO.footage_licence(g({})) is None, "options.license keeps cc and any (auto / nothing = the saved choice)")
    ok(RO.footage_match(g({"match": "fast"})) == "fast" and RO.footage_match(g({"match": "exact"})) == "exact" and RO.footage_match(g({"match": "x"})) is None,
       "options.match keeps exact and fast")
    st = read("app", "status.py")
    ok('ap.add_argument("--footage", choices=("cc", "any", "auto")' in st and 'ap.add_argument("--match", choices=("exact", "fast")' in st
       and '("license", o.footage), ("match", o.match)' in st, "app.status new: --footage cc|any|auto and --match exact|fast reach the request")
    ok('if o.get("license") in ("cc", "any"):' in st and 'if o.get("match") in ("exact", "fast"):' in st, "--like carries both choices over")
    ok("_FP.show_lines(slug, j)" in st and "_FP.done_lines(slug)" in st, "show prints the FOOTAGE lines, done prints FOOTAGE SOURCES and FOOTAGE RIGHTS")

    # ------------------------------------------------------------ 4. the planner, the fetch and the review read the choice
    print("4. the planner, the fetch and the review")
    work = os.path.join(TMP, "work"); os.makedirs(os.path.join(work, "projects", "pj"))
    os.chdir(work)
    json.dump({"options": {}}, open(os.path.join("projects", "pj", "job.json"), "w"))
    from studio import plan_gemini as PG
    ok(PG._licence_choice("pj") == "", "the planner: nothing chosen = its automatic rule")
    FP.set_setting("licence", "any")
    ok(PG._licence_choice("pj") == "any", "the planner reads the member's saved choice (every licence)")
    json.dump({"options": {"license": "cc"}}, open(os.path.join("projects", "pj", "job.json"), "w"))
    ok(PG._licence_choice("pj") == "cc", "...and the request's own choice first (Creative Commons only)")
    FP.set_setting("licence", "auto")
    pg = read("studio", "plan_gemini.py")
    ok('elif _licence_choice(slug) == "any":' in pg and 'plan["any_license_by"] = "the member\'s choice"' in pg,
       "the plan: every licence for every shot when the member chose it (any_license_by says so)")
    fx = read("studio", "fetch.py")
    ok('cx.lic_choice, cx.match = FP.licence(slug, job=_job), FP.matching(slug, job=_job)' in fx
       and 'cx.ccq = lambda q: not (cx.com or cx.lic_choice == "any"' in fx, "the fetch: every licence = no Creative Commons filter on ANY search of the video")
    ok('elif not cx.com and cx.lic_choice == "cc":\n        cx.any_lic = False' in fx.replace("\r\n", "\n"),
       "the fetch: Creative Commons only holds whatever the plan or the style says (never a commentary video: its footage is the work)")
    ok('if fast_n and fast_n <= tries < MAX_TRIES:' in fx and "budget, fast_n = min(budget, float(FP.FAST_BUDGET_S)), max(SHOT_MIN_TRIES, int(FP.FAST_TRIES))" in fx,
       "the fetch: Faster = the shot stops at FAST_TRIES tries / FAST_BUDGET_S seconds, then the same fallbacks (the closest clip, photos, a card)")
    ok("lic = _lic_choice(slug)" in fx and 'if lic == "cc" or (lic != "any" and not plan.get("any_license")):' in fx,
       "the subject's own films follow the choice too (every licence: on; Creative Commons only: off, whatever the plan says)")
    sm = read("studio", "smartlib.py")
    ok('cx.lic_choice = FP.licence(slug, job=_j(os.path.join(root, "job.json"), {}) or {})' in sm and 'cx.ccq = lambda q: not (cx.com or cx.lic_choice == "any"' in sm,
       "the member's own library and the community library read the same choice (their rows' licence test is the fetch's)")
    from studio import fetch as F
    job_any = os.path.join("projects", "pj", "job.json")
    os.chdir(work)
    json.dump({"options": {"license": "any"}}, open(job_any, "w"))
    ok(F._lic_choice("pj") == "any", "the fetch reads the request's own licence choice")
    json.dump({"options": {}}, open(job_any, "w"))
    ok(F._lic_choice("pj") == "", "...and the automatic rule when nothing is chosen")
    ok(FP.FAST_TRIES < F.MAX_TRIES and FP.FAST_BUDGET_S < F.SHOT_BUDGET_S and FP.FAST_TRIES >= F.SHOT_MIN_TRIES,
       f"Faster is really less than exact ({FP.FAST_TRIES} of {F.MAX_TRIES} tries, {FP.FAST_BUDGET_S} of {F.SHOT_BUDGET_S} s) and never under the shot's minimum tries")
    from studio import review as RV
    soft = {"id": 1, "severity": "soft", "route": "redo", "problem": "a similar marina, not the one named", "fix": "the real marina"}
    hard = {"id": 2, "severity": "hard", "route": "redo", "problem": "a presenter talking to the camera", "fix": ""}
    softp = {"id": 3, "severity": "soft", "route": "redo", "problem": "burnt-in captions over the clip", "fix": ""}
    e = {"file": "media/shot_1.mp4", "kind": "video"}
    ok(RV._soft_ok(soft, e) and not RV._soft_ok(hard, e) and not RV._soft_ok(softp, e) and not RV._soft_ok(soft, {"kind": "card"}),
       "the review, Faster matching: a soft miss keeps its clip; a hard one, a soft one that names text / a presenter, and a card never do")
    ok(not RV._near_ok(soft, e), "...which Faster EFFORT alone would redo (it keeps only what the reviewer marked near)")
    json.dump({"options": {"match": "fast"}}, open(os.path.join("projects", "pj", "job.json"), "w"))
    ok(RV._fast_match("pj"), "the review reads the request's Faster matching")
    json.dump({"options": {}}, open(os.path.join("projects", "pj", "job.json"), "w"))
    ok(not RV._fast_match("pj"), "...and exact when nothing says otherwise")
    os.chdir(CWD)

    # ------------------------------------------------------------ 5. no download proxy: the community library first
    print("5. a PC with no download proxy: the community library first")
    from studio import communitylib as CL
    old = {k: os.environ.get(k) for k in ("YTA_COMMUNITY_HOME", "YTA_COMMUNITY_DIR")}
    os.environ["YTA_COMMUNITY_HOME"] = "1"
    ok(CL.home_first() and CL.round_max() == CL.ROUND_MAX_HOME > CL.ROUND_MAX and CL.ask_max_s() == CL.ASK_MAX_S_HOME > CL.ASK_MAX_S,
       f"no proxy: up to {CL.ROUND_MAX_HOME} library downloads a video (not {CL.ROUND_MAX}) and {CL.ASK_MAX_S_HOME} s to ask")
    os.environ["YTA_COMMUNITY_HOME"] = "0"
    ok(not CL.home_first() and CL.round_max() == CL.ROUND_MAX and CL.ask_max_s() == CL.ASK_MAX_S, "with proxies: the limits as before")
    os.environ.pop("YTA_COMMUNITY_HOME")
    os.environ["YTA_COMMUNITY_DIR"] = os.path.join(TMP, "community")
    ok(not CL.home_first(), "a self-test's local store keeps the classic limits, whatever this PC's proxies")
    for k, v in old.items():
        os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    cs = read("studio", "communitylib.py")
    ok("plan.downloads >= plan.cap" in cs and "downloads >= cap" in cs and "timeout=ask_s" in cs and "no download proxy on this PC" in cs,
       "the round uses its own cap and asking time, and says it once in the fetch log")

    # ------------------------------------------------------------ 6. where the footage came from
    print("6. the footage report")
    S = FP.source_of
    ok(S({"platform": "youtube", "file": "media/a.mp4"}) == "YouTube" and S({"platform": "youtube", "query": "community", "community": 5, "file": "m"}) == "community library"
       and S({"platform": "youtube", "lib": 3, "file": "m"}) == "your library" and S({"platform": "wikimedia", "kind": "image", "file": "m.jpg"}) == "photos"
       and S({"platform": "library", "file": "m.mp4"}) == "stock" and S({"platform": "none"}) == "nothing found" and S(None) == "nothing found"
       and S({"platform": "youtube", "license": "any (hand-cut)", "file": "m.mp4"}) == "hand-picked", "each source is named by its kind")
    FP.ROOT = TMP
    pr = os.path.join(TMP, "projects", "rep"); os.makedirs(pr)
    json.dump({"shots": [{"id": i} for i in range(1, 7)]}, open(os.path.join(pr, "plan.json"), "w"))
    json.dump({"1": {"platform": "youtube", "file": "a"}, "2": {"platform": "youtube", "query": "community", "community": 9, "file": "b"},
               "3": {"platform": "openverse", "kind": "image", "file": "c.jpg"}, "4": {"platform": "none"}, "5": {"platform": "youtube", "file": "e"}},
              open(os.path.join(pr, "sources.json"), "w"))
    run_json = os.path.join(pr, "fetch_run.json")
    json.dump({"what": "fetch", "started": 1000.0, "ended": 1000.0 + 42 * 60, "how": "done", "n": 6, "done": 6, "done0": 0}, open(run_json, "w"))
    r = FP.report("rep")
    ok(r["shots"] == 6 and r["by"]["YouTube"] == 2 and r["by"]["community library"] == 1 and r["by"]["photos"] == 1 and r["by"]["nothing found"] == 2 and r["minutes"] == 42.0,
       f"a video's footage counted by source, with its footage step's minutes ({r['by']}, {r['minutes']} min)")
    ln = FP.report_line("rep")
    ok(ln.startswith("FOOTAGE SOURCES: 6 shots in 42 min") and "2 YouTube" in ln and "1 community library" in ln, f"one plain line for the delivery report ({ln[:90]})")
    ok(FP.report_line("no-such") == "", "a video with no footage plan prints nothing")
    # how long the footage step REALLY took (2026-11-30: after a redo of 1 shot a 273-shot video read "273 shots in 1 min")
    json.dump({"what": "redo of shot(s) 3,4", "started": 9000.0, "ended": 9060.0, "how": "done", "n": 2, "done": 2, "done0": 0}, open(run_json, "w"))
    ln = FP.report_line("rep")
    ok(FP.times("rep") == {} and FP.report("rep")["minutes"] is None and ln.startswith("FOOTAGE SOURCES: 6 shots") and " in " not in ln.split(" - ")[0],
       f"a video from before the record whose last run was a redo of 2 shots: no time is said, never the redo's minute ({ln[:70]})")
    json.dump({"what": "fetch", "started": 1000.0, "ended": 4000.0, "how": "stopped: no internet", "n": 6, "done": 3, "done0": 0}, open(run_json, "w"))
    ok(FP.times("rep") == {}, "...nor a last run that did not end well")
    rec = os.path.join(pr, FP.TIMES_FILE)
    with open(rec, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"what": "redo of shot(s) 3,4", "started": 9000.0, "ended": 9060.0, "how": "done", "active": 60, "n": 2, "done0": 0, "proxies": 4}) + "\n")
    ok(FP.times("rep") == {}, "a record that holds only redos (the first fetch ran before it): still no time")
    with open(rec, "w", encoding="utf-8") as fh:
        for row in ({"what": "fetch", "started": 1000.0, "ended": 1000.0 + 9 * 3600, "how": "stopped by hand (Ctrl+C)", "active": 600, "n": 6, "done": 4, "done0": 0, "proxies": 0},
                    "{half a line",
                    {"what": "fetch", "started": 40000.0, "ended": 40300.0, "how": "done", "active": 300, "n": 6, "done": 6, "done0": 4, "proxies": 4},
                    {"what": "redo of shot(s) 3,4", "started": 50000.0, "ended": 50120.0, "how": "done", "active": 120, "n": 2, "done": 2, "done0": 0, "proxies": 4}):
            fh.write((row if isinstance(row, str) else json.dumps(row)) + "\n")
    tm = FP.times("rep")
    ok(tm.get("minutes") == 17.0 and tm.get("runs") == 3 and tm.get("shots") == 6 and tm.get("main") == {"minutes": 10.0, "shots": 6} and tm.get("proxies") == 4,
       f"the record adds every run up - the first fetch, the run that carried on, the redo - on their WORKING seconds (10 + 5 + 2 min; "
       f"the 9 hours the PC slept are not footage time); a broken line is skipped ({tm})")
    ln = FP.report_line("rep")
    ok(ln.startswith("FOOTAGE SOURCES: 6 shots in 17 min (3 runs) on 4 download proxies - "), f"the report line says the time, the runs and the proxies those runs had ({ln[:80]})")
    with open(rec, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"what": "fetch", "started": 1000.0, "ended": 1000.0 + 185 * 60, "how": "done", "active": 185 * 60, "n": 6, "done0": 0, "proxies": 0}) + "\n")
    ln = FP.report_line("rep")
    ok(ln.startswith("FOOTAGE SOURCES: 6 shots in 3 h 05 with no download proxy - "), f"over an hour reads as hours and minutes; a video fetched with no proxy says so ({ln[:70]})")
    ok(FP.dur(42) == "42 min" and FP.dur(59.6) == "1 h 00" and FP.dur(65) == "1 h 05" and FP.dur(0.2) == "1 min", "minutes the way a member reads them")
    # the fetch writes the record itself: one line a run, its working seconds counted between heartbeats
    import contextlib, io, time as _t
    from studio import fetch as F6
    os.makedirs(os.path.join(TMP, "projects", "jr")); os.chdir(TMP)
    json.dump({"shots": [{"id": i} for i in range(1, 46)]}, open(os.path.join("projects", "jr", "plan.json"), "w"))
    clock, real_time = [2_000_000.0], _t.time
    _t.time = lambda: clock[0]
    try:
        J = F6._Journal("jr"); F6._NOW.clear()
        for dt, done in ((0, 0), (30, 5), (30, 9), (2 * 3600, 9), (30, 20), (30, 45)):      # (the 2 hours: the PC asleep)
            clock[0] += dt
            F6._NOW.update(done=done, n=45, doing=f"{done}/45 shots")
            J._beat()
        J.end("done", 0)
        rows = FP.runs("jr")
        ok(len(rows) == 1 and rows[0]["secs"] == 120 and rows[0]["shots"] == 45 and rows[0]["how"] == "done" and isinstance(rows[0]["proxies"], int),
           f"a run that ends writes its line: 120 working seconds of 4 heartbeats, never the 2 hours between two of them ({rows})")
        ok(FP.times("jr").get("minutes") == 2.0 and json.load(open(os.path.join("projects", "jr", F6.RUN_FILE)))["active"] == 120,
           "the video's footage time reads it (2 min, not 2 h 02); fetch_run.json carries the same count")
        json.dump({"pid": os.getpid() + 999999, "what": "fetch", "started": clock[0] + 100, "beat": clock[0] + 700, "active": 540, "n": 45, "done": 30, "done0": 12},
                  open(os.path.join("projects", "jr", F6.RUN_FILE), "w"))
        with contextlib.redirect_stdout(io.StringIO()):
            F6._Journal("jr").last()
        rows = FP.runs("jr")
        ok(len(rows) == 2 and rows[1]["secs"] == 540 and rows[1]["shots"] == 33 and rows[1]["how"].startswith("cut off") and rows[1]["ended"] == clock[0] + 700,
           f"a run that was cut off (no end written) gets its line from the run after it: its time counts too ({rows[1:]})")
        with contextlib.redirect_stdout(io.StringIO()):
            F6._Journal("jr").last()
        ok(len(FP.runs("jr")) == 2, "...written once, however often it is noticed")
    finally:
        _t.time = real_time
        os.chdir(CWD)
    # whose footage it is (the 2026-11-27 takedown: 3 seconds of another creator's upload)
    R = FP.right_of
    ok(R({"platform": "youtube", "license": None, "kind": "video", "file": "a.mp4"}) == "clip"
       and R({"platform": "youtube", "license": "Creative Commons Attribution license (reuse allowed)", "file": "a.mp4"}) == "free"
       and R({"platform": "wikimedia", "license": "CC BY-SA 4.0", "kind": "image", "file": "a.jpg"}) == "free"
       and R({"platform": "wikimedia", "license": "Public domain", "kind": "image", "file": "a.jpg"}) == "free"
       and R({"platform": "web-image", "license": "unknown (any-license mode)", "kind": "image", "file": "a.jpg"}) == "picture"
       and R({"platform": "youtube", "license": "any (hand-cut)", "kind": "video", "file": "a.mp4"}) == "clip"
       and R({"platform": "web", "license": "web screenshot", "kind": "image", "file": "a.png"}) == "page"
       and R({"platform": "library", "file": "a.mp4"}) == "free" and R({"platform": "none"}) == "none",
       "each shot's footage is free-licence, another creator's clip, a picture with no free licence, a page screenshot or nothing")
    json.dump({"shots": [{"id": 1, "start": 0.0}, {"id": 2, "start": 4.0}, {"id": 3, "start": 9.0}, {"id": 4, "start": 12.0}, {"id": 5, "start": 20.0}]},
              open(os.path.join(pr, "plan.json"), "w"))
    json.dump({"1": {"platform": "youtube", "license": None, "kind": "video", "file": "a", "url": "https://youtu.be/AAA", "title": "A film", "channel": "Chan A"},
               "2": {"platform": "youtube", "license": "Creative Commons Attribution license (reuse allowed)", "kind": "video", "file": "b", "url": "https://youtu.be/BBB"},
               "3": {"platform": "web-image", "license": None, "kind": "image", "file": "c.jpg", "url": "https://x.example/c.jpg", "title": "A photo"},
               "4": {"platform": "youtube", "license": None, "kind": "video", "file": "d", "url": "https://youtu.be/AAA", "title": "A film", "channel": "Chan A"},
               "5": {"platform": "wikimedia", "license": "CC BY 4.0", "kind": "image", "file": "e.jpg"}},
              open(os.path.join(pr, "sources.json"), "w"))
    rr = FP.rights("rep")
    ok(rr["clip"] == 2 and rr["picture"] == 1 and rr["free"] == 2 and len(rr["sources"]) == 2 and rr["sources"][0]["url"] == "https://youtu.be/AAA"
       and rr["sources"][0]["secs"] == 12.0 and [x["id"] for x in rr["sources"][0]["shots"]] == [1, 4],
       f"the shots with no free licence are grouped by source, the most seconds on screen first ({[(g['title'], g['secs']) for g in rr['sources']]})")
    rl = FP.rights_line("rep")
    ok(rl.startswith("FOOTAGE RIGHTS: 2 video clips from other creators' uploads and 1 picture of 5 shots carry no free licence") and "claim" in rl
       and "python -m studio.footage rights rep" in rl and "12 s of" in rl, "one honest line for the delivery report, with the command that lists them")
    ok(FP.done_lines("rep")[0].startswith("FOOTAGE SOURCES:") and FP.done_lines("rep")[1].startswith("FOOTAGE RIGHTS:"), "app.status done prints both lines")
    json.dump({"1": {"platform": "wikimedia", "license": "CC BY 4.0", "kind": "image", "file": "e.jpg"}}, open(os.path.join(pr, "sources.json"), "w"))
    json.dump({"shots": [{"id": 1, "start": 0.0}]}, open(os.path.join(pr, "plan.json"), "w"))
    ok(FP.rights_line("rep") == "", "a video made of free-licence footage prints no rights line")
    os.environ["YTA_FOOTAGE_LICENCE"] = "cc"
    ok(FP.licence(job={"options": {"license": "any"}}) == "cc", "YTA_FOOTAGE_LICENCE=cc on ONE command wins (the swap of a few shots for free-licence footage)")
    os.environ.pop("YTA_FOOTAGE_LICENCE")
    FP.ROOT = ROOT

    # ------------------------------------------------------------ 7. the page and its endpoint
    print("7. the page's Footage box")
    from flask import Flask
    from app.footage_api import bp
    app = Flask("footage_selftest"); app.register_blueprint(bp)
    c = app.test_client()
    g1 = c.get("/api/footage").get_json()
    ok(g1["licence"] == "auto" and g1["match"] == "exact" and g1["fast_tries"] == FP.FAST_TRIES and g1["fast_minutes"] == FP.FAST_BUDGET_S // 60, "GET /api/footage: the saved choices + Faster's numbers")
    ok(c.post("/api/footage", json={"licence": "any"}).status_code == 403, "a POST without the page's header is refused")
    H = {"X-Studio": "1"}
    ok(c.post("/api/footage", json={"licence": "any"}, headers={**H, "Origin": "https://evil.example"}).status_code == 403, "...and one from another site")
    p1 = c.post("/api/footage", json={"licence": "any", "match": "fast"}, headers=H)
    ok(p1.status_code == 200 and p1.get_json()["licence"] == "any" and FP.settings()["match"] == "fast", "the page saves both choices")
    ok(c.post("/api/footage", json={"licence": "free"}, headers=H).status_code == 400 and c.post("/api/footage", json={"match": 5}, headers=H).status_code == 400
       and c.post("/api/footage", json={}, headers=H).status_code == 400 and FP.settings()["licence"] == "any", "a bad value changes nothing (400)")
    c.post("/api/footage", json={"licence": "auto", "match": "exact"}, headers=H)
    sv, ix, js = read("app", "server.py"), read("app", "static", "index.html"), read("app", "static", "footagepick.js")
    ok("app.register_blueprint(_footage_bp)" in sv and '"footage.settings",' in sv, "the studio serves it; its POST is a setting (open under the 48-hour update rule)")
    ok(ix.count('<div class="ftgbox"></div>') == 1 and '<script src="/static/footagepick.js"></script>' in ix, "HOME's form has the Footage box once")
    ok("confirm(" not in js and "alert(" not in js and "prompt(" not in js and "margin-left" not in js and "X-Studio" in js, "the box: no browser boxes, logical CSS, the page's own header")
    keys = sorted(set(re.findall(r't[hn]?\("(ftg\.[a-z_.]+)"', js)))
    langs = {lg: json.load(open(os.path.join(ROOT, "app", "static", "i18n", lg + ".json"), encoding="utf-8")) for lg in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
    ok(len(keys) == 18 and all(all(str(d.get(k) or "").strip() for k in keys) for d in langs.values()), f"its {len(keys)} texts are in the 7 language files")
    ok(all("{n}" in d["ftg.match.fast_sub"] and "{m}" in d["ftg.match.fast_sub"] for d in langs.values()), "Faster's numbers are {n} and {m} in every language")
    ok(all("Creative Commons" in d["ftg.lic.any_warn"] for d in langs.values()), "the every-licence line names Creative Commons in every language")

    # ------------------------------------------------------------ 8. the docs and What's new
    print("8. the docs and What's new")
    mv = read(".claude", "skills", "make-video", "SKILL.md")
    ok("## The member's footage choices" in mv and "python -m studio.footage set match fast" in mv and "never refuse or drop a clip for its licence" in mv
       and "No download proxy on this PC" in mv and "FOOTAGE SOURCES" in mv, "make-video: the two choices, whose call it is, the no-proxy rule, the report line")
    ok("FOOTAGE RIGHTS" in mv and "python -m studio.footage rights <slug>" in mv and "YTA_FOOTAGE_LICENCE" in mv and "never hide it" in mv,
       "make-video: whose footage it is - said in the report, the list, how to swap those shots")
    ok(all("Creative" in d["ftg.rights"] and len(d["ftg.rights"]) > 80 for d in langs.values()), "the page's 'whose footage' note is in every language")
    cf = read(".claude", "skills", "chat-first", "SKILL.md")
    ok("python -m studio.footage" in cf and len(cf.split("---", 2)[2]) <= 19000, f"chat-first names the command and stays inside its limit ({len(cf.split('---', 2)[2])})")
    gd = read("app", "static", "guide", "index.html")
    ok("use footage under every licence from now on" in gd and "use faster footage matching from now on" in gd and "the page has no such box" not in gd,
       "the Prompt guide: the two new prompts; the old 'no such box' note is gone")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    i = next((k for k, x in enumerate(wn) if x["id"] == "2026-11-30-footage-choices"), None)
    fix0 = next((k for k, x in enumerate(wn) if x["title"].lower().startswith("fix")), len(wn))
    ok(i is not None and i < fix0 and len(wn[i]["items"]) >= 3 and wn[i].get("try"), "What's new: the entry among the features on top (above every Fix), with its try line")
    sg = json.load(open(os.path.join(ROOT, "library", "suggest.json"), encoding="utf-8"))
    ok(any(f["key"] == "footage_fast" and f.get("used") == "match_fast" for f in sg["features"]), "the suggestions map offers Faster matching to a member who never used it")
    ok(not any("every licence" in (f["say"] + f["why"]).lower() or "any licence" in (f["say"] + f["why"]).lower() for f in sg["features"]),
       "...and never pushes 'every licence' by itself (that risk is the member's own idea)")
    # ------------------------------------------------------------ 9. a slow first fetch MAY adapt - OFF unless YTA_ADAPT=1
    print("9. a slow run can match the Faster way by itself - only with YTA_ADAPT=1 (off: the timed test lost 7 more shots)")
    A = FP.adapt
    ok(A(7, 7 * 90, 100) is None and A(8, 8 * 50, 100) is None and A(8, 8 * 90, 20) is None and A(8, 0, 40) is None and A(8, 720, 0) is None
       and A("x", 1, 1) is None and A(8, 8 * 90, 37) == {"pace": 90.0, "left_min": 56},
       "slow = its OWN pace after 8 shots it searched itself: over 60 working seconds a shot AND more than 40 minutes left at that pace - "
       f"never before 8 shots, never a quick run, never a short rest ({A(8, 8 * 90, 37)})")
    import contextlib as _cl, io as _io, time as _t9
    from studio import fetch as F9, netproxy as NP9
    root9, FP.ROOT = FP.ROOT, TMP                                  # (this section's projects live in the test's own folder)
    os.makedirs(os.path.join(TMP, "projects", "ad"), exist_ok=True)
    json.dump({"options": {"style": "documentary"}}, open(os.path.join(TMP, "projects", "ad", "job.json"), "w"))
    json.dump({"shots": [{"id": i} for i in range(1, 46)]}, open(os.path.join(TMP, "projects", "ad", "plan.json"), "w"))
    json.dump({"options": {"style": "documentary", "match": "exact"}}, open(os.path.join(TMP, "projects", "rq_exact", "job.json"), "w")) \
        if os.makedirs(os.path.join(TMP, "projects", "rq_exact"), exist_ok=True) is None else None
    was = FP.settings()
    try:
        os.remove(FP._file())
    except OSError:
        pass
    never = FP.adapt_ok("ad")
    FP.set_setting("match", "exact")
    chose = FP.adapt_ok("ad")
    os.remove(FP._file())
    ok(never is True and chose is False and FP.adapt_ok("rq_exact") is False,
       "only when the member never chose a matching themselves: a member who chose Exact (the saved setting, or this request's own word) keeps Exact")
    for k in ("licence", "match"):
        if was["at"].get(k):
            FP.set_setting(k, was[k])
    os.chdir(TMP)
    said9, say_was, clock9, real9 = [], NP9.say, [3_000_000.0], _t9.time
    NP9.say = lambda *a: said9.append(" ".join(map(str, a)))
    _t9.time = lambda: clock9[0]
    try:
        def beats(jr, steps):
            for dt, done in steps:
                clock9[0] += dt
                F9._NOW.update(done=done, n=45, doing=f"{done}/45 shots")
                jr._beat()

        J9 = F9._Journal("ad"); F9._NOW.clear(); F9._ADAPT.clear(); F9._ADAPT["ok"] = True
        beats(J9, [(0, 0)] + [(90, k) for k in range(1, 8)])
        early = dict(F9._ADAPT.get("on") or {})
        beats(J9, [(90, 8)])
        on9 = dict(F9._ADAPT.get("on") or {})
        beats(J9, [(90, 9), (90, 10)])
        ok(not early and on9 == {"pace": 90.0, "left_min": 56, "at": 8} and J9.d.get("adapted") == 8 and len(said9) == 1
           and "this run is slow on this PC (90 s a shot" in said9[0] and "matches the Faster way by itself" in said9[0] and "set match exact" in said9[0],
           f"the run's own heartbeat decides, once: at its 8th shot at 90 s a shot with 37 left, the rest matches the Faster way - said in one line ({on9}, {len(said9)} line)")
        with _cl.redirect_stdout(_io.StringIO()):
            J9.end("done", 0)
        line9 = FP.report_line("ad")
        ok(FP.adapted("ad") == 8 and "from shot 8 on the search matched the Faster way by itself" in line9 and "set match exact" in line9,
           "the run's line keeps it, and the footage report says it in plain words (with the way back to the full search)")
        del said9[:]
        J9 = F9._Journal("ad"); F9._NOW.clear(); F9._ADAPT.clear(); F9._ADAPT["ok"] = True
        beats(J9, [(0, 0)] + [(40, k) for k in range(1, 20)])
        quick = not F9._ADAPT.get("on")
        J9 = F9._Journal("ad"); F9._NOW.clear(); F9._ADAPT.clear(); F9._ADAPT["ok"] = False
        beats(J9, [(0, 0)] + [(90, k) for k in range(1, 12)])
        no_ok = not F9._ADAPT.get("on")
        J9 = F9._Journal("ad"); F9._NOW.clear(); F9._ADAPT.clear(); F9._ADAPT["ok"] = True
        beats(J9, [(0, 30)] + [(90, k) for k in range(31, 37)])                       # (a resumed run: 30 shots were there already)
        resumed = not F9._ADAPT.get("on")
        ok(quick and no_ok and resumed and not said9,
           "a quick run never adapts; a run that may not (a redo, a chosen matching, a commentary video) never does; a resumed run counts only the shots it finished itself")
    finally:
        NP9.say, _t9.time = say_was, real9
        F9._ADAPT.clear(); F9._NOW.clear()
        FP.ROOT = root9
        os.chdir(CWD)
    FS = read("studio", "fetch.py")
    ok('_ADAPT["ok"] = bool(redo is None and not retry and not cx.com and cx.match != "fast" and FP.adapt_ok(slug, _job)' in FS
       and 'fast_slow = bool(_ADAPT.get("on")) and getattr(cx, "match", "") != "fast" and not _gta_video(cx)' in FS
       and 'if getattr(cx, "match", "") == "fast" or fast_slow:' in FS and "YTA_NO_ADAPT" not in FS
       and 'and str(netproxy._get("YTA_ADAPT") or "").strip().lower() in ("1", "true", "yes", "on"))' in FS,
       "the fetch: OFF unless YTA_ADAPT=1 (the timed run: 45 min instead of 61, but 14 empty shots instead of 7) - and then only a first fetch may "
       "adapt (never a redo, --retry-missing, a commentary or GTA 6 video, a chosen matching), with the limits the member's own Faster choice gives")
    mv9 = read(".claude", "skills", "make-video", "SKILL.md")
    wn_9 = next(x for x in json.loads(read("library", "whatsnew.json")) if x["id"] == "2026-11-30-slow-run")
    ok("**A slow run keeps its full search" in mv9 and "A slow run adapts by itself" not in mv9 and "14 shots empty instead of 7" in mv9
       and not any("switches by itself" in i for i in wn_9["items"]) and "speeds itself up" not in wn_9["title"] and "BEFORE" not in wn_9["title"],
       "the make-video skill and What's new say it as it is: nothing switches by itself; the time-savers that keep the shots are the question's")
finally:
    os.chdir(CWD)
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
