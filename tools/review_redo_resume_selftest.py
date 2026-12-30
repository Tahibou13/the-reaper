"""Selftest: a `review redo` that was killed carries on - it never starts over (member report 2026-11-11).

    .venv\\Scripts\\python.exe tools\\review_redo_resume_selftest.py                  -> "ALL OK (N checks)" or every failed check
    .venv\\Scripts\\python.exe tools\\review_redo_resume_selftest.py --review <file>  -> the same checks on another studio/review.py
                                                                                       (imported by path: an older version FAILS)

A member's 402-shot video: the line check sent 290 shots back and `python -m studio.review redo <slug>`, a Claude background task, died
3 times with no error (the Claude app restarted). Each `review redo` again rewrote the searches of every shot not marked, fetched
the finished shots that had kept their clip again, re-searched a no-footage shot's NEW clip with its video avoided for good, and
left the new clips it skipped as "changed since the review" unchecked - the marks, the check of the new clips, redone.json and the
clips kept aside all came only after the WHOLE fetch. Every redo here runs in its own process with a fake fetch that does to a temp
project what studio.fetch does for a redo (media/shot_<id>.prev.* for every shot at its start, put back at the next start; per shot
a new clip, or nothing better = "kept", both stamped "redo_at"; sources.json saved after each shot) - and a kill is os._exit: no
finally / atexit runs, as when the process is ended from outside. Then:
1 killed mid-list -> the next `redo` fetches ONLY the shots it never reached, with the searches the dead run gave them; the finished
  shots keep what they got (a no-footage shot's new clip too), their new clips are checked against the review (the one that repeats
  the refused burnt-in mark gets its old clip back - never the half-written try - and is searched once more), every row marked,
  redone.json, nothing left in review/redo_keep; killed again -> the 3rd run fetches only what is still left
2 killed in the once-more search of a refused clip -> the next `redo` finishes that search, never a 3rd one, and fetches nothing else
3 a fetch that ends with an error (exit 1) -> `redo <slug> <the ids it named>` fetches only its shots not done; ids outside a stopped
  redo get their own redo after it; --plan-only waits for the stopped redo
4 a redo that runs right now (another live process) is never started twice; a journal whose pid a NEWER process got is not live,
  nor one written on the member's other PC (its "pc": there its pid is any process of this PC that started earlier)
5 a look at the shots after a stopped redo (review split) drops it; a redo stopped before this update (no journal): the shots a redo
  fetch finished after the look are not searched again
6 (the fix-up review 2026-11-11) a shot cut by hand between the stop and the carry-on (`rushes place`: no fetch stamp) - one the
  killed run never reached, one it had finished - is left as it is: no fetch, no check, no mark, never avoided; a redo killed in its
  own check of the new clips, after its 1st refusal: the carry-on searches that shot once more too, its video and channel avoided
Temp projects zz-rr-* (removed after), offline: a fake picture check, a fake fetch.
"""
import contextlib, importlib.util, json, os, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import studio  # noqa: E402,F401  (the licence check; the module under test imports its siblings from this package)

REVIEW = os.path.abspath(sys.argv[sys.argv.index("--review") + 1]) if "--review" in sys.argv else os.path.join(ROOT, "studio", "review.py")
_spec = importlib.util.spec_from_file_location("studio.review", REVIEW)
R = importlib.util.module_from_spec(_spec)
sys.modules["studio.review"] = R
_spec.loader.exec_module(R)
# 2026-11-15 (bug mwfjey50): review._fetch starts the fetch with Popen and ends one that never closes (detach_selftest part 4) -
# the fake fetch here still stands in for it through subprocess.run (an older review.py given with --review never asks for it)
R._fetch_wait = lambda slug, argv, env: subprocess.run(argv, env=env).returncode

N, FAILED = [0], []
REAL_RUN = subprocess.run
NAMES = ("zz-rr-kill", "zz-rr-again", "zz-rr-stop", "zz-rr-live", "zz-rr-old", "zz-rr-hand", "zz-rr-check")
TMP = []                                                   # (the parent's temp folder for the runs' records)
KILLED = 9                                                 # (the exit code of a killed redo)


