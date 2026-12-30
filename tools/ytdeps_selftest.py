"""yt-dlp kept current (studio/ytdeps.py, 2026-11-23 - the yt-dlp durable fix part A, handoffs/assets/ytdlp_durable_fix.md T1 + T4's
preflight / server lines). OFFLINE: fake pip, fake PyPI answers, fake test-video children, fake Node and versions, a temp state
folder - never this PC's .venv, never a request to PyPI or YouTube; 'yt_dlp' never enters this process (checked). The child's own
code (the imports, the solver pairing, the studio's yt-dlp internals, the 720-1080p test lookup) runs for real against a FAKE yt_dlp
package in a temp folder.

  .venv\\Scripts\\python.exe tools\\ytdeps_selftest.py     -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"

  a. due(): below FLOOR, current, a newer stable under 48 h, after 48 h, PyPI a day old / tried an hour ago, the solver missing or
     not matched, a BAD newest (the stable before it), no yt-dlp at all
  b. PyPI's answer: stable releases only (no .dev / rc / nightly), all-yanked releases left out, the upload time, Requires-Python
  c. Python 3.10 on a PC below FLOOR: the OFF line, exit 2, no pip at all
  d. NOT NOW (exit 3, no pip): a footage run, a download job's mark, the YouTube lock's holder, a lookup in its queue, a video in
     the footage line - the asking run (--for-pid) is never one of them; another ensure holding the lock
  e. the happy path in its order: PyPI, the download, the way back, the pretest, the test video, the studio's restart, the swap
     (offline, inside the swap guard), the post-check, the state; then OK with no PyPI / pip call; a busy studio = NOT NOW
  f. the test video fails on the new version and works on the old: no swap, FAILED HERE kept 7 days - the next run takes the
     stable before it; after the 7 days the failed one is tried again
  g. both fail: no swap at FLOOR or above; below FLOOR the swap goes on (said)
  h. the post-check, the install or the version check fails: rolled back offline from the kept wheels, inside the swap guard
  i. the pretest fails (the solver pairing, a missing internal, Node) / the wheels do not unpack: FAILED HERE, no swap
  j. the solver missing on a current yt-dlp: the same version again with its solver; a newer hand-installed one: never a downgrade
  k. offline (PyPI unreadable): OK kept at FLOOR, OFF below it; the download / the way back fails: kept / OFF
  l. rollback by hand: back on the kept version (its solver gone with it), that version left for 7 days; main()'s --for-pid
  m. the child's real code on a fake yt_dlp package: pairing, internals, Node, the test lookup's 720-1080p rule, its options
  n. canary_opts(): fetch's own lookup options - no login, no proxy, no logger, _FAST_FMT; no yt_dlp import
  o. lines() / check(): YT-DLP OLD, YT-DLP SOLVER, NODE TOO OLD, FAILED HERE; quiet when current; ONE line
  p. hook(): a run outside the tool folder or with YTA_YTDEPS=0 starts no update and says the versions line
  q. the wiring: preflight carries ytdeps.lines(); requirements.txt names yt-dlp[default] with no version; the fetch hook sits in
     fetch() inside its lock and turn, before subject_films; setup.ps1 / setup.sh (Node 22+, ensure --no-canary after the
     licence); joblock.sourcing_turn(grace=False) frees the line at once
  r. app/server.py _stale: a yt-dlp swap under an imported yt_dlp = 'yt-dlp a -> b'; never imported / unreadable = not stale
  s. round 2 (2026-11-24): a PC on a BAD release leaves it (no 48 h wait, an older good release, the kept one offline, FAILED HERE
     with nothing); below FLOOR with nothing to take = FAILED HERE; the studio asked BEFORE the downloads (imported + busy = NOT NOW
     at once, never imported = no restart); a swap killed half-way: due, said, made whole by the next ensure; a day's wait after an
     inconclusive test video / a failed download; hook()'s ensure started out of the run's process tree, its verdict from a file;
     main --result; the child's truststore; the Node probe; save_state's retry; /api/version's ytdlp + busy"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, json, os, shutil, sys, tempfile, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from studio import ytdeps as Y                                           # noqa: E402

N, FAILED = [0], []


def ok(cond, msg):
    N[0] += 1
    print(("  ok   " if cond else "  FAIL ") + msg, flush=True)
    if not cond:
        FAILED.append(msg)


TMP = tempfile.mkdtemp(prefix="ytdeps_st_")
CWD0 = os.getcwd()
REAL = {k: getattr(Y, k) for k in ("VENV", "ROOT", "BAD")}
T0 = 1_800_000_000.0
CLOCK = {"t": T0}
EV = []                                                                  # what happened, in order
W = {}                                                                   # the fake PC
EJS_OF = {"2026.8.19": "0.8.0", "2026.10.26": "0.8.0", "2026.11.10": "0.8.0", "2026.11.20": "0.9.0", "2026.11.24": "0.9.0"}
WN = [0]
REL = {"2026.8.19": (2400, ">=3.9"), "2026.10.26": (700, ">=3.11"), "2026.11.20": (72, ">=3.11")}


def iso(ts):
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(ts)) + ".123456Z"


def pypi_json(rel, t):
    """{ver: (hours old, requires_python[, yanked])} -> PyPI's JSON shape (two files per release, the older upload counts)"""
    out = {}
    for v, spec in rel.items():
        h, py, y = spec[0], spec[1], (spec[2] if len(spec) > 2 else False)
        out[v] = [{"upload_time_iso_8601": iso(t - h * 3600), "requires_python": py, "yanked": y},
                  {"upload_time_iso_8601": iso(t - h * 3600 + 120), "requires_python": py, "yanked": y}]
    return {"info": {"version": max(rel, key=Y.vkey)}, "releases": out}


def world(cur="2026.8.19", ejs=None, rel=None, node="v24.1.0", state=None, **kw):
    """a fresh fake PC: its installed versions, PyPI's answer, Node, an empty (or given) state folder"""
    WN[0] += 1
    Y.VENV = os.path.join(TMP, f"venv{WN[0]}")
    EV.clear()
    W.clear()
    W.update(meta={"yt-dlp": cur, "yt-dlp-ejs": ejs}, node=node, child={}, busy="", restart="", t_rel=CLOCK["t"],
             rel=dict(REL if rel is None else rel))
    W.update(kw)
    Y._META = W["meta"]
    if state is not None:
        Y.save_state(state)
    return W


def fresh_state(*vers, at=None):
    """PyPI read an hour ago with these releases (REL's ages)"""
    t = CLOCK["t"] if at is None else at
    rel = {v: {"at": t - REL.get(v, (72,))[0] * 3600, "py": REL.get(v, (0, ">=3.11"))[1]} for v in vers}
    nv = max(rel, key=Y.vkey)
    return {"pypi_at": t - 3600, "releases": rel, "newest": {"ver": nv, "at": rel[nv]["at"]}}


def f_pypi():
    EV.append(("pypi",))
    if W.get("pypi_down"):
        raise ConnectionError("no internet (a fake)")
    return pypi_json(W["rel"], W["t_rel"])


def f_pip(args):
    EV.append(("pip",) + tuple(args))
    cmd, reqs = args[0], [a for a in args[1:] if "==" in a]
    if cmd == "download":
        d = args[args.index("-d") + 1]
        os.makedirs(d, exist_ok=True)
        for r in reqs:
            name, v = r.split("==")
            if v in W.get("dl_fail", ()):
                return 1, f"ERROR: No matching distribution found for {r}"
            base = name.replace("[default]", "").replace("-", "_")
            open(os.path.join(d, f"{base}-{v}-py3-none-any.whl"), "w").close()
            if name.endswith("[default]") and EJS_OF.get(v):
                open(os.path.join(d, f"yt_dlp_ejs-{EJS_OF[v]}-py3-none-any.whl"), "w").close()
        return 0, "Successfully downloaded"
    if cmd == "install" and "--target" in args:
        return (1, "ERROR: a broken wheel (a fake)") if W.get("unpack_fail") else (0, "Successfully installed")
    if cmd == "install":
        if "--no-index" not in args:
            return 1, "an install from the internet (this test refuses it: the swap is offline)"
        for r in reqs:
            name, v = r.split("==")
            if name == "yt-dlp[default]":
                if W.get("install_fail"):
                    return 1, "ERROR: could not install (a fake)"
                W["meta"]["yt-dlp"], W["meta"]["yt-dlp-ejs"] = v, EJS_OF.get(v)
            elif name == "yt-dlp":
                W["meta"]["yt-dlp"] = v
            elif name == "yt-dlp-ejs":
                W["meta"]["yt-dlp-ejs"] = v
        return 0, "Successfully installed"
    if cmd == "uninstall":
        W["meta"]["yt-dlp-ejs"] = None
        return 0, "Successfully uninstalled"
    return 1, "an unknown pip call"


def f_child(kind, path):
    where = "new" if path else "installed"
    EV.append(("child", kind, where))
    r = W["child"].get((kind, where))
    if r is not None:
        return r
    if kind == "canary":
        return True, {"ok": True, "height": 1080}
    return True, {"ok": True, "ver": W["meta"]["yt-dlp"], "ejs": W["meta"]["yt-dlp-ejs"], "node": True}


def f_restart():
    EV.append(("restart",))
    return W.get("restart", "")


def f_studio():
    EV.append(("studio",))
    return W.get("studio") or {"runs": False}                   # (round 3: no studio unless a check says so - verdicts as written)


