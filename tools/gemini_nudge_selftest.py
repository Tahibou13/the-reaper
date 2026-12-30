"""A Gemini key before a long video (2026-11-28, the token audit's S6 - item 5 of the token savers handoff): without a key a video is
planned by Claude's planner agents (about 30-45 min for a 10-minute video, and much more of the member's Claude plan) instead of
Gemini (about 4 min). Main asked for the key at the first contact, in the BEFORE YOU PLAN question only when a video's footage
would take an hour or more here (2026-11-30), and in a finished video's NEXT STEP - after the planner agents had planned it. Now
ONE plain line per video, said once, before its plan: the BEFORE YOU PLAN question's offer, else at `app.status start` (the
request's start check), else at the plan step (`python -m studio.plan_gemini`'s no-key exit). Fully offline: a temp .env with
no key (its empty lines beat any key in the environment), a temp key-state folder (YTA_GEMKEYS_ENV / YTA_GEMKEYS_DIR, also for the
subprocess - YTA_GEMKEYS_OFFLINE=1: it never reaches Google), a temp projects/ folder and user_styles/ folder, a stand-in Claude
Code folder, the suggestion ledger in the temp projects/ (YTA_SUGGEST_PROJECTS - never this studio's own
projects/.suggest.json); a made-up key shape only ("AIzaFAKE..."), never a real key.

  .venv\\Scripts\\python.exe tools\\gemini_nudge_selftest.py      -> "ALL OK (N checks)" or the first failed check

1 studio.gemkeys plan_nudge: the line (the minutes, 30-45 min against about 4, once, one plain line, the Gemini keys box, never in
  the chat, go on meanwhile, a batch queue once) - '' with a key saved, under 3 minutes, an unknown length, a sample, a video
  already nudged; the plan step's words (plan_gemini <slug> again); saved() reads no key value into any line
2 app.status start: the line ONCE per video (job.json "gemini_nudge"; a start again says nothing), before start's own last line;
  a script request's length from its words; nothing for a short video, a sample, a video already planned, a stickman or
  hand-built style, a drawn look, or with a key saved
3 the plan step: python -m studio.plan_gemini with no key = its one "can't plan now" line + the ONE GEMINI KEY line (plan_gemini
  again once the key is saved), exit 3, job.json marked; run again, or a video start already nudged: no second line
4 the batch queue (said once at its start) and What's new (one entry among the features, plain words) - and the number: the
  Gemini lines a 3-minute-or-longer no-key video gets before its plan - before: 0 unless its footage would take an hour or more
  here (then 1: BEFORE YOU PLAN), its done could offer the key after the planner agents; now exactly 1, never a 2nd
5 never twice, never against the member's answer (2026-12-02): a video whose BEFORE YOU PLAN question (app.status show) offered
  the free key has had its one Gemini line - start and the plan step say nothing; the member's no to that offer (the suggestion
  ledger: one no = quiet for 10 finishes and 14 days, a second = for good, "later" = its days, suggestions off) is their no to
  the line too, and the line says how a no is remembered; a ledger of another projects folder is never read; job.json's mark is
  checked and set under the job file's own lock (the lock the progress bar takes) - by the plan step too
6 one Gemini line per video (2026-12-02 review): a video told at its start is never offered the key again by its done's NEXT STEP
  (the map's "told": job.json gemini_nudge - main's ONE ADVICE, ONCE A VIDEO; no check of its own), a video never told keeps
  the offer, and so does a moment with no video (an update); the BEFORE YOU PLAN question asked again for the same video
  leaves the key out; the member's pass-over of the key on that question ("No, make it as it is" = said none, a skip) keeps the
  line quiet until the question's own turn brings it back, never after SKIP_EVER; studio.suggest declined() and the question's
  own rule agree on every no / later / pass-over state (one place for the numbers)
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, io, json, os, shutil, subprocess, sys, tempfile, time  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
with contextlib.suppress(Exception):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TMP = tempfile.mkdtemp(prefix="gemini_nudge_selftest_")
for _k in list(os.environ):
    if _k.startswith("GEMINI_API_KEY"):
        os.environ.pop(_k)                                     # (the member's own keys never reach the dry run)
ENV, STATE, USTY = os.path.join(TMP, ".env"), os.path.join(TMP, "state"), os.path.join(TMP, "user_styles")
os.environ.update(YTA_GEMKEYS_ENV=ENV, YTA_GEMKEYS_DIR=STATE, YTA_USER_STYLES=USTY, YTA_NO_AUTOPILOT="1",
                  CLAUDE_CONFIG_DIR=os.path.join(TMP, "claude_home"), YTA_SUGGEST_PROJECTS=os.path.join(TMP, "projects"))
from studio import gemkeys as GK  # noqa: E402

NOKEY = "".join(f"{n}=\n" for n in GK.NAMES)                    # (empty lines: a key python-dotenv put in the environment never counts)
FAKE = "AIzaFAKEnudge" + "k9" * 13                              # a made-up key shape - never a real key
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


def env(text):
    with open(ENV, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    GK._ENV.update(sig=None, vals={})


def out_of(fn, *a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            fn(*a)
        except SystemExit as e:
            if e.code not in (None, 0):
                print(f"EXIT: {e.code}")
    return b.getvalue()


def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read().replace("\r\n", "\n")


env(NOKEY)
try:
    # ================================================================ 1. plan_nudge
    print("1. studio.gemkeys plan_nudge: the ONE line of a long video with no key - and when it says nothing")
    ok(not GK.saved(), "no key saved (the temp .env's empty lines)")
    ln = GK.plan_nudge(600.0, {"options": {}})
    ok(ln.startswith("GEMINI KEY: none saved - this 10-minute video would be planned by Claude's planner agents")
       and "about 30-45 min for a 10-minute video" in ln and "instead of Gemini (about 4 min)" in ln
       and "Say it ONCE, in one plain line" in ln and "python -m app.open --pane --at gemini-keys" in ln
       and "never in the chat" in ln and "go on with the video meanwhile, never wait for it" in ln
       and "They want none: python -m studio.suggest said gemini_key no - a no is remembered." in ln
       and ln.endswith("A batch queue: once, at its start"),
       "the line: the minutes, 30-45 min against about 4, once in one plain line, the Gemini keys box (never in the chat), go on "
       "meanwhile, how their no is remembered, a batch queue once")
    ok(GK.plan_nudge(179, {}) == "" and GK.plan_nudge(None, {}) == "" and GK.plan_nudge(True, {}) == ""
       and GK.plan_nudge(600, {"options": {"sample": True}}) == "" and GK.plan_nudge(600, {GK.NUDGE_KEY: 1.0}) == "",
       "nothing under 3 minutes, for an unknown length, a 60-second sample or a video already nudged")
    lp = GK.plan_nudge(1260, {}, slug="gn_x")
    ok("this 21-minute video" in lp and "a key saved now = python -m studio.plan_gemini gn_x again (about 4 min), else the planner "
       "agents above" in lp and "never wait" not in lp, "the plan step's words: plan_gemini again once the key is saved, else the agents")
    env(NOKEY.replace("GEMINI_API_KEY=\n", f"GEMINI_API_KEY={FAKE}\n", 1))
    ok(GK.saved() and GK.plan_nudge(600, {}) == "" and GK.plan_nudge(600, {}, slug="gn_x") == "",
       "a key saved: no line, at the start or the plan step")
    env(NOKEY.replace("GEMINI_API_KEY_3=\n", "GEMINI_API_KEY_3=your_gemini_api_key_here\n"))
    ok(not GK.saved() and GK.plan_nudge(600, {}), "setup's placeholder line is no key: the line")
    env(NOKEY)
    # ================================================================ 2. app.status start
    print("2. app.status start: the line ONCE per video - never for a video that is not planned by the planner")
    from app import status as STA                              # noqa: E402
    import yta_license as YL                                   # noqa: E402
    from studio import renderer as RR                          # noqa: E402
    PROJ = os.path.join(TMP, "projects")
    os.makedirs(PROJ)
    STA.PROJ = PROJ
    keep_us, keep_rr = YL.update_stop, RR.ensure
    YL.update_stop = lambda *a, **k: None
    RR.ensure = lambda *a, **k: {"state": "ok", "line": ""}

    def project(slug, style="documentary", **kw):
        d = os.path.join(PROJ, slug)
        os.makedirs(d, exist_ok=True)
        j = {"id": slug, "slug": slug, "title": slug, "created": time.time(), "status": "waiting",
             "options": {"style": style, "accent": "#F5A524", "captions": False, "runner": "claude", **kw.pop("options", {})},
             "stages": {}}
        j.update(kw)
        json.dump(j, open(os.path.join(d, "job.json"), "w", encoding="utf-8"))
        return d

    def jl(slug):
        return json.load(open(os.path.join(PROJ, slug, "job.json"), encoding="utf-8"))

    def gk_lines(text):
        return [x for x in text.splitlines() if x.startswith("GEMINI KEY:")]

    try:
        project("gn_long", audio_seconds=600.0)
        o1 = out_of(STA.main, ["start", "gn_long"])
        g1 = gk_lines(o1)
        lines1 = [x for x in o1.splitlines() if x.strip()]
        ok(len(g1) == 1 and "this 10-minute video" in g1[0] and lines1[-1].startswith("gn_long running") and FAKE not in o1,
           f"a 10-minute voice-over, no key: start says the line once, before its own last line ({g1[:1]})")
        n1 = jl("gn_long").get(GK.NUDGE_KEY)
        ok(isinstance(n1, (int, float)) and abs(n1 - time.time()) < 120 and jl("gn_long").get("status") == "running",
           "job.json keeps when it was said (gemini_nudge) - the start itself as before")
        o2 = out_of(STA.main, ["start", "gn_long"])
        ok(not gk_lines(o2) and jl("gn_long").get(GK.NUDGE_KEY) == n1, "a start again (after a stop): nothing - once per video")
        d = project("gn_script")
        open(os.path.join(d, "script.txt"), "w", encoding="utf-8").write(" ".join(["word"] * 1500))
        ok(any("this 10-minute video" in x for x in gk_lines(out_of(STA.main, ["start", "gn_script"]))),
           "a script request: its length from its words (1,500 words = 10 minutes)")
        quiet = []
        project("gn_short", audio_seconds=120.0)
        project("gn_sample", audio_seconds=600.0, options={"sample": True})
        project("gn_planned", audio_seconds=600.0)
        json.dump({"shots": []}, open(os.path.join(PROJ, "gn_planned", "plan.json"), "w", encoding="utf-8"))
        project("gn_stick", style="stickman_classic", audio_seconds=600.0)
        project("gn_hand", style="hookdoc", audio_seconds=600.0)
        os.makedirs(os.path.join(USTY, "gn_look_style"))
        json.dump({"id": "gn_look_style", "format": "stickman", "status": "ready"},
                  open(os.path.join(USTY, "gn_look_style", "request.json"), "w", encoding="utf-8"))
        project("gn_look", style="gn_look_style", audio_seconds=600.0)
        for s_ in ("gn_short", "gn_sample", "gn_planned", "gn_stick", "gn_hand", "gn_look"):
            o_ = out_of(STA.main, ["start", s_])
            if gk_lines(o_) or GK.NUDGE_KEY in jl(s_):
                quiet.append(s_)
        ok(not quiet, f"no line (and no mark) for a 2-minute video, a sample, a video already planned, a stickman style, the "
                      f"hand-built Viet Documentary, a member's drawn look ({quiet})")
        env(NOKEY.replace("GEMINI_API_KEY_2=\n", f"GEMINI_API_KEY_2={FAKE}\n"))
        project("gn_keyed", audio_seconds=600.0)
        ok(not gk_lines(out_of(STA.main, ["start", "gn_keyed"])) and GK.NUDGE_KEY not in jl("gn_keyed"),
           "a key saved (Key 2 too): no line")
        env(NOKEY)
    finally:
        YL.update_stop, RR.ensure = keep_us, keep_rr
    # ================================================================ 3. the plan step
    print("3. the plan step: python -m studio.plan_gemini with no key - its one line, then the ONE GEMINI KEY line")
    words, t = [], 0.0
    for i in range(100):
        for w in f"Sentence {i} about the harbour boats.".split():           # (6 words a second each: 600 s, 10 minutes)
            words.append({"w": w, "s": round(t, 2), "e": round(t + 0.8, 2)}); t += 1.0
    for s_ in ("gn_plan", "gn_plan_told"):
        d = project(s_, **({GK.NUDGE_KEY: 1.0} if s_ == "gn_plan_told" else {}))
        json.dump({"duration": round(t, 2), "words": words}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    child = {**os.environ, "PYTHONPATH": ROOT, "YTA_GEMKEYS_OFFLINE": "1", "PYTHONIOENCODING": "utf-8"}

    def plan(slug):
        cp = subprocess.run([sys.executable, "-m", "studio.plan_gemini", slug], capture_output=True, text=True, encoding="utf-8",
                            errors="replace", env=child, cwd=TMP, timeout=300)
        return cp.returncode, cp.stdout, cp.stderr

    rc, so, se = plan("gn_plan")
    cant = [x for x in so.splitlines() if x.startswith("[plan] Gemini can't plan now:")]
    g3 = gk_lines(so)
    ok(rc == 3 and len(cant) == 1 and "no Gemini key saved" in cant[0] and len(g3) == 1 and "this 10-minute video" in g3[0]
       and "python -m studio.plan_gemini gn_plan again" in g3[0] and so.index(cant[0]) < so.index(g3[0]) and "Traceback" not in se,
       f"no key: exit 3, the 'can't plan now' line, then ONE GEMINI KEY line - plan_gemini again once the key is saved ({rc}: "
       f"{g3[:1]} {se[-200:]})")
    ok(isinstance(jl("gn_plan").get(GK.NUDGE_KEY), (int, float)) and FAKE not in so + se, "job.json marked; no key value anywhere")
    rc2, so2, _se2 = plan("gn_plan")
    rc3, so3, _se3 = plan("gn_plan_told")
    ok(rc2 == 3 and rc3 == 3 and not gk_lines(so2) and not gk_lines(so3)
       and all(any(x.startswith("[plan] Gemini can't plan now:") for x in s.splitlines()) for s in (so2, so3)),
       "run again, or a video start already nudged: the 'can't plan now' line alone - never a second nudge")
    # ================================================================ 4. the batch queue, What's new, the number
    print("4. the batch queue, What's new - and the number")
    bq = read(".claude", "skills", "batch-queue", "SKILL.md")
    s2 = next((x for x in bq.splitlines() if x.startswith("2. Ask NOTHING between videos")), "")
    ok("a GEMINI KEY line: say it once, at the queue's start)" in s2 and "at the start too" not in s2,
       "the batch-queue skill: the GEMINI KEY line said once, at the queue's start")
    wn = json.loads(read("library", "whatsnew.json"))
    ids = [e.get("id") for e in wn]
    fix = next((i for i, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))), len(wn))
    e4 = next((e for e in wn if e.get("id") == "2026-11-28-gemini-nudge"), {})
    t4 = json.dumps(e4, ensure_ascii=False)
    ok(e4 and ids.count(e4["id"]) == 1 and ids.index(e4["id"]) < fix and e4.get("try") and len(e4.get("items") or []) >= 2
       and "about 4 minutes" in t4 and "30-45 minutes" in t4 and "Gemini keys box" in t4 and "never goes into the chat" in t4
       and not any(x in t4 for x in (".py", "app.status", "studio.", "GEMINI KEY:", "--")),
       "What's new: 2026-11-28-gemini-nudge once, above every Fix - plain words: 4 against 30-45 minutes, the box, never in the chat")
    print("  NUMBER item 5: the Gemini lines a 3-minute-or-longer video with no key gets before its plan (a member who never said "
          "no to the key) - before: 0 unless its footage would take an hour or more here (then 1: BEFORE YOU PLAN), and its done "
          "could offer the key after the planner agents had planned it; now exactly 1 before the plan for every such video "
          "(BEFORE YOU PLAN, else app.status start, else the plan step), never a 2nd, its done included; its plan: ~4 min with "
          "the key against 30-45 min with the planner agents for a 10-minute video", flush=True)
    # ================================================================ 5. never twice, never against the member's answer
    print("5. the BEFORE YOU PLAN question, the member's no, the job file's lock")
    import threading                                           # noqa: E402
    from studio import jsonio as JIO, suggest as SG            # noqa: E402
    same = lambda a, b: os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))   # noqa: E731
    ok(same(SG.PROJ, PROJ) and not os.path.exists(SG._ledger_path()),
       "the suggestion ledger of this dry run is the temp projects/ one - and nothing above wrote it")
    nud = lambda: GK.plan_nudge(600, {}, proj=PROJ)            # noqa: E731

    def shift(days=0, finishes=0):
        """the ledger as it stands `days` later and `finishes` finishes later (its own file: said_at back, n forward)"""
        led = SG.ledger()
        led["f"][GK.NUDGE_ANSWER]["said_at"] -= days * 86400
        led["n"] = int(led.get("n") or 0) + finishes
        SG._save(led)

    ok(nud().startswith("GEMINI KEY:"), "nothing answered yet: the line")
    SG.said(GK.NUDGE_ANSWER, "no")
    ok(nud() == "" and GK.plan_nudge(600, {}, slug="gn_x", proj=PROJ) == "" and GK.plan_nudge(600, {}).startswith("GEMINI KEY:")
       and GK.plan_nudge(600, {}, proj=os.path.join(TMP, "another-studio")).startswith("GEMINI KEY:"),
       "the member said no to the free-key offer (python -m studio.suggest said gemini_key no): no line, at the start or the plan "
       "step - a caller with another projects folder never reads this ledger")
    shift(days=SG.NO_DAYS + 1)
    quiet_days = nud()
    shift(finishes=SG.NO_EVENTS)
    ok(quiet_days == "" and nud().startswith("GEMINI KEY:"),
       f"one no = quiet for {SG.NO_EVENTS} finishes AND {SG.NO_DAYS} days (the suggestions' own numbers): the days alone are not "
       f"enough, after both the line may be said again")
    SG.said(GK.NUDGE_ANSWER, "no")
    shift(days=400, finishes=400)
    ok(nud() == "", "a second no: never again by itself")
    SG.said(GK.NUDGE_ANSWER, "yes")
    ok(nud().startswith("GEMINI KEY:"), "their yes (they want the key, none is saved yet): the reminder is said")
    os.remove(SG._ledger_path())
    SG.said(GK.NUDGE_ANSWER, "later")
    later_now = nud()
    shift(days=SG.LATER_DAYS + 1)
    ok(later_now == "" and nud().startswith("GEMINI KEY:"), f"'later': quiet for its {SG.LATER_DAYS} days, then said again")
    os.remove(SG._ledger_path())
    out_of(SG.main, ["off"])
    off_line = nud()
    os.remove(SG._ledger_path())
    ok(off_line == "" and nud().startswith("GEMINI KEY:"), "suggestions turned off (python -m studio.suggest off): no line either")
    # --- the job file's lock: checked and set as ONE locked read-modify-write
    d = project("gn_lock", audio_seconds=600.0)
    jp = os.path.join(d, "job.json")
    ok(GK.nudge_mark(os.path.join(PROJ, "gn_missing", "job.json")) is False and not os.path.exists(os.path.join(PROJ, "gn_missing")),
       "no such request: nothing marked, nothing made (never a lock file's folder)")
    got = []
    th = threading.Thread(target=lambda: got.append(GK.nudge_mark(jp)), daemon=True)
    with JIO.locked(jp) as L_:
        th.start()
        th.join(0.6)
        waited = L_.held and th.is_alive() and GK.NUDGE_KEY not in jl("gn_lock")
        j_ = jl("gn_lock"); j_["stage"] = "plan"                # (the progress bar's write, under its lock)
        JIO.write_json(jp, j_, indent=1, ensure_ascii=True)
    th.join(10)
    ok(waited and got == [True] and jl("gn_lock").get("stage") == "plan" and isinstance(jl("gn_lock").get(GK.NUDGE_KEY), float),
       "the mark waits for job.json's own lock (studio.jsonio - the lock the progress bar and the page take) and keeps the write "
       "made under it: neither is lost")
    res = []
    project("gn_race", audio_seconds=600.0)
    jp2 = os.path.join(PROJ, "gn_race", "job.json")
    ths = [threading.Thread(target=lambda: res.append(GK.nudge_mark(jp2))) for _ in range(8)]
    for x in ths:
        x.start()
    for x in ths:
        x.join(20)
    ok(sorted(res) == [False] * 7 + [True] and GK.nudge_mark(jp) is False,
       "eight steps at once: ONE sets the mark (its line is said), the others see it - and a video already marked is never set again")
    src = read("studio", "plan_gemini.py")
    body = src[src.index("def nudge_once("):src.index('if __name__ == "__main__":')]
    ok("GK.nudge_mark(jp)" in body and 'proj="projects"' in body and "os.replace" not in body and "json.dump" not in body,
       "the plan step sets the mark through that locked write (no write of job.json of its own) and reads the ledger of its own "
       "projects folder")
    # --- app.status show's BEFORE YOU PLAN question offered the key: that was this video's one Gemini line
    keep_us, keep_rr, keep_nv = YL.update_stop, RR.ensure, STA._nvidia
    YL.update_stop = lambda *a, **k: None
    RR.ensure = lambda *a, **k: {"state": "ok", "line": ""}
    STA._nvidia = lambda: False                                # (no pace measured in the temp projects/: about 1 minute a shot)
    try:
        d = project("gn_asked", audio_seconds=1500.0)
        json.dump({"duration": 1500.0, "words": words}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
        o_show = out_of(STA.main, ["show", "gn_asked"])
        mark = jl("gn_asked").get(GK.NUDGE_KEY)
        ok("BEFORE YOU PLAN" in o_show and "Add my free Gemini key" in o_show and "on yes [gemini_key]" in o_show
           and not gk_lines(o_show) and isinstance(mark, float) and jl("gn_asked").get("status") == "waiting",
           "a 25-minute video with no key on a PC where its footage takes long: show's BEFORE YOU PLAN question offers the free key "
           "- that is this video's one Gemini line (job.json gemini_nudge), the request still waits")
        o_show2 = out_of(STA.main, ["show", "gn_asked"])
        o_st = out_of(STA.main, ["start", "gn_asked"])
        ok(jl("gn_asked").get(GK.NUDGE_KEY) == mark and not gk_lines(o_show2) and not gk_lines(o_st)
           and "on yes [gemini_key]" not in o_show2 and jl("gn_asked").get("status") == "running",
           "show again, then start: no GEMINI KEY line and no second offer of the key in the question - the same video is never told "
           "twice (the mark stays the first one)")
        rc_a, so_a, _ = plan("gn_asked")
        ok(rc_a == 3 and not gk_lines(so_a) and any(x.startswith("[plan] Gemini can't plan now:") for x in so_a.splitlines()),
           "...and its plan step says its 'can't plan now' line alone")
        project("gn_short_q", audio_seconds=600.0, options={"sample": 60})
        o_smp = out_of(STA.main, ["show", "gn_short_q"])
        ok("BEFORE YOU PLAN" not in o_smp and GK.NUDGE_KEY not in jl("gn_short_q"),
           "a request with no BEFORE YOU PLAN question (a sample) is not marked by show")
        SG.said(GK.NUDGE_ANSWER, "no")                          # (their answer to that question)
        SG._CACHE.clear()
        d = project("gn_no", audio_seconds=1500.0)
        json.dump({"duration": 1500.0, "words": words}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
        o_no = out_of(STA.main, ["show", "gn_no"])
        o_no_st = out_of(STA.main, ["start", "gn_no"])
        rc_n, so_n, _ = plan("gn_no")
        ok("on yes [gemini_key]" not in o_no and not gk_lines(o_no) and not gk_lines(o_no_st) and rc_n == 3 and not gk_lines(so_n)
           and GK.NUDGE_KEY not in jl("gn_no"),
           "after their no: the next long video is told nothing about the key - not by show's question, not at start, not at the "
           "plan step (the plan step reads the same ledger from its own projects folder)")
    finally:
        YL.update_stop, RR.ensure, STA._nvidia = keep_us, keep_rr, keep_nv
    # ================================================================ 6. one Gemini line per video: done's question, a pass-over
    print("6. one Gemini line per video: the same video's done never offers the key again; the member's pass-over is kept")
    keep_us, keep_rr, keep_nv = YL.update_stop, RR.ensure, STA._nvidia
    YL.update_stop = lambda *a, **k: None
    RR.ensure = lambda *a, **k: {"state": "ok", "line": ""}
    STA._nvidia = lambda: False                                # (no pace measured in the temp projects/: about 1 minute a shot)
    try:
        with contextlib.suppress(FileNotFoundError):
            os.remove(SG._ledger_path())                       # (a fresh ledger: nothing answered, nothing shown)
        SG._CACHE.clear()
        f_gk = next(f for f in SG.load_map()["features"] if f["key"] == GK.NUDGE_ANSWER)

        def line_up(slug):
            """every answer in line at this video's done (not only the 3 the question shows)"""
            return [f["key"] for f in SG.pick("video_done", {"slug": slug, "job": jl(slug), "event": "video_done"}, limit=99)]

        project("gn_told", audio_seconds=360.0)                # (a 6-minute video: its start says the line)
        o_t = out_of(STA.main, ["start", "gn_told"])
        d_t = out_of(STA.main, ["done", "gn_told", "gn_told/out/gn_told.mp4"])
        project("gn_untold", audio_seconds=120.0)              # (a 2-minute video: never told)
        out_of(STA.main, ["start", "gn_untold"])
        ok(len(gk_lines(o_t)) == 1 and "NEXT STEP" in d_t and "[gemini_key]" not in d_t and "Add my free Gemini key" not in d_t
           and "gemini_key" not in line_up("gn_told") and "gemini_key" in line_up("gn_untold")
           and f_gk.get("told") == GK.NUDGE_KEY and set(f_gk.get("needs") or []) == {"no_gemini"} and "no_nudge" not in SG.CHECKS
           and "gemini_key" in [f["key"] for f in SG.pick("update_done", {"event": "update_done"}, limit=99)],
           "a 6-minute video told at its start: its done's NEXT STEP never offers the key a second time (the map's \"told\": job.json "
           "gemini_nudge - main's ONE ADVICE, ONCE A VIDEO, no check of its own) - a video never told keeps the offer in line, and "
           "so does a moment with no video (an update)")
        os.remove(SG._ledger_path())
        SG._CACHE.clear()
        d = project("gn_pass", audio_seconds=1500.0)
        json.dump({"duration": 1500.0, "words": words}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
        o_p = out_of(STA.main, ["show", "gn_pass"])            # (its BEFORE YOU PLAN question offers the key: its one Gemini line)
        said_p = SG.said("none")                               # ("No, make it as it is": nothing picked - a pass-over, a skip)
        project("gn_next1", audio_seconds=600.0)
        o_n1 = out_of(STA.main, ["start", "gn_next1"])
        led_ = SG.ledger()
        led_["n"] = int(led_.get("n") or 0) + 2                # (two finishes later: the question's own turn for one skip)
        SG._save(led_)
        project("gn_next2", audio_seconds=600.0)
        o_n2 = out_of(STA.main, ["start", "gn_next2"])
        ok("on yes [gemini_key]" in o_p and "gemini_key" in said_p and not gk_lines(o_n1) and GK.NUDGE_KEY not in jl("gn_next1")
           and len(gk_lines(o_n2)) == 1,
           "the member passed the key over ('No, make it as it is' on that question = python -m studio.suggest said none, a skip): "
           "the next long video's start says nothing about the key until the question's own turn brings it back (2 finishes for one "
           "skip) - then the line")
        led_ = SG.ledger()
        led_["f"][GK.NUDGE_ANSWER]["skip"] = SG.SKIP_EVER
        led_["n"] = int(led_.get("n") or 0) + 400
        SG._save(led_)
        ok(GK.plan_nudge(600, {}, proj=PROJ) == "",
           f"passed over {SG.SKIP_EVER} times (the question's own SKIP_EVER): never again by itself")
        now_ = time.time()
        states = [{}, {"said": "no", "no": 1, "said_ev": 0, "said_at": now_}, {"said": "no", "no": 1, "said_ev": 0, "said_at": 0},
                  {"said": "no", "no": 2, "said_ev": 0, "said_at": 0}, {"said": "later", "said_ev": 0, "said_at": now_},
                  {"said": "later", "said_ev": 0, "said_at": 0}, {"skip": 1, "ev": 0}, {"skip": 3, "ev": 0},
                  {"skip": SG.SKIP_EVER, "ev": 0}]
        agree = []
        for e_ in states:
            for n_ in (0, 1, 5, 11, 30):
                SG._save({"n": n_, "f": {GK.NUDGE_ANSWER: dict(e_)}, "i": {}})
                r_ = SG._quiet_reason(dict(f_gk, needs=[]), {}, SG.ledger(), now_)
                agree.append((SG.declined(GK.NUDGE_ANSWER, now=now_), r_ is not None))
        os.remove(SG._ledger_path())
        ok(all(a == b for a, b in agree) and any(a for a, _b in agree) and not all(a for a, _b in agree),
           f"studio.suggest declined() and the question's own rule agree on every no / later / pass-over state ({len(agree)} "
           f"cases) - one place for the numbers, read by studio.gemkeys nudge_declined")
    finally:
        YL.update_stop, RR.ensure, STA._nvidia = keep_us, keep_rr, keep_nv
finally:
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