def ok(cond, what):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    if not cond:
        FAILED.append(what)


def jl(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def jw(p, obj):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)


def body(p):
    try:
        with open(p, "rb") as fh:
            return fh.read(48).split(b"\0")[0].decode("latin-1")
    except OSError:
        return ""


# ---------------------------------------------------------------------------------------- a temp project + the review's misses
PROBLEMS = {1: ("hard", "a presenter talking to the camera"), 2: ("hard", "a channel logo is burnt in at the bottom right"),
            3: ("soft", "a similar jet, not the Learjet 60"), 4: ("hard", "another airport"), 5: ("soft", "a generic sky"),
            6: ("hard", "another accident"), 7: ("soft", "a generic cockpit"), 8: ("hard", "a different aircraft"),
            9: ("hard", "no footage"), 10: ("soft", "a generic runway"), 11: ("hard", "a news ticker burnt in across the bottom")}
ORDER1 = [1, 2, 4, 6, 8, 9, 11, 3, 5, 7, 10]               # the redo's order: hard misses first, then soft ones (by id)


def yt(i, vid, title, **kw):
    return dict({"platform": "youtube", "id": vid, "title": title, "channel": f"Channel {vid}", "url": f"https://youtu.be/{vid}",
                 "file": f"media/shot_{i}.mp4", "from": 10.0, "to": 16.0, "kind": "video", "query": "q", "match": 0.3}, **kw)


def project(slug):
    """12 shots: 11 line-check misses to redo (shot 9 with no footage: merge's row without "seen"), shot 12 a hand-cut one (rushes)"""
    P = os.path.join("projects", slug)
    shutil.rmtree(P, ignore_errors=True)
    os.makedirs(os.path.join(P, "media"))
    shots = [{"id": i, "kind": "video", "start": (i - 1) * 5.0, "text": f"line {i}", "must_show": f"thing {i}",
              "queries": [f"thing {i} landing", f"thing {i} close up"]} for i in range(1, 13)]
    reg, old = {}, time.time() - 7200
    for i in range(1, 13):
        if i == 9:
            reg["9"] = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}
            continue
        reg[str(i)] = yt(i, f"OLD{i:08d}", f"old clip {i}", **({"query": "hand-cut"} if i == 12 else {}))
        with open(os.path.join(P, reg[str(i)]["file"]), "wb") as fh:
            fh.write(f"OLD{i}".encode() + b"\0" * 64)
        os.utime(os.path.join(P, reg[str(i)]["file"]), (old, old))
    jw(os.path.join(P, "plan.json"), {"subject": "Learjet 60", "shots": shots})
    jw(os.path.join(P, "sources.json"), reg)
    jw(os.path.join(P, "words.json"), {"duration": 62.0, "words": [{"w": f"w{k}", "s": k * 0.5, "e": k * 0.5 + 0.4} for k in range(120)]})
    rows = []
    for i, (sev, prob) in PROBLEMS.items():
        r = {"id": i, "ok": False, "severity": sev, "problem": prob, "fix": f"thing {i}", "queries": [f"thing {i} aerial"],
             "batch": "b1", "route": "redo", "seen": R._seen_now(P, reg[str(i)])}
        if i == 9:
            r.update(batch="", queries=[])
            r.pop("seen")
        rows.append(r)
    rows.append({"id": 12, "ok": False, "severity": "hard", "problem": "a talking head", "fix": "", "queries": [], "batch": "b1",
                 "route": "rushes", "seen": R._seen_now(P, reg["12"])})
    jw(os.path.join(P, "review", "misses.json"), rows)
    jw(os.path.join(P, "review", "split.json"), {"ids": None, "at": old + 60, "full_at": old + 60})
    return P