@contextlib.contextmanager
def f_locks(for_pid):
    EV.append(("guard", "in", for_pid))
    try:
        yield
    finally:
        EV.append(("guard", "out", for_pid))


def label(e):
    if e[0] == "pip":
        a = e[1:]
        if a[0] == "download":
            return "download " + " ".join(x for x in a if "==" in x)
        if a[0] == "install":
            return ("unpack " if "--target" in a else "install ") + " ".join(x for x in a if "==" in x)
        return a[0]
    return " ".join(map(str, e))


def pips():
    return [e for e in EV if e[0] == "pip"]


def swaps():
    return [e for e in EV if e[0] == "pip" and e[1] == "install" and "--target" not in e]


Y._PIP, Y._CHILD, Y._PYPI, Y._NOW, Y._RESTART, Y._LOCKS = f_pip, f_child, f_pypi, (lambda: CLOCK["t"]), f_restart, f_locks
Y._BUSY = lambda for_pid: W.get("busy", "")
Y._STUDIO = f_studio
Y._NODE = lambda: W.get("node", "")
Y._WANT = {"2026.8.19": "0.8.0", "2026.10.26": "0.8.0", "2026.11.10": "0.8.0", "2026.11.20": "0.9.0", "2026.11.24": "0.9.0"}
Y.BAD = ()                   # (the worlds below start with no BAD release, whatever the studio ships - 2026-11-25: 2026.10.26)
H = 3600

