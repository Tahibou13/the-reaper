"""A resumed footage fetch (2026-11-05) - a dry run, fully offline: fake YouTube search / download / checks, temp project.

    .venv\\Scripts\\python.exe tools\\fetch_resume_selftest.py      -> "ALL OK (N checks)" or the first failed check

What happened: a member's 402-shot fetch on one proxy lane stopped twice with no error. Each restart searched its ~50 'nothing
found' shots again - every query, up to 8 downloads each, in plan order - before it reached the 261 shots it had never tried:
7 h and still at 122/402. Now:
 1. a 'nothing found' entry says when and with which searches it was made (searched, key) and whether its YouTube search was
    cut short (partly: no working lane / bot checks / a failed search);
 2. a resumed plain run never searches such a shot again with the SAME searches (the line check's redo searches it with new
    words); it does when its searches changed, when its search was cut short, or with --retry-missing - and then AFTER every
    untouched shot (one lane and several: the lanes' queue);
 3. a redo runs exactly its shots, in plan order, as before;
 4. the run says what it does (the resume note) and, at the end, which shots kept their 'nothing found';
 5. each run keeps projects/<slug>/fetch_run.json (a heartbeat, how it ended); the next run says when the one before vanished
    without an error (its last shot, its memory) and quotes fetch_crash.log when Python itself crashed;
 6. the command line: --retry-missing, a usage line for anything else.
"""
import contextlib, glob, io, json, os, re, shutil, subprocess, sys, tempfile, time
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="fetch_resume_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ.update(YTA_NO_GATE="1", NO_PROXY="", no_proxy="", YTA_SOURCING_QUEUE="0", YTA_NO_POOL="1", YTA_FETCH_NO_SHEETS="1")
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


from studio import netproxy, fetch, progress, gate as G

netproxy.ENV_FILE = os.path.join(TMP, ".env")
netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
os.makedirs(netproxy.LANE_DIR)
open(netproxy.ENV_FILE, "w").write("")                          # no proxies: the home internet, one lane
progress.ROOT = TMP
fetch.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
open(fetch.COOKIES_TXT, "w").write("# Netscape HTTP Cookie File\n")

# ------------------------------------------------------------------ the fakes
REC = []                     # ("search", query) / ("dl", video, file)
FAIL_Q = set()               # queries whose search raises (a failed search)
BOT_ON = True                # the "bot..." videos meet a bot check


def fake_search(q, limit=8, cc=True, own_login=None):
    REC.append(("search", q))
    if q in FAIL_Q:
        raise RuntimeError("HTTP Error 500: search failed (test)")
    if q.startswith("botcheck"):                                # good hits, but every download meets a bot check
        return [{"id": f"bot{c}{q.split()[-1]}aaaaaaaa"[:11], "title": f"{q} drone footage {c}", "duration": 700} for c in "AB"]
    if q.startswith("empty"):                                   # YouTube answers with nothing at all (maybe throttling)
        return []
    if q.startswith("nothing"):                                 # hits, but none of them is about the line: no candidate
        return [{"id": f"zz{abs(hash(q)) % 10 ** 9:09d}", "title": "Cooking pasta at home", "duration": 600}]
    k = q.split()[-1]
    return [{"id": f"vid{k}{c}aaaaaa"[:11], "title": f"{q} drone footage {c}", "duration": 700} for c in "AB"]


def fake_dl(vid, dest, start, dur, total=0, tell=None):
    REC.append(("dl", vid, os.path.basename(dest)))
    if vid.startswith("bot") and BOT_ON:                         # YouTube refuses the download: a bot check
        raise fetch.BotCheck("ERROR: [youtube] x: Sign in to confirm you're not a bot")
    open(dest, "wb").write(b"\0" * 6000)
    return {"title": vid, "uploader": "Someone", "license": "Creative Commons Attribution license (reuse allowed)"}