# ---------------------------------------------------------------------------------------- the fake fetch (in the redo's process)
class Fetch:
    """`python -m studio.fetch <slug> <ids>` as it treats a redo's shots: out[call] = {shot: "new" | "logo" | "kept"} (default kept =
    nothing better), kill = [call, shot]: the redo's process is killed while the fetch is on that shot (its try half-written),
    stop = [call, shot]: the fetch ends with an error (exit 1) before that shot - its own put-back first. rec: what it was asked"""

    def __init__(self, P, out, kill, stop, rec):
        self.P, self.out, self.kill, self.stop, self.rec = P, out, kill, stop, rec
        self.calls, self.plans = [], []

    def record(self, **kw):
        jw(self.rec, dict({"calls": self.calls, "plans": self.plans}, **kw))

    def _save(self, reg):
        tmp = os.path.join(self.P, "sources.json.fake.tmp")
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(reg, fh, indent=1)
        os.replace(tmp, os.path.join(self.P, "sources.json"))

    def _put_back(self, reg):                              # _prev_back: a stopped run's copies (only when the entry is the old one)
        media = os.path.join(self.P, "media")
        for f in [x for x in os.listdir(media) if x.endswith(".prev.json")]:
            d = jl(os.path.join(media, f))
            sid = f[len("shot_"):-len(".prev.json")]
            if reg.get(sid) == d["entry"] and d["entry"].get("file"):
                shutil.copy2(os.path.join(media, d["copy"]), os.path.join(self.P, d["entry"]["file"]))
            for x in (f, d["copy"]):
                with contextlib.suppress(OSError):
                    os.remove(os.path.join(media, x))

    def __call__(self, args, *a, **k):
        if "studio.fetch" not in args:
            return REAL_RUN(args, *a, **k)
        ids = [int(x) for x in args[-1].split(",")]
        self.calls.append(ids)
        n = len(self.calls)
        reg = jl(os.path.join(self.P, "sources.json"))
        self._put_back(reg)
        plan = {s["id"]: s for s in jl(os.path.join(self.P, "plan.json"))["shots"]}
        self.plans.append({str(i): [list(plan[i].get("queries") or []), plan[i].get("tried")] for i in ids})
        self.record()
        media = os.path.join(self.P, "media")
        for i in ids:                                      # _redo_keep: every redo shot's file copied first
            e = reg.get(str(i)) or {}
            if e.get("file") and os.path.isfile(os.path.join(self.P, e["file"])):
                cp = f"shot_{i}.prev{os.path.splitext(e['file'])[1]}"
                shutil.copy2(os.path.join(self.P, e["file"]), os.path.join(media, cp))
                jw(os.path.join(media, f"shot_{i}.prev.json"), {"entry": e, "copy": cp})
        for i in ids:
            e = reg.get(str(i)) or {}
            if self.stop == [n, i]:
                self._put_back(reg)
                return subprocess.CompletedProcess(args, 1)
            if self.kill == [n, i]:
                if e.get("file"):
                    with open(os.path.join(self.P, e["file"]), "wb") as fh:
                        fh.write(b"TRY-HALF" + b"\0" * 64)
                sys.stdout.flush()
                os._exit(KILLED)                           # (ended from outside: nothing after this runs - no finally, no atexit)
            how = self.out.get(str(n), {}).get(str(i), "kept")
            if how in ("new", "logo"):
                f = f"media/shot_{i}.mp4"
                with open(os.path.join(self.P, f), "wb") as fh:
                    fh.write(f"{'LOGO ' if how == 'logo' else ''}NEW{i}c{n}".encode() + b"\0" * 64)
                reg[str(i)] = yt(i, f"N{n}x{i:08d}"[:11], f"new clip {i} (call {n})", redo_at=round(time.time(), 3))
            elif e.get("file"):
                reg[str(i)] = dict(e, kept=time.strftime("%H:%M:%S") + f".{time.time():.3f}", redo_at=round(time.time(), 3))
                for x in (f"shot_{i}.prev.json", f"shot_{i}.prev.mp4"):
                    with contextlib.suppress(OSError):
                        os.remove(os.path.join(media, x))
            else:
                reg[str(i)] = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0, "redo_at": round(time.time(), 3)}
            self._save(reg)
        for f in [x for x in os.listdir(media) if ".prev." in x]:      # _finish: the finished shots' copies go
            with contextlib.suppress(OSError):
                os.remove(os.path.join(media, f))
        return subprocess.CompletedProcess(args, 0)