try:
    # ------------------------------------------------------------------------------------------------------------------ a
    print("a. due()")
    world("2026.8.19")
    ok(Y.due(), "2026.8.19 is below FLOOR 2026.10.26: due")
    world("2026.11.20", "0.9.0", state=fresh_state("2026.10.26", "2026.11.20"))
    ok(not Y.due(), "current (2026.11.20 + its solver 0.9.0, PyPI read an hour ago): not due")
    st = fresh_state("2026.10.26")
    st["releases"]["2026.11.24"] = {"at": CLOCK["t"] - 10 * H, "py": ">=3.11"}
    world("2026.10.26", "0.8.0", state=st)
    ok(not Y.due(), "a newer stable only 10 h old (under MATURE_H 48): not due")
    CLOCK["t"] += 40 * H
    st["pypi_at"] = CLOCK["t"] - H
    Y.save_state(st)
    ok(Y.due(), "the same stable 50 h old (PyPI read an hour ago): due")
    CLOCK["t"] = T0
    st = fresh_state("2026.11.20")
    st["pypi_at"] = CLOCK["t"] - 25 * H
    world("2026.11.20", "0.9.0", state=st)
    ok(Y.due(), "PyPI last read 25 h ago: due")
    st["pypi_fail_at"] = CLOCK["t"] - 1800
    Y.save_state(st)
    ok(not Y.due(), "... but a read failed 30 min ago: not due (no PyPI wait at every fetch start while offline)")
    world("2026.10.26", None, state=fresh_state("2026.10.26"))
    ok(Y.due(), "its puzzle solver missing (2026.10.26 wants yt-dlp-ejs 0.8.0): due")
    world("2026.10.26", "0.7.0", state=fresh_state("2026.10.26"))
    ok(Y.due(), "solver 0.7.0 for a yt-dlp that wants 0.8.0: due")
    Y.BAD = ("2026.11.20",)
    st = fresh_state("2026.10.26", "2026.11.20")
    st["releases"]["2026.11.10"] = {"at": CLOCK["t"] - 200 * H, "py": ">=3.11"}
    world("2026.10.26", "0.8.0", state=st)
    ok(Y.due(), "a BAD newest (2026.11.20) - the stable before it (2026.11.10) is newer than this PC's: due")
    ok(Y.pick(Y.load_state(), "2026.10.26") == ("2026.11.10", None), "pick(): a BAD newest falls back to the stable before it")
    Y.BAD = ()
    world(None)
    ok(not Y.due(), "no yt-dlp at all: never due (setup's job - never a pip run inside a fetch)")

    # ------------------------------------------------------------------------------------------------------------------ b
    print("b. PyPI's answer")
    world("2026.10.26", "0.8.0", rel={"2026.10.26": (700, ">=3.11"), "2026.11.20": (72, ">=3.11"),
                                      "2026.11.21.123456.dev0": (1, ">=3.11"), "2026.11.22rc1": (1, ">=3.11"),
                                      "2026.11.23": (5, ">=3.11", True)})
    st = Y.read_pypi({})
    ok(set(st["releases"]) == {"2026.10.26", "2026.11.20"}, f"stable releases only - no .dev / rc tag, an all-yanked release left out "
                                                            f"({sorted(st['releases'])})")
    ok(st["newest"]["ver"] == "2026.11.20" and abs(st["newest"]["at"] - (T0 - 72 * H)) < 1,
       "the newest stable + its first upload time (UTC, the older of its files)")
    ok(st["releases"]["2026.11.20"]["py"] == ">=3.11" and st["pypi_at"] == CLOCK["t"], "Requires-Python and the read's time kept")
    EV.clear()
    Y.read_pypi(st)
    ok(not EV, "read again within the day: no PyPI request")

    # ------------------------------------------------------------------------------------------------------------------ c
    print("c. Python 3.10")
    Y._PYV = (3, 10)
    world("2026.8.19")
    code, line = Y.ensure()
    ok(code == 2 and line.startswith("YT-DLP: OFF - this studio's Python 3.10 is too old for yt-dlp 2026.11.20 (it needs >=3.11)")
       and "run setup again" in line and not pips(), f"Python 3.10 below FLOOR: the OFF line, exit 2, no pip at all ({line})")
    ok(not Y.check()[0] and "cannot take 2026.10.26 (it needs >=3.11)" in Y.check()[1], "check() says the Python too")
    Y._PYV = None

    # ------------------------------------------------------------------------------------------------------------------ d
    print("d. NOT NOW")
    from studio import aptrack as AT, joblock as JL, ytlock as YL
    SRC = {}
    KEEP = (YL.downloads, YL.holder, YL._tickets, AT.sourcing, JL.queue)
    YL.downloads = lambda: list(SRC.get("downloads", ()))
    YL.holder = lambda: SRC.get("holder")
    YL._tickets = lambda: list(SRC.get("tickets", ()))
    AT.sourcing = lambda fresh=False, max_age=5: list(SRC.get("sourcing", ()))
    JL.queue = lambda: list(SRC.get("queue", ()))
    RT = os.path.join(TMP, "root")
    for s, pid in (("mine", 4242), ("other", 999)):
        os.makedirs(os.path.join(RT, "projects", s), exist_ok=True)
        json.dump({"pid": pid, "what": "footage fetch (studio.fetch)", "started": time.time()},
                  open(os.path.join(RT, "projects", s, ".fetch.lock"), "w"))
    json.dump({"title": "My yacht video", "status": "running"}, open(os.path.join(RT, "projects", "mine", "job.json"), "w"))
    Y.ROOT, Y._BUSY = RT, None
    try:
        for name, src, want in (
                ("a footage run", {"sourcing": [{"what": 'clips are being downloaded for "other"'}]},
                 'clips are being downloaded for "other"'),
                ("a download job's mark", {"downloads": [{"pid": 999, "what": 'the clip download for "other"'}]},
                 'the clip download for "other" is running'),
                ("the YouTube lock's holder", {"holder": {"pid": 999, "what": None, "argv": "studio.shorts find x"}},
                 "a YouTube lookup holds this PC's YouTube lock (studio.shorts find x)"),
                ("a lookup in the YouTube queue", {"tickets": ["00000000000000000001-999-1.t"]},
                 "a YouTube lookup is waiting for this PC's YouTube lock"),
                ("a video sourcing in the footage line", {"queue": [{"slug": "other", "turn": True}]},
                 'the video "other" is sourcing its footage'),
                ("a video whose footage step is not over", {"queue": [{"slug": "other", "state": "grace"}]},
                 'the video "other" may redo some of its footage (its footage step is not over)')):
            SRC.clear()
            SRC.update(src)
            world("2026.8.19")
            code, line = Y.ensure(for_pid=4242)
            ok(code == 3 and line == f"YT-DLP: NOT NOW - {want}" and not pips(), f"{name}: NOT NOW, exit 3, no pip ({line})")
        SRC.clear()
        SRC.update(sourcing=[{"what": 'clips are being downloaded for "mine"'}, {"what": '"My yacht video" is finding footage'},
                             {"what": 'the clip download for "mine" is running'}],
                   downloads=[{"pid": 4242, "what": 'the clip download for "mine"'}], holder={"pid": 4242, "what": None, "argv": "x"},
                   tickets=["00000000000000000002-4242-7.t"], queue=[{"slug": "mine", "turn": True}])
        ok(Y.busy(4242) == "", "the asking run (--for-pid 4242: its lock, its title, its download mark, its lock and ticket, its turn) "
                               "is never what runs")
        ok(Y.busy(None) != "", f"... the very same things without --for-pid count ({Y.busy(None)})")
        world("2026.8.19")
        code, line = Y.ensure(for_pid=4242)
        ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.8.19 -> 2026.11.20"), f"so the asking run's own update goes on ({line})")
    finally:
        YL.downloads, YL.holder, YL._tickets, AT.sourcing, JL.queue = KEEP
        Y._BUSY = lambda for_pid: W.get("busy", "")
        Y.ROOT = REAL["ROOT"]
    world("2026.8.19")
    lk = Y._Lock()
    held = lk.acquire()
    code, line = Y.ensure()
    lk.release()
    ok(held and code == 3 and line == "YT-DLP: NOT NOW - another yt-dlp update runs on this PC" and not EV,
       "another ensure holds .venv/ytdlp.lock: NOT NOW, nothing done")

    # ------------------------------------------------------------------------------------------------------------------ e
    print("e. the happy path")
    world("2026.8.19")
    os.makedirs(os.path.join(Y.VENV, "ytdlp_wheels", "2026.1.1"))
    code, line = Y.ensure(for_pid=4242)
    want = ["pypi", "studio", "download yt-dlp[default]==2026.11.20", "download yt-dlp==2026.8.19",
            "unpack yt-dlp==2026.11.20 yt-dlp-ejs==0.9.0", "child pretest new", "child canary new", "studio", "guard in 4242",
            "studio", "install yt-dlp[default]==2026.11.20", "child post installed", "guard out 4242", "studio"]
    ok([label(e) for e in EV] == want, "in this order: PyPI, the studio asked (before any download: its own yt-dlp downloads), the "
                                       "download, the way back, the pretest (a temp folder), the test video, the studio asked again, "
                                       "the guard, the studio asked once more inside it (round 4: nothing starts between), the swap, "
                                       "the post-check, then the studio's restart (round 3: AFTER the swap)" +
       ("" if [label(e) for e in EV] == want else f" - got {[label(e) for e in EV]}"))
    ok(all("--only-binary" in e for e in EV if e[0] == "pip" and e[1] == "download")
       and "--no-deps" in next(e for e in EV if e[0] == "pip" and e[1] == "download" and "yt-dlp==2026.8.19" in e),
       "downloads are wheels only (the swap installs offline); the way back has no dependencies")
    sw = swaps()
    ok(len(sw) == 1 and "--no-index" in sw[0] and os.path.join("ytdlp_wheels", "2026.11.20") in sw[0][sw[0].index("--find-links") + 1],
       "the swap: pip --no-index from the tested wheels only")
    ok(code == 0 and line == "YT-DLP: UPDATED 2026.8.19 -> 2026.11.20 (ejs 0.9.0) - the test video came in 1080p", f"the verdict: {line}")
    st = Y.load_state()
    ok(st.get("from") == "2026.8.19" and st.get("to") == "2026.11.20" and st.get("verdict") == line and st.get("pypi_at") == CLOCK["t"]
       and st["newest"]["ver"] == "2026.11.20", "the state: from / to, the verdict, PyPI's read and its newest")
    ok(sorted(os.listdir(os.path.join(Y.VENV, "ytdlp_wheels"))) == ["2026.11.20", "2026.8.19"], "wheels kept for 2 versions (an older "
                                                                                                    "one removed)")
    ok(W["meta"] == {"yt-dlp": "2026.11.20", "yt-dlp-ejs": "0.9.0"} and not Y.due(), "installed with its solver; not due any more")
    EV.clear()
    code, line = Y.ensure()
    ok(code == 0 and line == "YT-DLP: OK - 2026.11.20 is current (ejs 0.9.0)" and not EV, f"a second run: OK, no PyPI, no pip ({line})")
    world("2026.8.19", restart="the studio is busy with a Premiere Pro export", studio={"runs": True, "ytdlp": True, "busy": "",
                                                                                         "ytbusy": ""})
    code, line = Y.ensure()
    ok(code == 0 and line.endswith(" - the studio takes it at its next restart (the studio is busy with a Premiere Pro export)")
       and len(swaps()) == 1 and EV.index(("restart",)) > EV.index(("guard", "out", None)) and W["meta"]["yt-dlp"] == "2026.11.20",
       f"(round 3) a studio that refuses its restart: the swap is done, the studio takes it at its next restart ({line[-90:]})")
    world("2026.8.19", busy="")
    calls = {"n": 0}

    def busy_late(for_pid):
        calls["n"] += 1
        return "" if calls["n"] == 1 else 'clips are being downloaded for "late"'
    Y._BUSY = busy_late
    code, line = Y.ensure()
    Y._BUSY = lambda for_pid: W.get("busy", "")
    ok(code == 3 and 'for "late"' in line and not swaps() and ("restart",) not in EV,
       "a download that started during the test: asked again before the swap - NOT NOW, no restart, no swap")

    # ------------------------------------------------------------------------------------------------------------------ f
    print("f. the test video fails on the new version")
    REL["2026.11.10"] = (200, ">=3.11")
    world("2026.10.26", "0.8.0")
    W["child"][("canary", "new")] = (False, {"ok": False, "why": "RuntimeError: the test video came in at 360p, not 720-1080p"})
    code, line = Y.ensure()
    ok(code == 2 and line.startswith("YT-DLP FAILED HERE - 2026.11.20: the test video failed on it (RuntimeError: the test video came "
                                     "in at 360p") and "still works on 2026.10.26" in line and not swaps()
       and ("child", "canary", "installed") in EV, f"new fails, the installed one passes: no swap, exit 2 ({line[:120]})")
    f = (Y.load_state().get("failed") or {}).get("2026.11.20") or {}
    ok(abs(float(f.get("retry_at") or 0) - (CLOCK["t"] + 7 * 24 * H)) < 1, "remembered: tried again in 7 days")
    ok(any(x.startswith("YT-DLP FAILED HERE - 2026.11.20") for x in Y.lines()), "the preflight shows it while it waits")
    W["child"].pop(("canary", "new"))
    EV.clear()
    code, line = Y.ensure()
    ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.10.26 -> 2026.11.10"), f"the next run takes the stable before it ({line})")
    ok(not any(x.startswith("YT-DLP FAILED HERE") for x in Y.lines()), "... and the preflight line is gone")
    CLOCK["t"] += 7 * 24 * H + 60
    EV.clear()
    code, line = Y.ensure()
    ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.11.10 -> 2026.11.20"), f"after the 7 days the failed one is tried again "
                                                                                 f"({line})")
    CLOCK["t"] = T0
    del REL["2026.11.10"]

    # ------------------------------------------------------------------------------------------------------------------ g
    print("g. the test video fails on both")
    bad = (False, {"ok": False, "why": "DownloadError: This video is not available"})
    world("2026.10.26", "0.8.0")
    W["child"].update({("canary", "new"): bad, ("canary", "installed"): bad})
    code, line = Y.ensure()
    ok(code == 0 and "2026.10.26 kept (the test video failed on 2026.11.20 and on 2026.10.26 too" in line and not swaps()
       and "2026.11.20" not in (Y.load_state().get("failed") or {}), f"at FLOOR: no swap, nothing marked failed ({line[:110]})")
    world("2026.8.19")
    W["child"].update({("canary", "new"): bad, ("canary", "installed"): bad})
    code, line = Y.ensure()
    ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.8.19 -> 2026.11.20 (ejs 0.9.0) - the test video failed on both versions")
       and len(swaps()) == 1, f"below FLOOR: inconclusive, the swap goes on and says so ({line[:120]})")

    # ------------------------------------------------------------------------------------------------------------------ h
    print("h. a failed swap rolls back")
    for name, kw, child in (("the post-check fails", {}, (False, {"ok": False, "why": "ImportError: cannot import name 'FragmentFD'"})),
                            ("pip's install fails", {"install_fail": True}, None),
                            ("another version answers", {}, (True, {"ok": True, "ver": "2026.10.26", "ejs": "0.8.0"}))):
        world("2026.10.26", "0.8.0", **kw)
        if child:
            W["child"][("post", "installed")] = child
        code, line = Y.ensure()
        sw = swaps()
        rb = sw[-1] if sw else ()
        ok(code == 2 and line.startswith("YT-DLP FAILED HERE - 2026.11.20: the installed 2026.11.20 did not pass its check")
           and "YT-DLP: back on 2026.10.26" in line and W["meta"] == {"yt-dlp": "2026.10.26", "yt-dlp-ejs": "0.8.0"},
           f"{name}: back on 2026.10.26 + its solver 0.8.0 ({line[:150]})")
        ok(len(sw) == 2 and "--no-index" in rb and "--force-reinstall" in rb and "yt-dlp==2026.10.26" in rb and "yt-dlp-ejs==0.8.0" in rb
           and os.path.join("ytdlp_wheels", "2026.10.26") in rb[rb.index("--find-links") + 1]
           and EV.index(rb) < EV.index(("guard", "out", None)), f"{name}: offline from the kept wheels, inside the swap guard")

    # ------------------------------------------------------------------------------------------------------------------ i
    print("i. the pretest fails")
    for name, kw, child, why in (
            ("the solver pairing", {}, (False, {"ok": False, "why": "RuntimeError: its puzzle solver yt-dlp-ejs is 0.7.0 - this yt-dlp "
                                                                    "wants 0.9.0"}), "its pretest failed (RuntimeError: its puzzle"),
            ("a missing internal", {}, (False, {"ok": False, "why": "ImportError: cannot import name 'download_range_func' from "
                                                                    "'yt_dlp.utils'"}), "its pretest failed (ImportError"),
            ("this PC's Node", {}, (True, {"ok": True, "node": False}), "it does not take this PC's Node v24.1.0"),
            ("the wheels", {"unpack_fail": True}, None, "its wheels did not unpack")):
        world("2026.10.26", "0.8.0", **kw)
        if child:
            W["child"][("pretest", "new")] = child
        code, line = Y.ensure()
        ok(code == 2 and line.startswith(f"YT-DLP FAILED HERE - 2026.11.20: {why}") and not swaps()
           and ("child", "canary", "new") not in EV and ("restart",) not in EV, f"{name}: FAILED HERE, no test video, no swap")

    # ------------------------------------------------------------------------------------------------------------------ j
    print("j. the solver missing on a current yt-dlp; never a downgrade")
    world("2026.11.20", None, state=fresh_state("2026.10.26", "2026.11.20"))
    code, line = Y.ensure()
    ok(code == 0 and line == "YT-DLP: OK - 2026.11.20 now has the puzzle solver it was built for (yt-dlp-ejs 0.9.0)"
       and [label(e) for e in pips()] == ["download yt-dlp[default]==2026.11.20", "unpack yt-dlp==2026.11.20 yt-dlp-ejs==0.9.0",
                                          "install yt-dlp[default]==2026.11.20"]
       and ("child", "canary", "new") not in EV and W["meta"]["yt-dlp-ejs"] == "0.9.0",
       f"the same version again with its solver: no way back to download, no test video ({line})")
    world("2026.11.24", "0.9.0", state=fresh_state("2026.10.26", "2026.11.20"))
    code, line = Y.ensure()
    ok(code == 0 and line == "YT-DLP: OK - 2026.11.24 is current (ejs 0.9.0)" and not pips(), "a newer hand-installed yt-dlp: never a "
                                                                                             "downgrade")
    world("2026.11.24", "0.7.0", state=fresh_state("2026.10.26", "2026.11.20"))
    code, line = Y.ensure()
    ok(code == 0 and line.startswith("YT-DLP: OK - 2026.11.24 now has the puzzle solver") and
       all("2026.11.20" not in label(e) for e in pips()), "... with a wrong solver: 2026.11.24 again with its own, never 2026.11.20")

    # ------------------------------------------------------------------------------------------------------------------ k
    print("k. offline")
    world("2026.10.26", "0.8.0", pypi_down=True)
    code, line = Y.ensure()
    ok(code == 0 and line == "YT-DLP: OK - 2026.10.26 kept (PyPI could not be read (ConnectionError))" and not pips()
       and Y.load_state().get("pypi_fail_at") == CLOCK["t"] and not Y.due(), "at FLOOR: OK kept, no pip; not due again for an hour")
    world("2026.8.19", pypi_down=True)
    code, line = Y.ensure()
    ok(code == 2 and line == "YT-DLP: OFF - PyPI could not be read (ConnectionError) - run python -m studio.ytdeps ensure again when this "
                             "PC is online", f"below FLOOR: OFF with its fix ({line})")
    EV.clear()
    Y.ensure()
    ok(EV == [], "tried again within the hour: not even a PyPI request")
    world("2026.10.26", "0.8.0", dl_fail=("2026.11.20",))
    code, line = Y.ensure()
    ok(code == 0 and line.startswith("YT-DLP: OK - 2026.10.26 kept (2026.11.20 could not be downloaded: ERROR: No matching") and
       not swaps() and ("child", "pretest", "new") not in EV, "the download fails: kept, nothing unpacked")
    world("2026.10.26", "0.8.0", dl_fail=("2026.10.26",))
    code, line = Y.ensure()
    ok(code == 0 and "kept (the way back to 2026.10.26 could not be downloaded" in line and not swaps(),
       f"the way back cannot be kept: no swap without it ({line[:110]})")
    world("2026.8.19", dl_fail=("2026.11.20",))
    code, line = Y.ensure()
    ok(code == 2 and line.startswith("YT-DLP: OFF - 2026.11.20 could not be downloaded"), "below FLOOR: OFF")

    # ------------------------------------------------------------------------------------------------------------------ l
    print("l. rollback by hand; main()")
    world("2026.8.19")
    Y.ensure()
    EV.clear()
    rc = Y._rollback_cmd()
    ok(rc == 0 and W["meta"] == {"yt-dlp": "2026.8.19", "yt-dlp-ejs": None}
       and [label(e) for e in EV][:2] == ["studio", "guard in None"],
       "back on 2026.8.19 after the studio's restart, inside the guard; its solver package removed (2026.8.19 ran without one)")
    f = (Y.load_state().get("failed") or {}).get("2026.11.20") or {}
    ok(f.get("why") == "rolled back by hand" and abs(float(f.get("retry_at") or 0) - (CLOCK["t"] + 7 * 24 * H)) < 1,
       "the version left is not taken again for 7 days")
    code, line = Y.ensure()
    ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.8.19 -> 2026.10.26"), f"the next run takes the stable before it ({line[:70]})")
    world("2026.10.26", "0.8.0")
    ok(Y._rollback_cmd() == 2 and not swaps(), "nothing kept to go back to: exit 2, no pip")
    world("2026.8.19")
    Y.ROOT = TMP
    try:
        code = Y.main(["ensure", "--for-pid", "4242", "--no-canary"])
    finally:
        os.chdir(CWD0)
        Y.ROOT = REAL["ROOT"]
    ok(code == 0 and ("guard", "in", 4242) in EV and ("child", "canary", "new") not in EV
       and Y.load_state().get("verdict") == "YT-DLP: UPDATED 2026.8.19 -> 2026.11.20 (ejs 0.9.0)",
       "main(): ensure --for-pid 4242 --no-canary - the run's pid reaches the guard, no test video, no test-video words")

    # ------------------------------------------------------------------------------------------------------------------ m
    print("m. the child's real code on a fake yt_dlp package")
    FK = os.path.join(TMP, "fakepkg")
    FILES = {
        "yt_dlp/__init__.py": "from .YoutubeDL import YoutubeDL\n",
        "yt_dlp/version.py": "__version__ = '2026.11.20'\n",
        "yt_dlp/YoutubeDL.py": (
            "import json, os\n"
            "class YoutubeDL:\n"
            "    def __init__(self, opts):\n        self.opts = opts\n"
            "    def __enter__(self):\n        return self\n"
            "    def __exit__(self, *a):\n        return False\n"
            "    def build_format_selector(self, spec):\n        return None\n"
            "    def extract_info(self, url, download=True):\n"
            "        h = int(os.environ.get('FAKE_HEIGHT', '1080'))\n"
            "        with open(os.environ['FAKE_SEEN'], 'w') as f:\n"
            "            json.dump({'url': url, 'download': download, 'opts': self.opts}, f)\n"
            "        return {'url': 'https://example.invalid/v.mp4' if h else None, 'height': h}\n"),
        "yt_dlp/utils/__init__.py": "def download_range_func(*a):\n    pass\ndef update_url_query(*a):\n    pass\n",
        "yt_dlp/utils/_jsruntime.py": ("import os\nclass _I:\n    def __init__(self, ok):\n        self.supported = ok\n"
                                       "class NodeJsRuntime:\n    @property\n    def info(self):\n"
                                       "        return _I(os.environ.get('FAKE_NODE_OK', '1') == '1')\n"),
        "yt_dlp/networking/__init__.py": "class Request:\n    pass\n",
        "yt_dlp/downloader/__init__.py": "",
        "yt_dlp/downloader/youtube_live_chat.py": "class YoutubeLiveChatFD:\n    pass\n",
        "yt_dlp/downloader/fragment.py": "class FragmentFD:\n    pass\n",
        "yt_dlp/extractor/__init__.py": "", "yt_dlp/extractor/youtube/__init__.py": "", "yt_dlp/extractor/youtube/jsc/__init__.py": "",
        "yt_dlp/extractor/youtube/jsc/_builtin/__init__.py": "", "yt_dlp/extractor/youtube/jsc/_builtin/vendor/__init__.py": "",
        "yt_dlp/extractor/youtube/jsc/_builtin/vendor/_info.py": "# generated\nVERSION = '0.9.0'\nHASHES = {}\n",
        "yt_dlp_ejs/__init__.py": "version = '0.9.0'\n"}
    for rel, txt in FILES.items():
        p = os.path.join(FK, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(txt)
    SEEN = os.path.join(TMP, "seen.json")
    os.environ["FAKE_SEEN"] = SEEN

    def child(kind):
        for dp, dn, fn in os.walk(FK):                                   # (a rewritten file of the same size could load its old .pyc)
            if os.path.basename(dp) == "__pycache__":
                shutil.rmtree(dp, ignore_errors=True)
        return Y._child(kind, FK)
    Y._CHILD = None
    try:
        good, d = child("pretest")
        ok(good and d.get("ver") == "2026.11.20" and d.get("ejs") == "0.9.0" and d.get("ejs_want") == "0.9.0" and d.get("node") is True,
           f"pretest: the package from the temp folder first, every internal there, the solver matched, Node supported ({d})")
        open(os.path.join(FK, "yt_dlp_ejs", "__init__.py"), "w").write("version = '0.8.0'  # an older minor\n")
        good, d = child("pretest")
        ok(not good and "its puzzle solver yt-dlp-ejs is 0.8.0 - this yt-dlp wants 0.9.0" in str(d.get("why")),
           f"a solver of another minor version fails the pretest ({d.get('why')})")
        open(os.path.join(FK, "yt_dlp_ejs", "__init__.py"), "w").write("version = '0.9.0'\n")
        os.rename(os.path.join(FK, "yt_dlp", "downloader", "fragment.py"), os.path.join(FK, "yt_dlp", "downloader", "fragment.bak"))
        good, d = child("pretest")
        ok(not good and "fragment" in str(d.get("why")), f"a missing internal (FragmentFD) fails the pretest ({d.get('why')})")
        os.rename(os.path.join(FK, "yt_dlp", "downloader", "fragment.bak"), os.path.join(FK, "yt_dlp", "downloader", "fragment.py"))
        os.environ["FAKE_NODE_OK"] = "0"
        good, d = child("pretest")
        ok(good and d.get("node") is False, "a Node this yt-dlp does not support: reported (node False) - the parent decides")
        os.environ.pop("FAKE_NODE_OK", None)
        os.environ["FAKE_HEIGHT"] = "1080"
        good, d = child("canary")
        seen = json.load(open(SEEN, encoding="utf-8")) if os.path.exists(SEEN) else {}
        o = seen.get("opts") or {}
        from studio import fetch as F
        ok(good and d.get("height") == 1080 and seen.get("url") == f"https://www.youtube.com/watch?v={Y.CANARY}"
           and seen.get("download") is False and o.get("format") == F._FAST_FMT and not ({"cookiefile", "cookiesfrombrowser", "proxy",
                                                                                         "logger"} & set(o)),
           "the test lookup: the canary video, no download, fetch's _FAST_FMT, signed out, no proxy")
        os.environ["FAKE_HEIGHT"] = "360"
        good, d = child("canary")
        ok(not good and d.get("height") == 360 and "came in at 360p, not 720-1080p" in str(d.get("why")), "360p: the test fails")
        os.environ["FAKE_HEIGHT"] = "0"
        good, d = child("canary")
        ok(not good, "no stream at all: the test fails")
    finally:
        Y._CHILD = f_child
        for k in ("FAKE_HEIGHT", "FAKE_NODE_OK", "FAKE_SEEN"):
            os.environ.pop(k, None)

    # ------------------------------------------------------------------------------------------------------------------ n
    print("n. canary_opts()")
    o = Y.canary_opts()
    ok(o.get("format") == F._FAST_FMT and o.get("noplaylist") is True and o.get("js_runtimes") == {"node": {}}
       and "ejs:github" in (o.get("remote_components") or []) and o.get("socket_timeout")
       and not ({"cookiefile", "cookiesfrombrowser", "proxy", "logger", "sleep_interval", "max_sleep_interval"} & set(o))
       and json.loads(json.dumps(o)) == o, f"fetch's own lookup options, plain values: no login, no proxy, no logger, no download sleeps "
                                           f"({sorted(o)})")

    # ------------------------------------------------------------------------------------------------------------------ o
    print("o. lines() / check()")
    world("2026.8.19", None, node="v20.11.0")
    L = Y.lines()
    ok(any(x.startswith("YT-DLP OLD: 2026.8.19 is older than the studio's tested 2026.10.26 - YouTube gives this PC 360p or nothing")
           and "run python -m studio.ytdeps ensure yourself, in the background" in x for x in L), "YT-DLP OLD")
    ok(any(x.startswith("YT-DLP SOLVER: its puzzle solver yt-dlp-ejs is missing - yt-dlp 2026.8.19 wants 0.8.0") for x in L),
       "YT-DLP SOLVER")
    ok(any(x.startswith("NODE TOO OLD: v20.11.0 - yt-dlp needs Node 22+ for YouTube's player puzzle") and "(visionos)" in x
           and "winget upgrade --id OpenJS.NodeJS.LTS" in x and "brew upgrade node" in x and "app.open --restart" in x for x in L),
       "NODE TOO OLD with the winget / brew line")
    world("2026.10.26", "0.8.0", node="")
    ok(Y.lines() == ["NODE TOO OLD: Node is missing - yt-dlp needs Node 22+ for YouTube's player puzzle; below that it silently uses "
                     "only its one JS-less player (visionos), so made-for-kids uploads come in 360p or not at all on ANY yt-dlp - "
                     + Y.NODE_FIX], "Node missing: that line alone")
    world("2026.11.20", "0.9.0", node="v24.1.0")
    ok(Y.lines() == [], "everything current: quiet")
    good, line = Y.check()
    ok(good and line.startswith("YT-DLP: OK - yt-dlp 2026.11.20 (ejs 0.9.0, node v24.1.0, Python ") and "\n" not in line,
       f"check(): ONE line ({line})")
    world("2026.8.19", None, node="v20.11.0")
    good, line = Y.check()
    ok(not good and line.startswith("YT-DLP: NOT CURRENT - yt-dlp 2026.8.19 (ejs -, node v20.11.0") and "Node v20.11.0 is below 22" in line
       and line.endswith("python -m studio.ytdeps ensure") and "\n" not in line, f"check(): NOT CURRENT in one line ({line[:90]})")

    # ------------------------------------------------------------------------------------------------------------------ p
    print("p. hook()")
    said, ran = [], []
    real_run = Y.subprocess.run

    def no_child(*a, **k):
        ran.append(a)
        raise AssertionError("a child ensure in a test")
    Y.subprocess.run = no_child
    try:
        world("2026.8.19")
        Y.ROOT = os.path.join(TMP, "elsewhere")
        Y.hook(said.append)
        ok(not ran and said == ["[fetch] yt-dlp 2026.8.19 (ejs -, node v24.1.0)"],
           f"a run outside the tool folder (a selftest's fetch in a temp folder): no update, the versions line ({said})")
        said.clear()
        Y.ROOT = os.getcwd()
        os.environ["YTA_YTDEPS"] = "0"
        Y.hook(said.append)
        ok(not ran and said == ["[fetch] yt-dlp 2026.8.19 (ejs -, node v24.1.0)"], "YTA_YTDEPS=0: no update")
    finally:
        os.environ.pop("YTA_YTDEPS", None)
        Y.subprocess.run = real_run
        Y.ROOT = REAL["ROOT"]

    # ------------------------------------------------------------------------------------------------------------------ q
    print("q. the wiring")
    rd = lambda rel: open(os.path.join(ROOT, rel), encoding="utf-8").read()  # noqa: E731
    pf = rd("studio/preflight.py")
    ok("warn += _yd.lines()" in pf and pf.index("warn += proxy_login_lines()") < pf.index("warn += _yd.lines()"),
       "studio/preflight.py: warn += ytdeps.lines(), next to the proxy lines")
    req = [x.strip() for x in rd("requirements.txt").splitlines() if x.strip() and not x.strip().startswith("#")]
    ok("yt-dlp[default]" in req and not [x for x in req if x.startswith("yt-dlp") and x != "yt-dlp[default]"],
       "requirements.txt: yt-dlp[default] and no version (autoupdate's pip -r never swaps it under a running fetch)")
    fe = rd("studio/fetch.py")
    a, h = fe.index("def fetch(slug, redo=None"), fe.index("ytdeps.hook(netproxy.say)")
    b, c = fe.index("with joblock.hold(slug", a), fe.index("subject_films(slug)", a)
    ok(a < b < h < c and "if _AS_MAIN:" in fe[b:h] and '\n_AS_MAIN = __name__ == "__main__"' in fe[:a] and "turn" in fe[b:fe.index("\n", b)]
       and fe.count('if __name__ == "__main__":') == 1,
       "studio/fetch.py: the hook inside fetch()'s lock and turn, before subject_films - only in a python -m studio.fetch run")
    ps, sh = rd("setup.ps1"), rd("setup.sh")
    ok("winget upgrade --id OpenJS.NodeJS.LTS" in ps and "-lt 22" in ps and ps.index("yta_license.py") < ps.index("gpu_setup.py ensure")
       < ps.index("-m studio.ytdeps ensure --no-canary") < ps.index("$ErrorActionPreference = $eap", ps.index("gpu_setup.py ensure")),
       "setup.ps1: Node below 22 upgraded; ensure --no-canary after the licence and the GPU check, pip's warnings never stop it")
    ok("brew upgrade node" in sh and '-lt 22' in sh and sh.index("yta_license.py") < sh.index("-m studio.ytdeps ensure --no-canary || true"),
       "setup.sh: Node below 22 upgraded; ensure --no-canary after the licence, never stops the setup")
    QT = os.path.join(TMP, "jl")
    os.makedirs(QT)
    os.chdir(QT)
    try:
        with JL.sourcing_turn("_ytdeps_t", say=lambda m: None, grace=False):
            inside = os.path.exists(os.path.join(QT, JL.QDIR, "_ytdeps_t.json"))
        gone = not os.path.exists(os.path.join(QT, JL.QDIR, "_ytdeps_t.json"))
        with JL.sourcing_turn("_ytdeps_g", say=lambda m: None):
            pass
        kept = json.load(open(os.path.join(QT, JL.QDIR, "_ytdeps_g.json"), encoding="utf-8")).get("state") == "grace"
    finally:
        os.chdir(CWD0)
    ok(inside and gone and kept, "joblock.sourcing_turn(grace=False): its ticket goes at once (a fetch's own turn keeps its grace)")

    ok("yt_dlp" not in sys.modules, "this whole test: yt_dlp never imported in this process (the children did it)")

    # ------------------------------------------------------------------------------------------------------------------ r
    print("r. app/server.py's stale check")
    import importlib.metadata as IM
    from app import server as S
    real_version = IM.version
    pre = "yt_dlp" in sys.modules
    orig = {k: sys.modules.get(k) for k in ("yt_dlp", "yt_dlp.version")}
    try:
        if not pre:
            ok(S._ytdlp_changed() == [], "a server process that never imported yt_dlp: nothing to restart")
        fake, fv = types.ModuleType("yt_dlp"), types.ModuleType("yt_dlp.version")
        fv.__version__ = "2026.08.19"
        sys.modules["yt_dlp"], sys.modules["yt_dlp.version"] = fake, fv
        IM.version = lambda name: "2026.8.19" if name == "yt-dlp" else real_version(name)
        ok(S._ytdlp_changed() == [], "the same version (2026.08.19 = 2026.8.19): not stale")
        IM.version = lambda name: "2026.11.20" if name == "yt-dlp" else real_version(name)
        ok(S._ytdlp_changed() == ["yt-dlp 2026.08.19 -> 2026.11.20"] and S._stale(S.LOADED) == (True, ["yt-dlp 2026.08.19 -> 2026.11.20"]),
           "a swap under an imported yt_dlp: stale, 'yt-dlp a -> b' (the Restart banner, app.open --restart, autoupdate)")

        def gone_(name):
            raise IM.PackageNotFoundError(name)
        IM.version = gone_
        ok(S._ytdlp_changed() == [] and S._stale(S.LOADED) == (False, []), "an unreadable version counts as unchanged")
    finally:
        IM.version = real_version
        for k, v in orig.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
    cl = S.app.test_client()
    r1, r2 = cl.get("/api/version"), cl.get("/api/version?busy=1")
    j1, j2 = r1.get_json() or {}, r2.get_json() or {}
    ok(r1.status_code == 200 and j1.get("ytdlp") is ("yt_dlp" in sys.modules) and "busy" not in j1
       and r2.status_code == 200 and "busy" in j2 and isinstance(j2.get("busy"), str),
       f"/api/version says whether this process imported yt_dlp; ?busy=1 adds what a restart would cut off ({sorted(j2)[:12]})")

    # ------------------------------------------------------------------------------------------------------------------ s
    print("s. round 2")
    Y.BAD = ("2026.11.20",)
    REL["2026.11.24"] = (10, ">=3.11")
    world("2026.11.20", "0.9.0")
    code, line = Y.ensure()
    ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.11.20 -> 2026.11.24"),
       f"M1: on a BAD release a newer good one is taken at once - no {Y.MATURE_H} h wait ({line[:90]})")
    del REL["2026.11.24"]
    REL["2026.11.10"] = (200, ">=3.11")
    world("2026.11.20", "0.9.0")
    W["child"][("canary", "new")] = (False, {"ok": False, "why": "DownloadError: This video is not available"})
    code, line = Y.ensure()
    ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.11.20 -> 2026.11.10") and "a release that broke YouTube" in line
       and ("child", "canary", "installed") not in EV and W["meta"]["yt-dlp"] == "2026.11.10",
       f"M1: the BAD release is the newest - the stable before it (a downgrade only away from BAD); the BAD one never judges the "
       f"test video ({line[:150]})")
    del REL["2026.11.10"]
    world("2026.11.20", "0.9.0", rel={"2026.8.19": (2400, ">=3.9"), "2026.11.20": (72, ">=3.11")},
          state={"from": "2026.10.26", "from_ejs": "0.8.0"})
    kd = os.path.join(Y.VENV, "ytdlp_wheels", "2026.10.26")
    os.makedirs(kd)
    for f in ("yt_dlp-2026.10.26-py3-none-any.whl", "yt_dlp_ejs-0.8.0-py3-none-any.whl"):
        open(os.path.join(kd, f), "w").close()
    code, line = Y.ensure()
    sw = swaps()
    ok(code == 0 and line == "YT-DLP: UPDATED 2026.11.20 -> 2026.10.26 - back from a release that broke YouTube (offline, from its kept "
                             "files)" and W["meta"] == {"yt-dlp": "2026.10.26", "yt-dlp-ejs": "0.8.0"} and len(sw) == 1
       and "--no-deps" in sw[0] and "--force-reinstall" in sw[0] and not any(e[1] == "download" for e in pips())
       and ("guard", "in", None) in EV, f"M1: nothing newer fits - the kept one it came from, offline, inside "
                                                                f"the guard ({line[:120]})")
    world("2026.11.20", "0.9.0", rel={"2026.8.19": (2400, ">=3.9"), "2026.11.20": (72, ">=3.11")})
    code, line = Y.ensure()
    ok(code == 2 and line.startswith("YT-DLP FAILED HERE - 2026.11.20 is a release that broke YouTube and no release can replace it")
       and not pips(), f"M1: nothing fits and nothing kept: FAILED HERE, exit 2 - never 'OK' on a BAD release ({line[:120]})")
    Y.BAD = REAL["BAD"]                               # (2026-11-25: the studio's own BAD - a PC on 2026.10.26 takes a newer stable
    world("2026.10.26", "0.8.0", rel={"2026.8.19": (2400, ">=3.9"), "2026.10.26": (700, ">=3.11"),   #  at once, 2 h old)
                                      "2026.11.24": (2, ">=3.11")})
    code, line = Y.ensure()
    ok("2026.10.26" in Y.BAD and code == 0 and line.startswith("YT-DLP: UPDATED 2026.10.26 -> 2026.11.24"),
       f"the studio's own BAD (2026-11-25): 2026.10.26 broke YouTube's player check - a PC on it takes a newer stable 2 h old at "
       f"once, never the {Y.MATURE_H} h wait ({line[:100]})")
    world("2026.10.26", "0.8.0", rel={"2026.8.19": (2400, ">=3.9"), "2026.10.26": (700, ">=3.11")},
          state={"from": "2026.8.19", "from_ejs": "0.8.0"})
    kd = os.path.join(Y.VENV, "ytdlp_wheels", "2026.8.19")
    os.makedirs(kd, exist_ok=True)
    for f in ("yt_dlp-2026.8.19-py3-none-any.whl", "yt_dlp_ejs-0.8.0-py3-none-any.whl"):
        open(os.path.join(kd, f), "w").close()
    code, line = Y.ensure()
    ok(code == 2 and line.startswith("YT-DLP FAILED HERE - 2026.10.26 is a release that broke YouTube")
       and W["meta"]["yt-dlp"] == "2026.10.26" and not swaps(),
       f"the studio's own BAD, nothing newer fits: the kept 2026.8.19 is below FLOOR - never gone back down to ({line[:110]})")
    Y.BAD = ()
    world("2026.8.19", rel={"2026.8.19": (2400, ">=3.9")})
    code, line = Y.ensure()
    ok(code == 2 and line.startswith("YT-DLP FAILED HERE - 2026.8.19 is older than the studio's tested 2026.10.26 and no release can "
                                     "replace it") and not pips(), f"below FLOOR with nothing to take: FAILED HERE, exit 2 ({line[:110]})")
    world("2026.8.19", studio={"runs": True, "ytdlp": True, "busy": 'the video "My page video"', "ytbusy": ""})
    code, line = Y.ensure(for_pid=4242)
    ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.8.19 -> 2026.11.20") and line.endswith(
        " - the studio takes it at its next restart (its Restart banner says so once the video is done)")
       and ("restart",) not in EV and len(swaps()) == 1,
       f"M2 (round 3): a page / Autopilot run - the studio makes ITS video and imported yt_dlp at boot: the swap goes on, no restart, "
       f"its banner later ({line[-60:]})")
    world("2026.8.19", studio={"runs": True, "ytdlp": True, "busy": "a podcast / stream download", "ytbusy": "a podcast / stream download"})
    code, line = Y.ensure(for_pid=4242)
    ok(code == 3 and line.startswith("YT-DLP: NOT NOW - the studio is downloading with yt-dlp (a podcast / stream download)")
       and not pips() and ("restart",) not in EV,
       f"M2 (round 3): the studio's OWN yt-dlp download: NOT NOW before any download or test lookup ({line[:90]})")
    world("2026.8.19", studio={"runs": False})
    code, line = Y.ensure()
    ok(code == 0 and ("restart",) not in EV and len(swaps()) == 1, "no studio running: no restart, the swap goes on")
    world("2026.8.19", studio={"runs": True, "ytdlp": True, "busy": "", "ytbusy": ""})
    code, line = Y.ensure()
    ok(code == 0 and line.endswith(" - the studio restarted to take it") and EV.index(("restart",)) > EV.index(("guard", "out", None)),
       "M2 (round 3): an idle studio restarts AFTER the swap (its boot imports the new yt-dlp) - never before it")
    world("2026.8.19", studio={"runs": True, "old": True})
    code, line = Y.ensure()
    ok(code == 0 and ("restart",) not in EV and len(swaps()) == 1, "a studio from before V3.1 (it cannot restart itself): the swap goes on")

    real_pip = Y._PIP

    def pip_killed(args):
        if args[0] == "install" and "--target" not in args and W.pop("kill", False):
            EV.append(("killed",))
            raise KeyboardInterrupt("the job was cancelled mid-install (a fake)")
        return real_pip(args)
    Y._PIP = pip_killed
    try:
        world("2026.8.19", kill=True)
        try:
            Y.ensure(for_pid=4242)
            killed = False
        except KeyboardInterrupt:
            killed = True
        sw0 = Y.load_state().get("swap") or {}
        ok(killed and sw0.get("to") == "2026.11.20" and sw0.get("from") == "2026.8.19" and Y.due()
           and any(x.startswith("YT-DLP HALF-WAY: an update stopped half-way (2026.8.19 -> 2026.11.20)") for x in Y.lines())
           and "an update stopped half-way" in Y.check()[1] and not Y.check()[0],
           "M2: a swap killed mid-install leaves its marker - due, said by the preflight and check")
        EV.clear()
        code, line = Y.ensure(for_pid=4242)
        sw = swaps()
        ok(code == 0 and line == "YT-DLP: UPDATED 2026.8.19 -> 2026.11.20 (ejs 0.9.0) - the update that stopped half-way, made whole from "
                                 "its kept files (offline)" and not Y.load_state().get("swap") and W["meta"]["yt-dlp"] == "2026.11.20"
           and len(sw) == 1 and "--force-reinstall" in sw[0] and not any(e[1] == "download" for e in pips())
           and Y.load_state().get("from") == "2026.8.19", f"M2: the next ensure makes it whole, offline, no download ({line[:110]})")
        world("2026.8.19", state={"swap": {"to": "2026.11.20", "from": "2026.8.19", "from_ejs": None, "at": CLOCK["t"]}})
        W["meta"].update({"yt-dlp": "2026.11.20", "yt-dlp-ejs": "0.9.0"})
        code, line = Y.ensure()
        ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.8.19 -> 2026.11.20 (ejs 0.9.0) - the update that stopped half-way was "
                                         "whole") and not swaps() and not Y.load_state().get("swap"),
           "M2: a marker whose install had ended: checked and recorded, no pip")
    finally:
        Y._PIP = real_pip

    world("2026.10.26", "0.8.0")
    bad_ = (False, {"ok": False, "why": "DownloadError: This video is not available"})
    W["child"].update({("canary", "new"): bad_, ("canary", "installed"): bad_})
    code, line = Y.ensure()
    lt = (Y.load_state().get("later") or {}).get("2026.11.20") or {}
    ok(code == 0 and line.endswith("tried again in a day)") and abs(float(lt.get("until") or 0) - (CLOCK["t"] + 24 * H)) < 1,
       f"an inconclusive test video at FLOOR: remembered for a day ({line[-60:]})")
    st = Y.load_state()
    st["pypi_at"] = CLOCK["t"] - 25 * H
    Y.save_state(st)
    CLOCK["t"] += 2 * H
    EV.clear()
    code, line = Y.ensure()
    ok(code == 0 and "2026.11.20 is tried again within a day" in line and not pips(),
       f"... the next footage run within the day: no download, no test lookup ({line[:110]})")
    ok(not Y._mature_newer(Y.load_state(), "2026.10.26"), "... and due() does not count it meanwhile")
    CLOCK["t"] += 23 * H
    W["child"].clear()
    EV.clear()
    code, line = Y.ensure()
    ok(code == 0 and line.startswith("YT-DLP: UPDATED 2026.10.26 -> 2026.11.20") and not (Y.load_state().get("later") or {}).get("2026.11.20"),
       f"... after the day it is tried again ({line[:70]})")
    CLOCK["t"] = T0
    world("2026.10.26", "0.8.0", dl_fail=("2026.11.20",))
    code, line = Y.ensure()
    ok(code == 0 and "tried again in a day" in line and (Y.load_state().get("later") or {}).get("2026.11.20"),
       "a failed download at FLOOR: a day's wait too")

    said, spawned = [], []
    world("2026.8.19")
    Y.ROOT = os.getcwd()

    def spawn_ok(args, log):
        spawned.append(list(args))
        res = args[args.index("--result") + 1]
        with open(res, "w", encoding="utf-8") as fh:
            fh.write("YT-DLP: UPDATED 2026.8.19 -> 2026.11.20 (ejs 0.9.0) - the test video came in 1080p\n")
        W["meta"].update({"yt-dlp": "2026.11.20", "yt-dlp-ejs": "0.9.0"})
        return os.getpid()                              # (a live pid: hook() reads the verdict from the file at once)
    try:
        Y._SPAWN = spawn_ok
        Y.hook(said.append)
        a0 = spawned[0] if spawned else []
        ok(len(spawned) == 1 and a0[1:4] == ["-m", "studio.ytdeps", "ensure"] and a0[a0.index("--for-pid") + 1] == str(os.getpid())
           and "--result" in a0 and said[1:] == ["[fetch] YT-DLP: UPDATED 2026.8.19 -> 2026.11.20 (ejs 0.9.0) - the test video came in "
                                                 "1080p", "[fetch] yt-dlp 2026.11.20 (ejs 0.9.0, node v24.1.0)"],
           f"M2: hook() starts ensure out of the run's process tree (--for-pid, --result) and says its verdict from the file ({said})")
        said.clear()
        world("2026.8.19")
        Y._SPAWN = lambda args, log: 0
        Y.hook(said.append)
        ok(len(said) == 3 and said[1] == "[fetch] YT-DLP: the update check ended without a verdict (it did not start)",
           f"... a launch that did not start: said, the run goes on ({said[1:2]})")
    finally:
        Y._SPAWN = None
        Y.ROOT = REAL["ROOT"]
    ok("0x00000008 | 0x00000200" in Y.LAUNCH and "close_fds=True" in Y.LAUNCH and "stdin=subprocess.DEVNULL" in Y.LAUNCH,
       "the launcher: DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP, nothing inherited - it ends at once")
    world("2026.8.19")
    rp = os.path.join(TMP, "result.txt")
    Y.ROOT = TMP
    try:
        code = Y.main(["ensure", "--no-canary", "--result", rp])
    finally:
        os.chdir(CWD0)
        Y.ROOT = REAL["ROOT"]
    ok(code == 0 and Y._result(rp) == "YT-DLP: UPDATED 2026.8.19 -> 2026.11.20 (ejs 0.9.0)", "main(): ensure --result writes its verdict")
    ok("truststore.inject_into_ssl()" in Y.CHILD_CODE and Y.CHILD_CODE.index("truststore") < Y.CHILD_CODE.index("import yt_dlp"),
       "the test child takes the PC's own certificates before yt_dlp (an antivirus that scans HTTPS)")
    keep_node, keep_run = Y._NODE, Y.subprocess.run

    def bad_run(*a, **k):
        raise UnicodeDecodeError("utf-8", b"\xff", 0, 1, "a console that cannot decode it (a fake)")
    Y._NODE, Y.subprocess.run = None, bad_run
    try:
        nv = Y.node_version()
    finally:
        Y._NODE, Y.subprocess.run = keep_node, keep_run
    ok(nv == "", "the Node probe: any failure reads as no Node (never an exception out of check / lines / the hook)")
    keep_rep, n_rep = Y.os.replace, [0]

    def flaky_replace(a, b):
        n_rep[0] += 1
        if n_rep[0] <= 2:
            raise PermissionError("held by a reader (a fake)")
        return keep_rep(a, b)
    Y.os.replace = flaky_replace
    try:
        world("2026.8.19")
        Y.save_state({"x": 1})
    finally:
        Y.os.replace = keep_rep
    ok(Y.load_state() == {"x": 1} and n_rep[0] == 3, "save_state: a file held a moment on Windows is written on the 3rd try")

    # ------------------------------------------------------------------------------------------------------------------ s3: round 3
    print("s3. round 3")
    world("2026.8.19", dl_fail=("2026.11.20",))
    code, line = Y.ensure()
    ok(code == 2 and "(by itself: in 3 h)" in line and not Y.due(), f"below FLOOR, a failed download: not due for 3 h ({line[-40:]})")
    CLOCK["t"] += 3 * H + 60
    ok(Y.due(), "... then due again")
    CLOCK["t"] = T0
    Y.BAD = ("2026.11.20",)
    world("2026.11.20", "0.9.0", rel={"2026.8.19": (2400, ">=3.9"), "2026.11.20": (72, ">=3.11")})
    code, line = Y.ensure()
    ok(code == 2 and any(x.startswith("YT-DLP FAILED HERE - 2026.11.20 is a release that broke YouTube") for x in Y.lines())
       and "(last: YT-DLP FAILED HERE - 2026.11.20 is a release" in Y.check()[1] and not Y.due(),
       "a BAD release with nothing to take: its FAILED HERE shown by the preflight and check, not due for 3 h")
    Y.BAD = ()
    world("2026.10.26", "0.8.0")
    st = Y.read_pypi(Y.load_state())
    Y._later(st, "2026.11.20", "a fake")
    st["releases"]["2026.11.10"] = {"at": CLOCK["t"] - 200 * H, "py": ">=3.11"}
    Y.save_state(st)
    ok(not Y._mature_newer(Y.load_state(), "2026.10.26") and Y.pick(Y.load_state(), "2026.10.26")[0] is None,
       "_mature_newer answers as pick(): the newest waiting its day = nothing to take now (an older one waits with it)")
    world("2026.10.26", "0.8.0", state={"swap": {"to": "2026.11.20", "from": "2026.10.26", "from_ejs": "0.8.0", "at": CLOCK["t"]},
                                        "failed": {"2026.11.20": {"why": "a fake", "at": CLOCK["t"], "retry_at": CLOCK["t"] + 99 * H}}})
    for v, fs in (("2026.11.20", ("yt_dlp-2026.11.20-py3-none-any.whl", "yt_dlp_ejs-0.9.0-py3-none-any.whl")),
                  ("2026.10.26", ("yt_dlp-2026.10.26-py3-none-any.whl", "yt_dlp_ejs-0.8.0-py3-none-any.whl"))):
        os.makedirs(os.path.join(Y.VENV, "ytdlp_wheels", v), exist_ok=True)
        for f in fs:
            open(os.path.join(Y.VENV, "ytdlp_wheels", v, f), "w").close()
    W["meta"].update({"yt-dlp": "2026.11.20", "yt-dlp-ejs": None})
    real_child, n_post = Y._CHILD, [0]

    def child_once(kind, path):                               # (the half install answers wrong once - then the real fake)
        if kind == "post" and path is None:
            n_post[0] += 1
            if n_post[0] == 1:
                EV.append(("child", "post", "installed"))
                return False, {"ok": False, "why": "ImportError: a half install (a fake)"}
        return real_child(kind, path)
    Y._CHILD = child_once
    try:
        code, line = Y.ensure()
    finally:
        Y._CHILD = real_child
    sw = swaps()
    ok(code == 0 and "the update to 2026.11.20 stopped half-way and failed here" in line and W["meta"]["yt-dlp"] == "2026.10.26"
       and not any("2026.11.20" in " ".join(e) for e in sw), f"a half-way swap to a version that failed here: never put back - the one it "
                                                              f"came from instead ({line[:110]})")
    real_pip2 = Y._PIP

    def pip_noway(args):
        if args[0] == "install" and "--force-reinstall" in args:
            EV.append(("pip", "install", "--force-reinstall", "refused"))
            return 1, "ERROR: the way back failed (a fake)"
        return real_pip2(args)
    Y._PIP = pip_noway
    try:
        world("2026.10.26", "0.8.0", install_fail=True)
        code, line = Y.ensure()
        sw0 = Y.load_state().get("swap") or {}
    finally:
        Y._PIP = real_pip2
    ok(code == 2 and "the way back to 2026.10.26 failed" in line and sw0.get("to") == "2026.11.20" and Y.due(),
       "a failed swap whose way back failed too: the marker stays - the next ensure's repair (never a broken yt-dlp left silent)")
    line = Y._wait_for(os.getpid(), os.path.join(TMP, "never.txt"), poll=0.05, limit=0.2)
    ok(line.startswith("YT-DLP: the update still runs after 1 min - this run goes on with the installed version"),
       "hook()'s wait is bounded (WAIT_MAX_S): the run goes on, the update finishes by itself")
    ok(Y._gone(0) and not Y._gone(os.getpid()), "_gone: a pid that is not running / this one running")
    Y.BAD = ("2026.11.20",)
    world("2026.10.26", "0.8.0", state={"from": "2026.11.20"})
    os.makedirs(os.path.join(Y.VENV, "ytdlp_wheels", "2026.11.20"))
    open(os.path.join(Y.VENV, "ytdlp_wheels", "2026.11.20", "yt_dlp-2026.11.20-py3-none-any.whl"), "w").close()
    ok(Y._rollback_cmd() == 2 and not swaps(), "rollback by hand never goes back to a release that broke YouTube")
    Y.BAD = ()
    lk = Y._Lock()
    held = lk.acquire()
    try:
        ok(held and Y._rollback_cmd() == 3 and not swaps(), "rollback by hand takes the ensure lock (NOT NOW while an update runs)")
    finally:
        lk.release()
    from studio import aptrack as AT3, joblock as JL3, ytlock as YL3
    KEEP3 = (YL3.downloads, YL3.holder, YL3._tickets, AT3.sourcing, JL3.queue, Y._BUSY)
    try:
        YL3.downloads = lambda: []
        YL3.holder = lambda: {"pid": os.getpid(), "what": "the yt-dlp swap", "argv": "x"}
        YL3._tickets = lambda: []
        AT3.sourcing = lambda fresh=False: []
        JL3.queue = lambda: [{"slug": "_ytdeps", "turn": True, "state": "active"}]
        Y._BUSY = None
        ok(Y.busy(None) == "", "busy() under the swap guard: its own YouTube lock and footage turn never count")
        YL3.holder = lambda: {"pid": 99999999, "what": "a lookup", "argv": "y"}
        ok("holds this PC's YouTube lock" in Y.busy(None), "... another process's lock still does")
    finally:
        YL3.downloads, YL3.holder, YL3._tickets, AT3.sourcing, JL3.queue, Y._BUSY = KEEP3
    from app import server as S3
    j3 = S3.app.test_client().get("/api/version?busy=1").get_json() or {}
    ok(isinstance(j3.get("ytbusy"), str) and S3._ytdlp_busy() == "", "/api/version?busy=1 says what the studio's own process downloads "
                                                                     "with yt-dlp (ytbusy) - nothing here")
    # ------------------------------------------------------------------------------------------------------------------ s4: round 4
    print("s4. round 4")
    world("2026.10.26", None, rel={"2026.8.19": (2400, ">=3.9"), "2026.10.26": (700, ">=3.11")}, unpack_fail=True)
    code, line = Y.ensure()
    ok(code == 2 and line.startswith("YT-DLP FAILED HERE - 2026.10.26: its wheels did not unpack") and not Y.due(),
       f"a solver repair of the installed version that fails: a day's wait - never a pip run at every footage run ({line[:80]})")
    world("2026.8.19", studio={"runs": True, "ytdlp": True, "busy": "", "ytbusy": "", "known": False})
    code, line = Y.ensure()
    lab4 = [label(e) for e in EV]
    first_dl = next((i for i, x in enumerate(lab4) if x.startswith("download")), 99)
    ok(code == 0 and "restart" in lab4 and lab4.index("restart") < first_dl,
       f"a studio running older code (no 'ytbusy'): restarted into this one BEFORE any download - never read as free ({lab4[:4]})")
    world("2026.8.19", studio={"runs": True, "ytdlp": True, "busy": "", "ytbusy": "", "known": False},
          restart="the studio is busy with a Premiere Pro export")
    code, line = Y.ensure()
    ok(code == 3 and "the studio runs an older version and could not restart now (the studio is busy with a Premiere Pro export)" in line
       and not pips(), f"... one that refuses its restart: NOT NOW before any download ({line[:90]})")
    world("2026.8.19")
    n4 = [0]

    def st4():
        EV.append(("studio",))
        n4[0] += 1
        return {"runs": True, "ytdlp": True, "busy": "", "known": True, "ytbusy": "a podcast / stream download" if n4[0] >= 3 else ""}
    Y._STUDIO = st4
    try:
        code, line = Y.ensure()
    finally:
        Y._STUDIO = f_studio
    ok(code == 3 and "a podcast / stream download" in line and not swaps() and ("guard", "in", None) in EV
       and not (Y.load_state().get("swap")), f"the studio's own download started meanwhile: asked again UNDER the swap guard - NOT NOW, "
                                             f"no swap, no marker ({line[:90]})")
    world("2026.8.19")
    rp4 = os.path.join(TMP, "r4.txt")
    open(rp4 + ".gaveup", "w").close()
    Y._RESULT["path"] = rp4
    try:
        code, line = Y.ensure(for_pid=4242)
    finally:
        Y._RESULT["path"] = None
    ok(code == 3 and "went on without waiting" in line and not swaps(),
       f"hook() stopped waiting (its .gaveup file): never swapped under the run that goes on ({line[:80]})")
    world("2026.8.19", state={"quiet_until": CLOCK["t"] + 24 * H, "quiet_set_at": CLOCK["t"]})
    q1 = Y.due()
    CLOCK["t"] += 3 * H + 60
    q2 = Y.due()
    CLOCK["t"] = T0
    ok(not q1 and q2, "a day's wait set before this PC fell below FLOOR: at most 3 h here")
    world("2026.10.26", "0.8.0", state={"from": "2026.10.26"})
    os.makedirs(os.path.join(Y.VENV, "ytdlp_wheels", "2026.10.26"))
    open(os.path.join(Y.VENV, "ytdlp_wheels", "2026.10.26", "yt_dlp-2026.10.26-py3-none-any.whl"), "w").close()
    ok(Y._rollback_cmd() == 2 and not swaps() and "2026.10.26" not in (Y.load_state().get("failed") or {}),
       "a second rollback by hand (the kept one IS the installed one): refused - never marked failed")
    world("2026.8.19", studio={"runs": True, "ytdlp": True, "busy": "", "ytbusy": "", "known": True})

    def boom():
        raise RuntimeError("killed during the studio's restart (a fake)")
    Y._RESTART = boom
    try:
        Y.ensure()
        died = False
    except RuntimeError:
        died = True
    finally:
        Y._RESTART = f_restart
    st4b = Y.load_state()
    ok(died and st4b.get("to") == "2026.11.20" and not st4b.get("swap"),
       "a kill during the studio's restart: the swap's state was saved before it - never a marker over a whole install")
    world("2026.8.19")
    keep_dump = Y.json.dump

    def bad_dump(*a, **k):
        raise ValueError("a fake")
    Y.json.dump = bad_dump
    try:
        Y.save_state({"x": 1})
        raised = False
    except ValueError:
        raised = True
    finally:
        Y.json.dump = keep_dump
    ok(raised and not [f for f in os.listdir(Y.VENV) if f.endswith(".tmp")], "save_state leaves no tmp file whatever stops it")
    from app import server as S4
    fake_n = types.ModuleType("app.niche_api")
    fake_n.JOBS = {"a": {"status": "running", "kind": "ideas"}}
    keep_n = sys.modules.get("app.niche_api")
    sys.modules["app.niche_api"] = fake_n
    try:
        y1 = S4._ytdlp_busy()
        fake_n.JOBS = {"a": {"status": "running", "kind": "search"}}
        y2 = S4._ytdlp_busy()
    finally:
        if keep_n is None:
            sys.modules.pop("app.niche_api", None)
        else:
            sys.modules["app.niche_api"] = keep_n
    ok(y1 == "" and y2 == "a Niche Finder search", f"the Niche Finder's ideas job never counts as a yt-dlp download; a search does ({y2})")
finally:
    for k, v in REAL.items():
        setattr(Y, k, v)
    os.chdir(CWD0)
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    print(f"FAILED: {len(FAILED)} of {N[0]} checks")
    for m in FAILED:
        print("  - " + m)
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