fetch._yt_search, fetch.yt_download = fake_search, fake_dl
fetch._probe = lambda p: (1920, 1080, 60.0)
fetch.clean_offset = lambda path, need, have: 0.0
fetch.has_talking_head = lambda p: False
fetch.openverse_image = lambda *a, **k: None
fetch.wiki_image = lambda *a, **k: None
fetch.web_image = lambda *a, **k: None
fetch.web_screenshot = lambda *a, **k: None
fetch.sheets = lambda slug: None
fetch._Ahead.start = lambda *a, **k: None
fetch._net_ok = lambda timeout=5.0: True                        # (offline: the internet "answers")
fetch.SEARCH_GAP_S = 0.0
G.score, G.warm = (lambda path, texts: 0.5), (lambda: None)
G.clip_emb, G.score_emb = (lambda path: ("emb", path)), (lambda emb, texts: 0.5)
G.slide_prob = lambda path, ws=None, lt="": None
G.slide_reason = lambda path, lt="": None
G.file_reason = lambda path: None
G.slide_ban = lambda *a, **k: None
G.prefetch = lambda path, extra=None: None
STOCK = os.path.join(TMP, "stock")
os.makedirs(STOCK)
json.dump([], open(os.path.join(STOCK, "stock.json"), "w"))    # no library clips: what finds nothing ends as a card
fetch.STOCK_DIR = STOCK
os.makedirs(os.path.join(TMP, "projects"))
os.chdir(TMP)                                                   # fetch works in projects/<slug> of the folder it runs in