def child(cfg):
    """--child <cfg>: ONE `review redo` with the fake fetch and the fake picture check, in this process"""
    from studio import gate as G
    G.score = lambda path, texts: (0.5 if texts else None)
    G.overlay_reason = lambda path, line_text="": "another channel's logo / watermark burnt in (fake)" if "LOGO" in body(path) else None
    G.slide_reason = lambda path, line_text="": None
    G.warm = lambda: None
    if cfg.get("kill_log"):                                # a kill inside the redo's own check of the new clips: right after its
        real, n = G.log, [0]                               # k-th refusal was logged (rejected.jsonl)

        def log(*a, **k):
            real(*a, **k)
            n[0] += 1
            if n[0] >= cfg["kill_log"]:
                sys.stdout.flush()
                os._exit(KILLED)
        G.log = log
    fake = Fetch(os.path.join("projects", cfg["slug"]), cfg.get("out") or {}, cfg.get("kill"), cfg.get("stop"), cfg["rec"])
    fake.record()
    subprocess.run = fake
    end = ""
    try:
        R.redo(cfg["slug"], cfg.get("ids"), fetch=cfg.get("fetch", True), hard=cfg.get("hard", False))
    except SystemExit as e:
        end = str(e) or "exit"
    fake.record(end=end)


class Run:
    def __init__(self, rec, out, rc):
        self.calls = rec.get("calls") or []
        self.plans = [{int(k): v for k, v in p.items()} for p in rec.get("plans") or []]
        self.out = out
        self.end = "killed" if rc == KILLED else (rec.get("end") if rec.get("end") else None)


def redo(slug, out=None, kill=None, stop=None, ids=None, fetch=True, kill_log=None):
    """`review redo` in its own process with the fake fetch -> Run (calls, the plan each call saw, the console, how it ended)"""
    rec = os.path.join(TMP[0], f"rec_{time.time_ns()}.json")
    cfg = {"slug": slug, "out": {str(k): {str(i): v for i, v in d.items()} for k, d in (out or {}).items()}, "kill": kill,
           "stop": stop, "ids": ids, "fetch": fetch, "rec": rec, "kill_log": kill_log}
    r = REAL_RUN([sys.executable, os.path.abspath(__file__), "--child", json.dumps(cfg), "--review", REVIEW], cwd=ROOT,
                 capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    try:
        got = jl(rec)
    except (OSError, ValueError):
        got = {}
    if r.returncode not in (0, KILLED) and "Traceback" in (r.stderr or ""):
        print("    (the redo's process crashed: " + r.stderr.strip().splitlines()[-1][:200] + ")")
    return Run(got, (r.stdout or "") + (r.stderr or ""), r.returncode)


def state(P):
    plan = {s["id"]: s for s in jl(os.path.join(P, "plan.json"))["shots"]}
    reg = jl(os.path.join(P, "sources.json"))
    marks = {m["id"]: m.get("redone") for m in jl(os.path.join(P, "review", "misses.json"))}
    return plan, reg, marks


def keep_left(P):
    kd = os.path.join(P, "review", "redo_keep")
    return sorted(os.listdir(kd)) if os.path.isdir(kd) else []


def part1():
    print("1. killed mid-list: the next redo fetches only the shots it never reached")
    P = project("zz-rr-kill")
    r1 = redo("zz-rr-kill", {1: {1: "new", 2: "logo", 6: "new", 9: "new"}}, kill=[1, 11])
    _p, _r, marks1 = state(P)
    ok(r1.end == "killed" and r1.calls == [ORDER1], f"(setup) run 1 fetches its {len(ORDER1)} shots and is killed on shot 11, the 7th "
                                                    f"({r1.calls}, {r1.end})")
    ok(not any(marks1.values()), "(setup) nothing after the fetch ran: no row marked")
    ok(os.path.exists(os.path.join(P, "review", "redo_run.json")), "the killed redo left its journal (review/redo_run.json)")

    r2 = redo("zz-rr-kill", {1: {11: "logo", 5: "new"}})
    plan2, reg2, marks2 = state(P)
    first = r2.calls[0] if r2.calls else []
    ok(first == [11, 3, 5, 7, 10], f"run 2 fetches ONLY the 5 shots run 1 never finished: [11, 3, 5, 7, 10] - never the finished "
                                   f"1,2,4,6,8,9 ({first})")
    same = bool(first) and bool(r1.plans) and all(r2.plans[0].get(i) == r1.plans[0].get(i) for i in first)
    ok(same and all(plan2[i].get("tried") == 1 for i in ORDER1),
       "...with the searches run 1 gave them - nothing rephrased twice ('tried' stays 1: the search memory still matches)")
    ok(reg2["9"].get("id") == "N1x00000009" and "N1x00000009" not in (plan2[9].get("avoid") or []),
       "shot 9 (a no-footage row - merge writes it without 'seen'): the new clip run 1 found stays, its video is never avoided")
    ok(reg2["1"].get("id") == "N1x00000001" and reg2["6"].get("id") == "N1x00000006",
       "the new clips run 1 finished stay (never searched again)")
    ok(reg2["2"].get("id") == "OLD00000002" and bool(reg2["2"].get("kept")) and "refused" in reg2["2"]
       and body(os.path.join(P, "media", "shot_2.mp4")) == "OLD2" and "N1x00000002" in (plan2[2].get("avoid") or []),
       "shot 2: run 1's new clip repeats the burnt-in logo the review refused - checked now, refused: its old clip is back, its "
       "video avoided")
    ok(reg2["11"].get("id") == "OLD00000011" and body(os.path.join(P, "media", "shot_11.mp4")) == "OLD11",
       "shot 11 (killed mid-try in run 1, a new clip with a news ticker in run 2): its old clip is back - the copy kept aside "
       "before run 1, never the half-written try")
    ok(r2.calls[1:] == [[2, 11]], f"the refused shots (2 from the killed run, 11 from this one) are searched once more - in one "
                                  f"fetch, never a 3rd time ({r2.calls[1:]})")
    want = {1: "new", 2: "kept", 3: "kept", 4: "kept", 5: "new", 6: "new", 7: "kept", 8: "kept", 9: "new", 10: "kept", 11: "kept"}
    ok({i: marks2.get(i) for i in want} == want and marks2.get(12) is None,
       f"every row marked, the killed run's shots too (refused = kept, still a miss) - the hand-cut shot 12 left alone "
       f"({ {i: marks2.get(i) for i in sorted(marks2)} })")
    rd = jl(os.path.join(P, "review", "redone.json")) if os.path.exists(os.path.join(P, "review", "redone.json")) else {}
    ok(sorted(rd.get("ids") or []) == sorted(ORDER1), "redone.json: all 11 shots are this round's redo (the 2nd look's round)")
    ok(not keep_left(P) and not os.path.exists(os.path.join(P, "review", "redo_run.json")),
       f"nothing left behind: review/redo_keep empty, the journal gone ({keep_left(P)})")
    look = next((ln for ln in r2.out.splitlines() if "2nd and last look at the new clips" in ln), "")
    ids = set(look.split("split zz-rr-kill ")[-1].split()[0].split(",")) if "split zz-rr-kill " in look else set()
    ok(ids == {"1", "5", "6", "9"}, f"the 2nd look names every new clip of both runs ({look.strip()[:110]})")
    ok("hold another clip" not in r2.out and "fixed by" not in r2.out,
       "the killed run's new clips are never reported as 'changed since the review (fixed by hand?)'")

    print("1b. killed twice: each run goes on from the last")
    P = project("zz-rr-kill")
    redo("zz-rr-kill", {1: {1: "new"}}, kill=[1, 4])
    r2 = redo("zz-rr-kill", {1: {6: "new"}}, kill=[1, 9])
    r3 = redo("zz-rr-kill", {1: {11: "new"}})
    plan3, _reg3, marks3 = state(P)
    ok(r2.end == "killed" and r2.calls[:1] == [[4, 6, 8, 9, 11, 3, 5, 7, 10]] and r3.calls[:1] == [[9, 11, 3, 5, 7, 10]],
       f"run 2 (killed on shot 9) fetched from shot 4, run 3 only from shot 9 ({r2.calls[:1]} -> {r3.calls[:1]})")
    ok(r3.end is None and marks3.get(1) == "new" and marks3.get(6) == "new" and marks3.get(11) == "new" and marks3.get(2) == "kept"
       and all(plan3[i].get("tried") == 1 for i in ORDER1) and not keep_left(P),
       "...and the 3rd run's bookkeeping covers the shots of all three runs (their searches rephrased once)")


def part2():
    print("2. killed in the once-more search of a refused clip")
    P = project("zz-rr-again")
    r1 = redo("zz-rr-again", {1: {2: "logo", 1: "new"}}, kill=[2, 2])
    ok(r1.end == "killed" and r1.calls == [ORDER1, [2]], f"(setup) the fetch ends, shot 2's new clip is refused, its once-more search "
                                                         f"is killed ({r1.calls})")
    r2 = redo("zz-rr-again", {1: {2: "logo"}})
    _plan2, reg2, marks2 = state(P)
    ok(r2.end is None and r2.calls == [[2]], f"the next redo finishes only that search: one fetch of shot 2 - never all 11 again, never "
                                             f"a 3rd search when it is refused again ({r2.calls})")
    ok(marks2.get(2) == "kept" and reg2["2"].get("id") == "OLD00000002" and body(os.path.join(P, "media", "shot_2.mp4")) == "OLD2"
       and marks2.get(1) == "new" and not keep_left(P), "shot 2 keeps its old clip (refused twice), every row is marked")


def part3():
    print("3. a fetch that ends with an error; ids; --plan-only")
    P = project("zz-rr-stop")
    r1 = redo("zz-rr-stop", {1: {1: "new", 4: "new"}}, stop=[1, 6])
    ok(bool(r1.end) and "redo zz-rr-stop 6,8,9,11,3,5,7,10`" in r1.end,
       f"(setup) exit 1 after shots 1,2,4: the shots not done are named ({(r1.end or '')[-150:]})")
    rp = redo("zz-rr-stop", fetch=False)
    ok(bool(rp.end) and "carry it on first" in rp.end and not rp.calls,
       "--plan-only while a redo waits to carry on: refused (its searches are never rephrased twice)")
    r2 = redo("zz-rr-stop", {1: {6: "new"}}, ids=[6, 8, 9, 11, 3, 5, 7, 10, 12])
    plan2, _reg2, marks2 = state(P)
    ok(r2.calls[:1] == [[6, 8, 9, 11, 3, 5, 7, 10]] and all(plan2[i].get("tried") == 1 for i in ORDER1),
       f"`redo <slug> <the ids it named>` carries that redo on: only its shots not done, with their searches ({r2.calls[:1]})")
    ok(r2.calls[1:] == [[12]] and plan2[12].get("tried") == 1 and "not part of it: 12" in r2.out,
       f"...and a shot named that was not part of it gets its own redo afterwards ({r2.calls[1:]})")
    ok(marks2.get(1) == "new" and marks2.get(4) == "new" and marks2.get(6) == "new" and not keep_left(P)
       and not os.path.exists(os.path.join(P, "review", "redo_run.json")), "the marks of both runs, nothing left behind")


def part4():
    print("4. a redo that runs right now is never started twice")
    P = project("zz-rr-live")
    redo("zz-rr-live", {1: {1: "new"}}, kill=[1, 4])
    jp = os.path.join(P, "review", "redo_run.json")
    if not os.path.exists(jp):
        ok(False, "a live redo is refused (no journal was written: nothing to test)")
        return
    h = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])    # (a live process, as a running redo is)
    try:
        time.sleep(1.5)
        jr = jl(jp)
        jw(jp, dict(jr, pid=h.pid, pid_at=time.time()))
        r = redo("zz-rr-live")
        ok(not r.calls and bool(r.end) and "runs right now" in r.end, f"its journal's process is alive: refused, nothing fetched "
                                                                      f"({(r.end or '')[:90]})")
        jw(jp, dict(jr, pid=h.pid, pid_at=time.time() - 3600))
        r = redo("zz-rr-live")
        ok(r.end is None and r.calls[:1] == [[4, 6, 8, 9, 11, 3, 5, 7, 10]],
           f"a pid that a NEWER process got (it started after the journal was written): not live - the redo carries on ({r.calls[:1]})")
        P = project("zz-rr-live")                          # the same, written on the member's other PC (a project copied over)
        redo("zz-rr-live", {1: {1: "new"}}, kill=[1, 4])
        jr = jl(jp)
        jw(jp, dict(jr, pid=h.pid, pid_at=time.time(), pc="0123456789abcdef"))
        r = redo("zz-rr-live")
        ok(bool(jr.get("pc")) and r.end is None and r.calls[:1] == [[4, 6, 8, 9, 11, 3, 5, 7, 10]],
           f"a journal written on another PC (its pc is not this one's): its pid here is a process that started earlier - not live, "
           f"the redo carries on, never 'runs right now' ({r.calls[:1]}, {(r.end or '')[:60]})")
    finally:
        h.kill()
        h.wait(10)