def plan(slug, qs):
    """a plan with one shot per entry of qs (its queries)"""
    d = os.path.join(TMP, "projects", slug)
    os.makedirs(os.path.join(d, "media"), exist_ok=True)
    shots = [{"id": i + 1, "kind": "video", "start": i * 6.0, "text": f"line {i + 1}", "queries": q} for i, q in enumerate(qs)]
    json.dump({"subject": "", "photo_every": 0, "commentary": False, "pool": False, "shots": shots},
              open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
    json.dump({"duration": len(qs) * 6.0, "words": []}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    return d


def reg(slug):
    return json.load(open(os.path.join(TMP, "projects", slug, "sources.json"), encoding="utf-8"))


def put_reg(slug, r):
    json.dump(r, open(os.path.join(TMP, "projects", slug, "sources.json"), "w", encoding="utf-8"))


def run(slug, redo=None, retry=False):
    """fetch.fetch as the console runs it -> (its lines, the queries its shots tried - from the run's memory or a new search -,
    the error or None)"""
    REC.clear()
    out, err = io.StringIO(), None
    with contextlib.redirect_stdout(out):
        try:
            fetch.fetch(slug, redo, retry=retry)
        except BaseException as e:                              # (SystemExit too)
            err = e
    text = out.getvalue()
    return text, re.findall(r"^\[fetch\] shot \d+(?: \(lane \d+\))?: yt '(.*)'$", text, re.M), err


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


try:
    # ================================================================ 1. the 'nothing found' stamp
    print("1. a 'nothing found' says when, with which searches, and whether its search ran to its end")
    QS = [["good shot 1"], ["good shot 2"], ["nothing here 3"], ["good shot 4"], ["nothing here 5"], ["good shot 6"]]
    plan("r1", QS)
    lines, searched, e = run("r1")
    r = reg("r1")
    ok(e is None and all(r[k].get("file") for k in ("1", "2", "4", "6")), "the good shots got their clips")
    n3 = r["3"]
    ok(fetch._nothing(n3) and n3.get("searched") and n3.get("key") == fetch._search_key({**json.load(open(
        os.path.join(TMP, "projects", "r1", "plan.json")))["shots"][2]}) and "partly" not in n3,
       f"shot 3: nothing found, stamped with its time and its searches' key ({n3.get('key')}), searched to its end")
    j = json.load(open(os.path.join(TMP, "projects", "r1", fetch.RUN_FILE), encoding="utf-8"))
    ok(j.get("how") == "done" and j.get("ended") and j.get("pid") == os.getpid() and isinstance(j.get("mem"), dict),
       f"fetch_run.json: how it ended ({j.get('how')}), its memory ({j.get('mem')})")

    # ================================================================ 2. the member's case: a restart after a stop
    print("2. a restart: shots never tried first, the 'nothing found' ones NOT searched again")
    QS2 = [[f"good shot {i}"] if i % 3 else [f"nothing here {i}"] for i in range(1, 13)]   # 3, 6, 9, 12 find nothing
    d2 = plan("r2", QS2)
    run("r2")
    full = reg("r2")
    ok(sorted(k for k, v in full.items() if fetch._nothing(v)) == ["12", "3", "6", "9"], "a first run: 4 shots found nothing")
    # the run "stopped" after shot 7: 8-12 never tried
    put_reg("r2", {k: v for k, v in full.items() if int(k) <= 7})
    for f in glob.glob(os.path.join(d2, "media", "shot_8.*")) + glob.glob(os.path.join(d2, "media", "shot_1[0-2].*")) + \
            glob.glob(os.path.join(d2, "media", "shot_9.*")):
        os.remove(f)
    lines, searched, e = run("r2")
    ok(e is None and "nothing here 3" not in searched and "nothing here 6" not in searched,
       f"the shots that found nothing before (3, 6) are not searched again: {searched}")
    ok(searched == ["good shot 8", "nothing here 9", "good shot 10", "good shot 11", "nothing here 12"],
       "only the shots never tried, in plan order")
    bar = [int(m) for m in re.findall(r"^\[progress\][^\n]*?\((\d+)/12 shots", lines, re.M)]
    first = [int(m) for m in re.findall(r"^\[progress\][^\n]*?\((\d+)/12 shots", lines[:lines.find("[fetch] shot 8")], re.M)]
    ok(first[-1:] == [7] and bar and all(b >= a for a, b in zip(bar, bar[1:])) and max(bar) <= 12,
       f"one lane too: the bar says the 7 shots done before any shot is worked on, then only goes up ({bar}) - it fell back to "
       "0/14 after an outage (real test 2026-11-22)")
    note = next((l for l in lines.splitlines() if l.startswith("[fetch] going on from the earlier run")), "")
    ok("5 of 12 shots have footage" in note and "2 found nothing then and are NOT searched again" in note
       and "--retry-missing" in note and "5 still to do" in note, "the resume note: " + note[:150])
    end = next((l for l in lines.splitlines() if "kept the 'nothing found' of an earlier run" in l), "")
    ok("2 shot(s)" in end and "3,6" in end and "--retry-missing" in end, "the end line names them: " + end[:120])
    ok(len(reg("r2")) == 12 and all(fetch._nothing(reg("r2")[k]) for k in ("3", "6", "9", "12")), "every shot has its entry")

    # ================================================================ 3. searched again: changed searches / cut short / --retry-missing
    print("3. searched again - after every untouched shot - when its searches changed, its search was cut short, or asked")
    p2 = json.load(open(os.path.join(d2, "plan.json"), encoding="utf-8"))
    p2["shots"][5]["queries"] = ["nothing new 6"]                # shot 6: new search words (a hand fix / the planner)
    json.dump(p2, open(os.path.join(d2, "plan.json"), "w", encoding="utf-8"))
    r2 = reg("r2")
    r2["9"]["partly"] = "YouTube was skipped (no working download lane / bot checks)"    # shot 9: its search was cut short
    r2.pop("2")                                                  # shot 2: never tried (it must come first)
    for f in glob.glob(os.path.join(d2, "media", "shot_2.*")):
        os.remove(f)
    put_reg("r2", r2)
    lines, searched, e = run("r2")
    ok(e is None and searched == ["good shot 2", "nothing new 6", "nothing here 9"],
       f"the shot never tried first, then the changed one and the cut-short one (plan order): {searched}")
    note = next((l for l in lines.splitlines() if l.startswith("[fetch] going on")), "")
    ok("then 2 that found nothing before" in note and "searched again at the end" in note, "said: " + note[-140:])
    lines, searched, e = run("r2", retry=True)
    ok(e is None and searched == ["nothing here 3", "nothing new 6", "nothing here 9", "nothing here 12"],
       f"--retry-missing: every 'nothing found' shot searched again: {searched}")
    lines, searched, e = run("r2")
    ok(e is None and searched == [], "and the next plain run searches nothing (each was searched with its own searches)")

    # ================================================================ 4. a failed search marks it cut short
    print("4. a failed search: its 'nothing found' is searched again next time")
    plan("r4", [["good shot 1"], ["nothing here 2", "nothing there 2"]])
    FAIL_Q.add("nothing there 2")
    run("r4")
    FAIL_Q.clear()
    e2 = reg("r4")["2"]
    ok(fetch._nothing(e2) and e2.get("partly") == "a YouTube search failed", f"stamped partly: {e2.get('partly')}")
    lines, searched, e = run("r4")
    ok(searched == ["nothing here 2", "nothing there 2"] and "partly" not in reg("r4")["2"],
       "searched again, this time to its end (no 'partly' any more)")
    plan("r4b", [["empty one 1", "empty two 1"], ["good shot 2"]])
    run("r4b")
    e1 = reg("r4b")["1"]
    ok(fetch._nothing(e1) and "came back empty" in (e1.get("partly") or ""),
       f"every search of a shot came back empty (maybe throttling): partly too ({e1.get('partly')})")
    lines, searched, e = run("r4b")
    ok(searched == ["empty one 1", "empty two 1"], "so it is searched again next time")
    plan("r4c", [["botcheck shot 1"], ["good shot 2"]])
    run("r4c")
    e1 = reg("r4c")["1"]
    ok(fetch._nothing(e1) and e1.get("partly") == "YouTube asked for a bot check",
       f"every download refused by a bot check (never judged): partly ({e1.get('partly')})")
    BOT_ON = False                                               # the lane works again (another lane / later)
    lines, searched, e = run("r4c")
    ok(searched == ["botcheck shot 1"] and reg("r4c")["1"].get("file"), "searched again next time - and its clip found")
    BOT_ON = True

    # ================================================================ 5. a redo: exactly its shots, plan order, as before
    print("5. a redo runs exactly its shots, in plan order")
    lines, searched, e = run("r2", redo=[6, 3, 11])
    ok(e is None and searched == ["nothing here 3", "nothing new 6", "good shot 11"] and "going on from" not in lines,
       f"a redo of 6,3,11: {searched} (no resume note)")

    # ================================================================ 6. the order the lanes take (several download lanes)
    print("6. several lanes: the queue holds the untouched shots first, then the ones searched again")
    r2 = reg("r2")
    for k in ("5", "8"):
        r2.pop(k)
    r2["12"]["key"] = "0123456789ab"                             # searched with other searches once
    put_reg("r2", r2)
    cx, _ = quiet(fetch._setup, "r2")
    L = fetch._Lanes(cx, "footage fetch (r2)", 2)
    q = [cx.plan["shots"][it[0]]["id"] for it in L.q]
    ok(q == [5, 8, 12], f"the lanes' queue: {q}")
    ok(L.k0 == 9, f"the bar starts at the shots not to do ({L.k0}/12)")
    ok([cx.plan["shots"][si]["id"] for si in fetch._order(cx)][-1:] == [12], "_order: the shot searched again last")
    cx, _ = quiet(fetch._setup, "r2", retry=True)
    ok([cx.plan["shots"][si]["id"] for si in fetch._todo(cx)] == [5, 8, 3, 6, 9, 12], "--retry-missing: the queue ends with all four")
    old = {"platform": "none", "file": None, "kind": "card", "from": 0, "to": 0}          # an entry from before this change
    sh = {"id": 1, "kind": "video", "queries": ["q"]}
    ok(fetch._searched(sh, old) and not fetch._searched(sh, dict(old, partly="x"))
       and not fetch._searched(sh, dict(old, key="ffffffffffff")) and fetch._searched(sh, dict(old, key=fetch._search_key(sh))),
       "an old entry (no key) counts as searched with this plan; partly / another key does not")
    ok(not fetch._nothing({"platform": "youtube", "file": "media/shot_1.mp4", "kind": "video"}) and fetch._nothing(old),
       "_nothing: only an entry without a file")

    # ================================================================ 7. the journal: a run that vanished
    print("7. a run that vanished without an error: the next run says so")
    jp = os.path.join(TMP, "projects", "r2", fetch.RUN_FILE)
    dead = subprocess.Popen([sys.executable, "-c", "pass"])
    dead.wait()                                                  # a pid that is gone
    t0 = time.time() - 3 * 3600
    json.dump({"pid": dead.pid, "started": t0, "beat": t0 + 7000, "what": "fetch", "doing": "122/402 shots - shot 141: clip 3/8",
               "done": 122, "n": 402, "mem": {"mb": 2950, "free_mb": 300, "ram_mb": 7900, "commit_free_mb": 400}, "peak_mb": 3400},
              open(jp, "w", encoding="utf-8"))
    with open(os.path.join(TMP, "projects", "r2", fetch.CRASH_FILE), "w", encoding="utf-8") as fh:
        fh.write(f"--- fetch pid 1 started x\n--- fetch pid {dead.pid} started 2026-11-05 09:00:00\n"
                 "Windows fatal exception: access violation\n\nCurrent thread 0x0001 (most recent call first):\n"
                 '  File "C:\\x\\studio\\gate.py", line 210 in score\n')
    lines, searched, e = run("r2")
    v = next((l for l in lines.splitlines() if "stopped WITHOUT an error message" in l), "")
    ok(v and "shot 141" in v and "2,950 MB" in v and "peak 3,400 MB" in v and "300 MB of its 7,900 MB" in v, "said: " + v[:200])
    ok("almost out of memory" in v and "Windows fatal exception: access violation" in v and "gate.py" in v
       and "goes on from them" in v, "with the memory warning and the crash report")
    j = json.load(open(jp, encoding="utf-8"))
    ok(j["pid"] == os.getpid() and j.get("how") == "done", "and this run's own journal replaced it")
    lines, _, _ = run("r2")
    ok("stopped WITHOUT" not in lines, "a run that ended is never reported")
    json.dump({"pid": os.getpid() + 999999, "started": time.time(), "beat": time.time(), "what": "fetch"}, open(jp, "w"))
    _, out = quiet(fetch._Journal("r2").last)
    ok("stopped WITHOUT" in out and "Python itself crashed" not in out, "no crash report for a run that has none")

    print("8. a run that stops with an error says how in its journal")
    plan("r8", [["good shot 1"]])
    real = fetch._fetch_once
    fetch._fetch_once = lambda *a, **k: (_ for _ in ()).throw(ValueError("boom (test)"))
    try:
        lines, _, e = run("r8")
    finally:
        fetch._fetch_once = real
    j = json.load(open(os.path.join(TMP, "projects", "r8", fetch.RUN_FILE), encoding="utf-8"))
    ok(isinstance(e, ValueError) and j.get("how", "").startswith("error:") and "boom" in j["how"], f"how: {j.get('how')}")
    fetch._fetch_once = lambda *a, **k: (_ for _ in ()).throw(KeyboardInterrupt())
    try:
        lines, _, e = run("r8")
    finally:
        fetch._fetch_once = real
    j = json.load(open(os.path.join(TMP, "projects", "r8", fetch.RUN_FILE), encoding="utf-8"))
    ok(isinstance(e, KeyboardInterrupt) and j.get("how") == "stopped by hand (Ctrl+C)", f"how: {j.get('how')}")
    m = fetch._mem()
    ok(m.get("mb", 0) > 0 and (os.name != "nt" or (m.get("ram_mb", 0) > m.get("free_mb", 0) > 0)), f"this PC's memory: {m}")

    # ================================================================ 9. the command line
    print("9. the command line")
    py = os.path.join(ROOT, ".venv", "Scripts", "python.exe") if os.name == "nt" else sys.executable
    py = py if os.path.exists(py) else sys.executable
    cp = subprocess.run([py, "-m", "studio.fetch", "r2", "--bogus"], cwd=ROOT, capture_output=True, text=True, timeout=120)
    ok(cp.returncode != 0 and "--retry-missing" in (cp.stderr + cp.stdout) and "usage" in (cp.stderr + cp.stdout),
       "an unknown option: the usage line")
    import faulthandler
    fetch._crash_log("r8")
    faulthandler.disable()
    for fh in fetch._CRASH_FH:
        fh.close()
    log = open(os.path.join(TMP, "projects", "r8", fetch.CRASH_FILE), encoding="utf-8").read()
    ok(f"--- fetch pid {os.getpid()} started" in log and fetch._crash_lines("r8", os.getpid()) == [],
       "fetch_crash.log: each run's header; a run that did not crash has no report")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