def part5():
    print("5. a stopped redo after a new look; one stopped before this update (no journal)")
    P = project("zz-rr-old")
    redo("zz-rr-old", {1: {1: "new"}}, kill=[1, 4])
    sp = os.path.join(P, "review", "split.json")
    jw(sp, dict(jl(sp), at=time.time() + 5))               # (a review split after the stopped redo)
    r = redo("zz-rr-old")
    ok("looked at again after it" in r.out and r.calls[:1] == [[2, 4, 6, 8, 9, 11, 3, 5, 7, 10]],
       f"a look after it: the stopped redo is dropped, the next redo starts from the review's rows - shot 1's new clip (changed "
       f"since) waits for its look ({r.calls[:1]})")
    P = project("zz-rr-old")                               # a redo of an older version, killed: fetch stamps, no journal, no marks
    reg = jl(os.path.join(P, "sources.json"))
    reg["1"] = yt(1, "LEGACY00001", "new clip 1 (an older redo)", redo_at=time.time() - 600)
    reg["4"] = dict(reg["4"], kept="earlier", redo_at=time.time() - 500)
    reg["9"] = yt(9, "LEGACY00009", "new clip 9 (an older redo)", redo_at=time.time() - 400)
    jw(os.path.join(P, "sources.json"), reg)
    for i in (1, 9):
        with open(os.path.join(P, "media", f"shot_{i}.mp4"), "wb") as fh:
            fh.write(f"LEGACY{i}".encode() + b"\0" * 64)
    r = redo("zz-rr-old")
    plan, reg2, _m = state(P)
    ok(r.calls[:1] == [[2, 6, 8, 11, 3, 5, 7, 10]] and "LEGACY00009" not in (plan[9].get("avoid") or [])
       and reg2["9"]["id"] == "LEGACY00009",
       f"no journal (a redo of an older version, killed): the shots a redo fetch finished after the review's look are not "
       f"searched again - shot 9's new clip is never avoided ({r.calls[:1]})")
    ok("fetched again after this review" in r.out, "...and the console says so")


def part6():
    print("6. a hand cut between the stop and the carry-on; a redo killed in its own check of the new clips")
    P = project("zz-rr-hand")
    redo("zz-rr-hand", {1: {1: "new", 6: "new"}}, kill=[1, 8])
    reg = jl(os.path.join(P, "sources.json"))
    ok(reg["6"].get("id") == "N1x00000006" and reg["11"].get("id") == "OLD00000011", "(setup) run 1 finished shots 1,2,4,6 and was "
                                                                                     "killed on shot 8 - shot 11 never reached")
    for sid, txt in (("11", b"HAND11 LOGO ticker of the news film"), ("6", b"HAND6 the member's own cut")):
        reg[sid] = {"platform": "youtube", "id": f"FILM000{sid:0>4}", "title": "Learjet 60 crash - the member's rushes film",
                    "channel": "Local News 7", "url": "", "license": "any (hand-cut)", "file": f"media/shot_{sid}.mp4", "from": 30.0,
                    "to": 36.0, "kind": "video", "query": "hand-cut", "pool_src": "lj_crash_news", "crop": "",
                    "pick": {"film": "lj_crash_news", "at": 30.0}}               # (as `rushes place` writes it: no "redo_at")
        with open(os.path.join(P, "media", f"shot_{sid}.mp4"), "wb") as fh:
            fh.write(txt + b"\0" * 64)
    jw(os.path.join(P, "sources.json"), reg)
    r2 = redo("zz-rr-hand", {1: {5: "new"}})
    plan2, reg2, marks2 = state(P)
    ok(r2.end is None and r2.calls == [[8, 9, 3, 5, 7, 10]], f"the carry-on fetches only the shots run 1 never finished - never the "
                                                            f"hand-cut 11, no once-more search of it ({r2.calls})")
    hand = all(reg2[s].get("query") == "hand-cut" and not reg2[s].get("kept") and "refused" not in reg2[s]
               and body(os.path.join(P, "media", f"shot_{s}.mp4")).startswith("HAND") and marks2.get(int(s)) is None
               and f"FILM000{s:0>4}" not in (plan2[int(s)].get("avoid") or []) for s in ("6", "11"))
    ok(hand and "shots 6,11 hold another clip than the one the agents judged (fixed by hand?)" in r2.out,
       "both hand cuts (11 never reached - its burnt-in ticker never judged -, 6 finished by run 1) stay as they are: not checked, "
       "not marked, their film never avoided - said as 'changed since the review: the 2nd look first'")
    want = {1: "new", 2: "kept", 3: "kept", 4: "kept", 5: "new", 7: "kept", 8: "kept", 9: "card", 10: "kept"}
    rd = jl(os.path.join(P, "review", "redone.json")) if os.path.exists(os.path.join(P, "review", "redone.json")) else {}
    ok({i: marks2.get(i) for i in want} == want and sorted(rd.get("ids") or []) == sorted(want) and not keep_left(P)
       and not os.path.exists(os.path.join(P, "review", "redo_run.json")),
       f"...the other shots carried on as usual: every row marked, redone.json without 6 and 11, nothing left behind "
       f"({ {i: marks2.get(i) for i in sorted(marks2)} })")

    P = project("zz-rr-check")
    r1 = redo("zz-rr-check", {1: {1: "new", 2: "logo", 11: "logo"}}, kill_log=1)
    plan1, reg1, _m1 = state(P)
    ok(r1.end == "killed" and r1.calls == [ORDER1] and bool(reg1["2"].get("kept")) and reg1["11"].get("id") == "N1x00000011",
       f"(setup) the fetch ended, the check refused shot 2's new clip (a burnt-in logo) and was killed right after ({r1.calls})")
    ok("N1x00000002" in (plan1[2].get("avoid") or []) and "Channel N1x00000002" in (plan1[2].get("avoid_channels") or []),
       "the refused video and its channel are in the plan at once - never only after the check's last shot")
    r2 = redo("zz-rr-check")
    plan2, reg2, marks2 = state(P)
    ok(r2.end is None and r2.calls == [[2, 11]], f"the carry-on searches BOTH refused shots once more - 2 (refused before the kill) "
                                                 f"and 11 (refused now) -, never fetches the finished list again ({r2.calls})")
    ok(all(f"N1x000000{i:02d}" in (plan2[i].get("avoid") or []) and f"Channel N1x000000{i:02d}" in (plan2[i].get("avoid_channels") or [])
           for i in (2, 11)) and marks2.get(2) == "kept" and marks2.get(11) == "kept" and marks2.get(1) == "new" and not keep_left(P)
       and not os.path.exists(os.path.join(P, "review", "redo_run.json")),
       "both refused videos and their channels avoided for their shots, every row marked, nothing left behind")


def main():
    print(f"module under test: {REVIEW}")
    TMP.append(tempfile.mkdtemp(prefix="rr_resume_"))
    try:
        for part in (part1, part2, part3, part4, part5, part6):
            try:
                part()
            except Exception as e:                         # noqa: BLE001 - an older version can crash where the new one passes
                ok(False, f"{part.__name__} crashed: {type(e).__name__}: {str(e)[:200]}")
    finally:
        for n in NAMES:
            shutil.rmtree(os.path.join("projects", n), ignore_errors=True)
        shutil.rmtree(TMP[0], ignore_errors=True)
    print(("ALL OK" if not FAILED else f"FAILED {len(FAILED)} of") + f" ({N[0]} checks)")
    for f in FAILED:
        print("  -", f)
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    if "--child" in sys.argv:
        child(json.loads(sys.argv[sys.argv.index("--child") + 1]))
    else:
        main()
