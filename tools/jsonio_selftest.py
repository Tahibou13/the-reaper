"""Files the studio page reads while a background thread - or another process - rewrites them (studio/jsonio.py and its users:
studio/gta6.py _w / _j / _st / _job / job / the notes, studio/gtalink.py _prune, studio/gtacue.py _w / _j) - no network.

2026-11-17, the verifier of 1f77e56: on Windows os.replace fails with PermissionError [WinError 5] while any other handle has the
file open, and the page polls library/gta6/state.json every 0.1-1 s while the job threads rewrite it (the downloads, the tagging,
the news, every Paste-a-link) - 1,008 failed writes in 3 s, and a link clip that landed ended as "error" on the page (gta6_glink
"no shot, GTA 6 BEFORE launch"). A read fails the same way while a replace is under way: studio.gta6 read it as "no jobs" (the
page's poll got a 404 and stopped following its link). The temp name <file>.<pid>.tmp was ONE name for every thread of a
process. And state.json is read-modify-written by the studio server's threads AND by the Claude console's own jobs (cuefind take
tags its clip, gameplay tag, pack download) with no lock between the two processes: the last writer won.

  .venv\\Scripts\\python.exe tools\\jsonio_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)

  1 THE RACE, on the real code: 4 job threads + a child process (the Claude console's own job) rewrite their jobs in ONE state.json
    (studio.gta6 _job, every ~1 ms) while 3 page threads read it (job(), gtalink.jobs()) for 2.5 s -> 0 failed writes, 0 unreadable
    reads (a job that is there read as missing, or a read that raised), 0 lost updates (a job's counter going back in a read, or
    its last value not the one on disk at the end), no temp file left. The numbers are printed (RACE ...).
  2 THE LINK FLOW under a page that polls hard: 8 Paste-a-link clips with no shot (the real API, its job thread, the clip cut for
    real; only the download faked) while 2 page threads poll every link every ~2 ms -> every one "done" with its clip in My
    gameplay, never a 404 for a link that is there (the page stops following it) or a 500
  3 the helper (studio.jsonio): a temp name per process + thread + call; three threads writing one file at once + a reader -> every
    read whole; Windows: a replace waits for a reader that holds the file (0.4 s) and lands; one held past the budget raises the
    real PermissionError naming the file (~2 s), its temp removed, the old file kept; a full disk / another OSError at once (no
    retry, temp removed); reads: missing at once, a broken file -> default (strict too), a read that meets a replace is read
    again, one that stays refused -> default (strict: raised); macOS / Linux: one os.replace, one read, no waits (as before);
    locked(): re-entrant, threads + another process queue on it (counters exact), one that holds it 3.2 s is waited for (never an
    error), a process killed while it holds the lock frees it at once, one that never frees it is waited for LOCK_WAIT then gone
    on without, a folder that cannot hold the lock file goes on without
  4 its users: gta6 _w / _j and gtacue _w / _j (three threads writing one meta.json / finds.json + a reader), _job keeps every other
    job when its read meets a rewrite and never writes over a state it could not read, job() reads through a rewrite, _job and
    gtalink._prune take the state lock, the notes (Save while the page reads them; add_note through a rewrite keeps the old
    lines, one whose read stays refused changes nothing), _rk_convert / _creator_sources write through the helper
  5 THE AUTOPILOT STATE (2026-11-17 sweep, site 1 - library/autopilot/state.json = the member's whole Autopilot setup: channel,
    mode, on, style, voice, queue, format, the 2nd channel ...): 4 writer threads on the real call sites (learn's angle, the views
    check's error, the page's tracking switch, the page's Remove from queue: each reads the state, changes ONE key, saves) + another
    process (the console's step: its claude check) while 3 page threads read state() + channels() for 2.5 s -> 0 wipes (a state
    that lost keys it had), 0 failed writes, 0 unreadable reads, 0 lost updates, no temp left (RACE-AP ...). Then each real call
    site with every read of its file refused (Windows' replace race at its worst): the file is left as it was - never {} saved over
    the setup (state.json: the views check's error, the angle, the queue, tracking, Pause, the claude check, the 2nd channel's
    switch and removal; track.json - the channel's whole history: _seed_track, aptrack's note; notes.md: the member's notes, the
    measured rewrite); every save of state.json in studio.autopilot / studio.aptrack sits in a locked, strict read-modify-write
    (the source); the member's notes saved while learn rewrites notes.md and the page reads it: never lost, never read empty
  6 THE OTHER USERS (sites 2-6): two or three threads writing one file at once leave valid JSON with one of their contents (every
    write lands, every read whole, no temp left) - scripter._w (a script's meta.json, the GTA 6 page reads it), nichefeed._w (My
    feeds), nichestart._w (Don't know where to start), user_styles.write (a Video Reaper request), app.jobs.save (job.json);
    a refused read never becomes an empty save (scripter _remember / set_status / the page's script edit; nichefeed remove / _put /
    unsave / hide; nichestart unbox / to_box / the find's error); Windows: a writer meeting a reader that holds the file 1.5 s lands
    (user_styles.write, jobs.save), one held 3.5 s is never dropped silently by jobs.save (said in job.log, landed by its retry, no
    temp left); every file keeps its exact bytes (indent 1, ensure_ascii as before)
  --sweep = only 5 + 6.
Every file goes to a temp folder; the child processes are stopped at the end."""
import atexit, builtins, errno, inspect, json, os, shutil, socket, subprocess, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.dont_write_bytecode = True
TMP = tempfile.mkdtemp(prefix="jsonio_")
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "lab")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")   # (5: the Autopilot's files - its child process inherits it)
os.environ["YTA_USER_STYLES"] = os.path.join(TMP, "user_styles")  # (6: a Video Reaper request)
os.environ["YTA_NO_AUTOPILOT"] = "1"
os.environ["YTA_GTA6_TODAY"] = "2026-11-17"             # (the verifier's failing case: a GTA 6 link before the release day)
SWEEP_ONLY = "--sweep" in sys.argv                      # only 5 + 6 (the 2026-11-17 sweep of the other users)
NET = []


def _no_net(self, addr, _real=socket.socket.connect):
    host = addr[0] if isinstance(addr, tuple) else addr
    if host not in ("127.0.0.1", "::1", "localhost", "", None):
        NET.append(str(host)); raise OSError(f"jsonio_selftest: no network ({host})")
    return _real(self, addr)


socket.socket.connect = _no_net
WIN = os.name == "nt"
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
REAL_SLEEP = time.sleep
REAL_OPEN, REAL_REPLACE = builtins.open, os.replace
CHILDREN = []
N = {"ok": 0, "bad": 0}
FAILED = []


def _stop_children():
    for p in CHILDREN:
        try:
            if p.poll() is None:
                p.kill()
            p.wait(10)
        except Exception:                                 # noqa: BLE001
            pass


atexit.register(_stop_children)


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    if not cond:
        FAILED.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


def skip(what):
    print("  skip " + what, flush=True)


from studio import gta6 as G, gtacue as GC, gtalink as GL, linkdl   # noqa: E402
try:
    from studio import jsonio as JIO                      # noqa: E402
except ImportError as e:                                  # (before the fix: no helper - its checks fail, none crashes)
    JIO = None
    print(f"  (no studio.jsonio: {e})")


def nc(p):
    return os.path.normcase(os.path.abspath(str(p)))


def tmps(d):
    return sorted(f for f in os.listdir(d) if f.endswith(".tmp"))


def child(code, *args):
    """a child python (no window) running code with args -> the Popen (stdin / stdout pipes, text); stopped at the end"""
    p = subprocess.Popen([sys.executable, "-c", code, *map(str, args)], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", creationflags=NOWIN)
    CHILDREN.append(p)
    return p


def wait_line(p, want, secs=90):
    """the child's stdout up to the line `want` -> True, False when it ended (or took longer than secs: then it is killed)"""
    timer = threading.Timer(secs, lambda: p.poll() is None and p.kill())
    timer.start()
    try:
        for line in p.stdout:
            if line.strip() == want:
                return True
        return False
    finally:
        timer.cancel()


class Refuse:
    """builtins.open raising PermissionError (what a read meets on Windows while the file is being replaced) for the first n
    read-mode opens of one path; n None = every one. hits = how many were refused"""

    def __init__(self, path, n=None):
        self.p, self.n, self.hits = nc(path), n, 0

    def __enter__(self):
        builtins.open = self._open
        return self

    def __exit__(self, *a):
        builtins.open = REAL_OPEN

    def _open(self, file, mode="r", *a, **k):
        if (isinstance(file, (str, bytes, os.PathLike)) and nc(os.fsdecode(file)) == self.p and "r" in mode and "+" not in mode
                and (self.n is None or self.hits < self.n)):
            self.hits += 1
            raise PermissionError(errno.EACCES, "Permission denied", os.fsdecode(file))
        return REAL_OPEN(file, mode, *a, **k)


def hold_open(p, secs):
    """another reader holding p open for secs (the page's poll at the wrong moment) -> its thread, once the file is open"""
    ev = threading.Event()

    def run():
        with REAL_OPEN(p, "rb"):
            ev.set()
            REAL_SLEEP(secs)
    t = threading.Thread(target=run, daemon=True)
    t.start()
    ev.wait(5)
    return t


# ================================================================================================ 1. the race on the real code
RACE_S = 2.5
RACE_CHILD = r'''
import json, os, sys, time
sys.path.insert(0, os.getcwd())
sys.dont_write_bytecode = True
from studio import gta6 as G
G.STATE_P = sys.argv[1]
secs = float(sys.argv[2])
print("ready", flush=True)
sys.stdin.readline()
t0, n, last, errs, first = time.time(), 0, 0, 0, ""
while time.time() - t0 < secs:
    n += 1
    try:
        G._job("race_p", n=n)
        last = n
    except Exception as e:
        errs += 1
        first = first or (type(e).__name__ + ": " + str(e)[:160])
    time.sleep(0.001)
print(json.dumps({"last": last, "errs": errs, "first": first, "tries": n}), flush=True)
'''


def race():
    print(f"1. the race: 4 job threads + another process write state.json, 3 page threads read it ({RACE_S} s)")
    d = os.path.join(TMP, "race")
    os.makedirs(d)
    sp = os.path.join(d, "state.json")
    G.STATE_P = sp
    W = [f"race_w{i}" for i in range(4)]
    for w in W + ["race_p"]:
        G._job(w, status="running", n=0)
    ch = child(RACE_CHILD, sp, RACE_S)
    ready = wait_line(ch, "ready")
    ok(ready, "the other process (the Claude console's own job) is up")
    if not ready:
        return
    lk = threading.Lock()
    stop = threading.Event()
    last = {w: 0 for w in W}
    wn = {w: 0 for w in W}
    werr, rerr, back = [], [], []
    rn, miss = [0, 0, 0], [0, 0, 0]

    def writer(w):
        k = 0
        while not stop.is_set():
            k += 1
            try:
                G._job(w, n=k)
                last[w], wn[w] = k, wn[w] + 1
            except Exception as e:                        # noqa: BLE001 - counted
                with lk:
                    werr.append(f"{type(e).__name__}: {str(e)[:160]}")
            time.sleep(0.001)

    def reader(i):
        seen = {}
        while not stop.is_set():
            for w in W + ["race_p"]:
                try:
                    j = G.job(w)
                except Exception as e:                    # noqa: BLE001 - counted
                    with lk:
                        rerr.append(f"{type(e).__name__}: {str(e)[:160]}")
                    continue
                rn[i] += 1
                if not isinstance(j, dict) or "n" not in j:
                    miss[i] += 1                          # (every job is there from the start: a read that failed, or a job gone)
                    continue
                if j["n"] < seen.get(w, 0):
                    with lk:
                        back.append((w, seen[w], j["n"]))  # an older state written over a newer one: a lost update
                seen[w] = max(seen.get(w, 0), j["n"])
            if i == 0:
                try:
                    GL.jobs()                             # (the page's link list: one more read of the whole file)
                except Exception as e:                    # noqa: BLE001 - counted
                    with lk:
                        rerr.append(f"jobs(): {type(e).__name__}: {str(e)[:160]}")
            time.sleep(0.001)
    th = [threading.Thread(target=writer, args=(w,), daemon=True) for w in W] + \
         [threading.Thread(target=reader, args=(i,), daemon=True) for i in range(3)]
    for t in th:
        t.start()
    ch.stdin.write("go\n")
    ch.stdin.flush()
    time.sleep(RACE_S)
    stop.set()
    for t in th:
        t.join(60)
    try:
        out, err = ch.communicate(timeout=90)
    except subprocess.TimeoutExpired:
        ch.kill()
        out, err = ch.communicate()
    cr = {}
    for line in (out or "").splitlines():
        if line.startswith("{"):
            try:
                cr = json.loads(line)
            except ValueError:
                pass
    ok(bool(cr), f"the other process reported its writes ({(err or '').strip()[-200:]})")
    final = json.load(REAL_OPEN(sp, encoding="utf-8"))
    lost_end = [w for w in W if (final.get(w) or {}).get("n") != last[w]]
    if cr and (final.get("race_p") or {}).get("n") != cr.get("last"):
        lost_end.append("race_p")
    left = tmps(d)
    print(f"  RACE: writes {sum(wn.values())} ok / {len(werr)} failed in the job threads, {cr.get('last', 0)} ok / {cr.get('errs', '?')} "
          f"failed in the other process; reads {sum(rn)} ({sum(miss)} unreadable - a job read as missing - + {len(rerr)} that raised); "
          f"lost updates {len(back)} seen going back + {len(lost_end)} at the end {lost_end}; temp files left {len(left)}", flush=True)
    ok(not werr and cr.get("errs") == 0,
       f"no failed write: the job threads and the other process all landed ({len(werr)} + {cr.get('errs')} failed; first: "
       f"{(werr[:1] or [cr.get('first')])[0]})")
    ok(not sum(miss) and not rerr, f"no unreadable read: every job read as there, no read raised ({sum(miss)} missing, {len(rerr)} raised "
                                   f"{rerr[:1]})")
    ok(not back and not lost_end, f"no lost update: no job's counter went back in a read, every job's last write is on disk "
                                  f"({len(back)} back {back[:2]}, at the end {lost_end})")
    ok(min(wn.values()) >= 10 and cr.get("last", 0) >= 10 and min(rn) >= 50,  # (a busy PC: ~30 writes a thread, ~3,800 reads)
       f"...and the race really ran: every writer >= 10 writes, every reader >= 50 reads ({wn}, other process {cr.get('last')}, reads {rn})")
    ok(not left, f"no temp file left next to state.json ({left[:3]})")


# ================================================================================================ 2. the link flow, polled hard
N_LINKS = 8


def link_flow():
    print(f"2. the link flow: {N_LINKS} Paste-a-link clips (no shot) while 2 page threads poll every ~2 ms")
    d = os.path.join(TMP, "lf")
    os.makedirs(d)
    src = os.path.join(TMP, "src.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=25:d=12", "-c:v", "libx264",
                        "-preset", "ultrafast", "-pix_fmt", "yuv420p", src], capture_output=True, creationflags=NOWIN)
    if r.returncode or not os.path.exists(src):
        ok(False, "the link flow needs ffmpeg (the clip is cut for real)")
        return
    G.ROOT, G.GP_D, G.STATE_P = d, os.path.join(d, "library", "gta6", "gameplay"), os.path.join(d, "library", "gta6", "state.json")
    G.SHOTS_P, G.MEDIA_D = os.path.join(d, "library", "gta6", "pack", "shots.json"), os.path.join(d, "library", "gta6", "pack", "media")
    GC.ROOT, GC.FIND_D = d, os.path.join(d, "research", "gta_cues", "finds")
    G.gameplay_tag = lambda gid, say=print: None          # (SigLIP never loads here)
    G._yt_blocked = lambda: ""
    G.pack = lambda: []

    def fake_dl(p, out, a, b, vet, progress=None):        # the window download: the page read -> vet -> only the window
        info = {"id": p.get("vid"), "title": "GTA 6 - Vice Beach at sunset, free roam gameplay", "channel": "Chan J", "duration": 900,
                "upload_date": "20261116", "availability": "public", "webpage_url": p["url"]}
        a2, b2 = vet(info)
        for k in range(3):
            if progress:
                progress(k, 3, "download")
            time.sleep(0.05)
        shutil.copy(src, out)
        return {"window": [a2, b2], "title": info["title"], "uploader": info["channel"], "id": info["id"]}
    GL._download = fake_dl
    from flask import Flask
    from app import gta6_api as GA
    GA._view, linkdl._block_check = (lambda: {"ok": True}), (lambda: None)
    fa = Flask("jsonio")
    fa.register_blueprint(GA.bp)
    cl = fa.test_client()
    cur, stop, lk = [None], threading.Event(), threading.Lock()
    st = {"polls": 0, "404": 0, "500": 0, "first": ""}

    def poller():
        c = fa.test_client()
        while not stop.is_set():
            jid = cur[0]
            for url in ([f"/api/gta6/gameplay/link/{jid}"] if jid else []) + ["/api/gta6/gameplay/link"]:
                try:
                    rr = c.get(url)
                    code = rr.status_code
                except Exception as e:                    # noqa: BLE001 - counted as a 500
                    code = 500
                    st["first"] = st["first"] or f"{type(e).__name__}: {str(e)[:120]}"
                with lk:
                    st["polls"] += 1
                    if code == 404:
                        st["404"] += 1
                    elif code >= 500:
                        st["500"] += 1
            time.sleep(0.002)
    th = [threading.Thread(target=poller, daemon=True) for _ in range(2)]
    for t in th:
        t.start()
    res = []
    try:
        for i in range(N_LINKS):
            rr = cl.post("/api/gta6/gameplay/link", json={"url": f"https://youtu.be/dQw4w9WgXc{chr(65 + i)}?t=30", "cue": None,
                                                          "game": "gta6", "consent": True, "lang": "de"})
            jid = (rr.get_json() or {}).get("id")
            cur[0] = jid
            s = {}
            for _ in range(600):
                s = cl.get(f"/api/gta6/gameplay/link/{jid}").get_json() or {}
                if s.get("status") not in ("running", None):
                    break
                time.sleep(0.05)
            for t_ in [t_ for t_ in threading.enumerate() if t_.name.startswith("gta6-link-")]:
                t_.join(60)
            cur[0] = None
            s = cl.get(f"/api/gta6/gameplay/link/{jid}").get_json() or {}
            res.append((rr.status_code, s.get("status"), s.get("gid"), (s.get("error") or "")[:120]))
    finally:
        stop.set()
        for t in th:
            t.join(30)
    clips = [g for g in os.listdir(G.GP_D) if os.path.isfile(os.path.join(G.GP_D, g, "meta.json"))] if os.path.isdir(G.GP_D) else []
    bad = [x for x in res if x[0] != 200 or x[1] != "done" or not x[2]]
    print(f"  LINKS: {sum(1 for x in res if x[1] == 'done')} of {len(res)} done, {len(clips)} clips in My gameplay; the page's polls: "
          f"{st['polls']} ({st['404']} x 404 for a link that is there, {st['500']} x 500)", flush=True)
    ok(len(res) == N_LINKS and not bad, f"every link ends 'done' with its clip - never 'error' for a clip that landed ({bad[:2]})")
    ok(len(clips) == N_LINKS, f"...and every clip is in My gameplay ({len(clips)} of {N_LINKS})")
    ok(st["polls"] >= 200 and not st["404"] and not st["500"],
       f"the page's polls never got a 404 for a link that is there (it stops following it) or a 500 ({st})")


# ================================================================================================ 3. the helper itself
LOCK_CHILD = r'''
import importlib.util, json, os, sys, time
spec = importlib.util.spec_from_file_location("jsonio_child", sys.argv[1])
JIO = importlib.util.module_from_spec(spec)
spec.loader.exec_module(JIO)
mode, path = sys.argv[2], sys.argv[3]
if mode == "hold":
    with JIO.locked(path) as L:
        print("held" if L.held else "nolock", flush=True)
        time.sleep(float(sys.argv[4]))
    print("released", flush=True)
elif mode == "count":
    n = int(sys.argv[4])
    print("ready", flush=True)
    sys.stdin.readline()
    for _ in range(n):
        with JIO.locked(path):
            v = JIO.read_json(path, {"n": 0}, strict=True)
            v["n"] = v.get("n", 0) + 1
            JIO.write_json(path, v)
    print("done", flush=True)
'''


class _FullFile:
    def __init__(self, fh):
        self.fh = fh

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.fh.close()

    def write(self, s):
        raise OSError(errno.ENOSPC, "No space left on device")

    def flush(self):
        pass

    def close(self):
        self.fh.close()


def helper():
    print("3. the helper (studio.jsonio)")
    if JIO is None:
        ok(False, "studio.jsonio exists (write_json / write_text / replace / read_json / read_text / locked)")
        return
    d = os.path.join(TMP, "h")
    os.makedirs(d)
    # -- temp names
    p = os.path.join(d, "a.json")
    names = []

    def mk():
        for _ in range(50):
            names.append(JIO.tmp_name(p))
    th = [threading.Thread(target=mk) for _ in range(2)]
    [t.start() for t in th]
    [t.join() for t in th]
    ok(len(set(names)) == 100 and all(n.startswith(p + ".") and n.endswith(".tmp") and f".{os.getpid()}." in n for n in names),
       f"a temp name per process + thread + call, next to the file (100 names from 2 threads: {len(set(names))} different)")
    # -- three writers of one file + a reader
    errs, reads, partial = [], [0], [0]
    stop = threading.Event()

    def wr(i):
        for k in range(150):
            try:
                JIO.write_json(p, {"w": i, "k": k, "pad": "x" * 3000})
            except Exception as e:                        # noqa: BLE001 - counted
                errs.append(f"{type(e).__name__}: {str(e)[:120]}")

    def rd():
        while not stop.is_set():
            v = JIO.read_json(p, None)
            reads[0] += 1
            if not (isinstance(v, dict) and "w" in v and len(v.get("pad", "")) == 3000):
                partial[0] += 1
            time.sleep(0.0005)
    JIO.write_json(p, {"w": -1, "k": -1, "pad": "x" * 3000})
    tr = threading.Thread(target=rd, daemon=True)
    tr.start()
    tw = [threading.Thread(target=wr, args=(i,)) for i in range(3)]
    [t.start() for t in tw]
    [t.join() for t in tw]
    stop.set()
    tr.join(10)
    ok(not errs and not partial[0] and reads[0] > 50 and not tmps(d),
       f"three threads write one file at once (450 writes) while a reader reads it: every write lands, every read whole, no temp "
       f"left ({len(errs)} failed {errs[:1]}, {partial[0]} of {reads[0]} reads not whole, temp {tmps(d)[:2]})")
    # -- a reader holding the file (Windows)
    if WIN:
        JIO.write_json(p, {"v": 1})
        t = hold_open(p, 0.4)
        t0 = time.time()
        try:
            JIO.write_json(p, {"v": 2})
            e2 = None
        except Exception as e:                            # noqa: BLE001
            e2 = e
        dt = time.time() - t0
        t.join(5)
        ok(e2 is None and 0.3 <= dt < 2.0 and JIO.read_json(p) == {"v": 2} and not tmps(d),
           f"Windows: a replace waits for a reader that holds the file (0.4 s) and lands ({dt:.2f} s, {e2})")
        JIO.write_json(p, {"v": 1})
        t = hold_open(p, 0.4)
        time.sleep = lambda s: None                       # (gta6_selftest's Rockstar section stubs it for the whole process)
        t0, e2b = time.time(), None
        try:
            JIO.write_json(p, {"v": 2})
        except Exception as e:                            # noqa: BLE001
            e2b = e
        finally:
            time.sleep = REAL_SLEEP
        dt = time.time() - t0
        t.join(5)
        ok(e2b is None and 0.3 <= dt < 2.0 and JIO.read_json(p) == {"v": 2} and not tmps(d),
           f"...also while a test stubs time.sleep: the helper waits with its own (no instant failures) ({dt:.2f} s, {e2b})")
        t = hold_open(p, 3.5)
        t0 = time.time()
        e3 = None
        try:
            JIO.write_json(p, {"v": 3})
        except PermissionError as e:
            e3 = e
        except Exception as e:                            # noqa: BLE001
            e3 = e
        dt = time.time() - t0
        t.join(6)
        ok(isinstance(e3, PermissionError) and nc(getattr(e3, "filename2", None) or "") == nc(p) and 1.5 <= dt <= 3.3
           and JIO.read_json(p) == {"v": 2} and not tmps(d),
           f"Windows: a file held past the budget -> the real PermissionError naming the file after ~2 s, its temp removed, the old "
           f"file kept ({dt:.2f} s, {type(e3).__name__}: {e3})")
    else:
        skip("a replace that waits for a reader (Windows only)")
    # -- a full disk / another error: at once, no retry, temp removed, old file kept
    JIO.write_json(p, {"v": 2})
    JIO.open = lambda f, mode="r", *a, **k: _FullFile(REAL_OPEN(f, mode, *a, **k)) if "w" in mode else REAL_OPEN(f, mode, *a, **k)
    t0, e4 = time.time(), None
    try:
        JIO.write_json(p, {"v": 4})
    except OSError as e:
        e4 = e
    finally:
        del JIO.open
    ok(isinstance(e4, OSError) and e4.errno == errno.ENOSPC and time.time() - t0 < 0.5 and JIO.read_json(p) == {"v": 2} and not tmps(d),
       f"a full disk is raised at once (no retry), its temp removed, the old file kept ({e4})")
    calls = [0]

    def xdev(a, b):
        calls[0] += 1
        raise OSError(errno.EXDEV, "Invalid cross-device link", a, None, b)
    os.replace, e5 = xdev, None
    try:
        JIO.write_json(p, {"v": 5})
    except OSError as e:
        e5 = e
    finally:
        os.replace = REAL_REPLACE
    ok(isinstance(e5, OSError) and e5.errno == errno.EXDEV and calls[0] == 1 and JIO.read_json(p) == {"v": 2} and not tmps(d),
       f"any other replace error is raised at once - one try, temp removed ({calls[0]} tries, {e5})")
    # -- macOS / Linux: as before (one os.replace, one read, no waits)
    calls[0] = 0

    def refuse(a, b):
        calls[0] += 1
        raise PermissionError(errno.EACCES, "Permission denied", a, None, b)
    JIO.WINDOWS, os.replace = False, refuse
    t0, e6 = time.time(), None
    try:
        JIO.write_json(p, {"v": 6})
    except PermissionError as e:
        e6 = e
    finally:
        os.replace = REAL_REPLACE
    dt6 = time.time() - t0
    with Refuse(p) as rf:
        t0 = time.time()
        v7 = JIO.read_json(p, "dflt")
        try:
            JIO.read_json(p, "dflt", strict=True)
            e8 = None
        except PermissionError as e:
            e8 = e
        dt7, h7 = time.time() - t0, rf.hits
    JIO.WINDOWS = WIN
    ok(isinstance(e6, PermissionError) and calls[0] == 1 and dt6 < 0.5 and v7 == "dflt" and isinstance(e8, PermissionError) and h7 == 2
       and dt7 < 0.5 and not tmps(d),
       f"macOS / Linux: one os.replace and one read, no waits (as before) - a refused read gives the default, strict raises "
       f"({calls[0]} replace, {h7} reads, {dt6:.3f} + {dt7:.3f} s)")
    # -- reads
    t0 = time.time()
    v = JIO.read_json(os.path.join(d, "nope.json"), {"d": 1})
    ok(v == {"d": 1} and time.time() - t0 < 0.2, "a missing file -> the default at once")
    t0 = time.time()
    vdir = JIO.read_json(d, "dflt")
    try:
        JIO.read_json(d, "dflt", strict=True)
        edir = None
    except OSError as e:
        edir = e
    ok(vdir == "dflt" and isinstance(edir, OSError) and time.time() - t0 < 0.2,
       f"a folder where the file should be -> the default at once (Windows refuses to open a folder: nothing to wait for), strict "
       f"raises ({time.time() - t0:.3f} s, {edir!r})")
    bp = os.path.join(d, "broken.json")
    with REAL_OPEN(bp, "w", encoding="utf-8") as fh:
        fh.write('{"half": ')
    t0 = time.time()
    ok(JIO.read_json(bp, "dflt") == "dflt" and JIO.read_json(bp, "dflt", strict=True) == "dflt" and time.time() - t0 < 0.3,
       "a broken file -> the default (strict too: a broken state is replaced, never a stop)")
    JIO.write_json(p, {"v": 9})
    if WIN:
        with Refuse(p, 2) as rf:
            v = JIO.read_json(p, "dflt", strict=True)
        ok(v == {"v": 9} and rf.hits == 2, f"Windows: a read that meets a replace (refused twice) is read again -> the file ({v}, {rf.hits})")
        with Refuse(p) as rf:
            t0 = time.time()
            v = JIO.read_json(p, "dflt")
            dt = time.time() - t0
            try:
                JIO.read_json(p, "dflt", strict=True)
                e9 = None
            except PermissionError as e:
                e9 = e
        ok(v == "dflt" and isinstance(e9, PermissionError) and 0.1 <= dt < 1.5,
           f"Windows: a read that stays refused -> the default after a short wait ({dt:.2f} s); strict raises it ({e9})")
    else:
        skip("reads through a replace (Windows only)")
    tp = os.path.join(d, "t.md")
    with REAL_OPEN(tp, "wb") as fh:
        fh.write(b"one\r\ntwo \xff\n")
    ok(JIO.read_text(tp, "", errors="replace") == "one\ntwo �\n" and JIO.read_text(os.path.join(d, "nope.md"), "x") == "x",
       "read_text: lines as a text read gives them (\\r\\n -> \\n), errors='replace' keeps an odd byte, missing -> the default")
    JIO.write_text(tp, "a\nb\n")
    ok(REAL_OPEN(tp, encoding="utf-8").read() == "a\nb\n" and not tmps(d), "write_text: the text, through its temp")
    # -- locked(): re-entrant, threads, other processes
    cp = os.path.join(d, "count.json")
    t0 = time.time()
    with JIO.locked(cp) as L1:
        with JIO.locked(cp) as L2:
            inner = L2.held
    ok(L1.held and inner and time.time() - t0 < 1.0, "locked() is re-entrant in one thread (a nested with never waits for itself)")
    JIO.write_json(cp, {"n": 0})

    def inc(k):
        for _ in range(k):
            with JIO.locked(cp):
                v = JIO.read_json(cp, {"n": 0}, strict=True)
                v["n"] += 1
                JIO.write_json(cp, v)
    tw = [threading.Thread(target=inc, args=(100,)) for _ in range(4)]
    [t.start() for t in tw]
    [t.join() for t in tw]
    ok(JIO.read_json(cp) == {"n": 400}, f"4 threads x 100 read-modify-writes under locked(): 400 exact ({JIO.read_json(cp)})")
    jp = os.path.join(ROOT, "studio", "jsonio.py")
    JIO.write_json(cp, {"n": 0})
    c1 = child(LOCK_CHILD, jp, "count", cp, 150)
    if wait_line(c1, "ready"):
        c1.stdin.write("go\n")
        c1.stdin.flush()
        inc(150)
        done1 = wait_line(c1, "done", 120)
    else:
        done1 = False
    ok(done1 and JIO.read_json(cp) == {"n": 300},
       f"this process + another one, 150 read-modify-writes each under locked(): 300 exact - no lost update ({JIO.read_json(cp)})")
    hp = os.path.join(d, "held.json")
    c2 = child(LOCK_CHILD, jp, "hold", hp, 0.8)
    if wait_line(c2, "held"):
        t0 = time.time()
        with JIO.locked(hp) as L:
            dt = time.time() - t0
        ok(L.held and 0.4 <= dt < 3.0, f"another process holding the lock (0.8 s): locked() waits for it, then holds it ({dt:.2f} s)")
    else:
        ok(False, "another process holding the lock: the child never held it")
    c2b = child(LOCK_CHILD, jp, "hold", hp, 3.2)          # (2026-11-17 verify: past ~2.5 s of waiting the backoff's 2 ** k overflowed)
    if wait_line(c2b, "held"):
        t0, e2b = time.time(), None
        try:
            with JIO.locked(hp) as L:
                held = L.held
        except Exception as e:                            # noqa: BLE001
            held, e2b = None, e
        dt = time.time() - t0
        ok(e2b is None and held and 2.6 <= dt < 9.0, f"another process holding the lock longer (3.2 s): locked() keeps waiting (LOCK_WAIT "
                                                     f"{JIO.LOCK_WAIT:g} s), then holds it - never an error ({dt:.2f} s, {e2b!r})")
    else:
        ok(False, "another process holding the lock longer: the child never held it")
    c3 = child(LOCK_CHILD, jp, "hold", hp, 60)
    if wait_line(c3, "held"):
        c3.kill()
        c3.wait(10)
        t0 = time.time()
        with JIO.locked(hp) as L:
            dt = time.time() - t0
        ok(L.held and dt < 1.0, f"a process killed while it holds the lock frees it at once - never a stuck lock ({dt:.2f} s)")
    else:
        ok(False, "a killed holder: the child never held the lock")
    c4 = child(LOCK_CHILD, jp, "hold", hp, 60)
    if wait_line(c4, "held"):
        keep, JIO.LOCK_WAIT = JIO.LOCK_WAIT, 0.6
        t0 = time.time()
        try:
            with JIO.locked(hp) as L:
                dt, held = time.time() - t0, L.held
        finally:
            JIO.LOCK_WAIT = keep
        c4.kill()
        c4.wait(10)
        ok(not held and 0.5 <= dt < 2.0, f"a lock that is never freed: waited LOCK_WAIT, then gone on without it - nothing stops ({dt:.2f} s)")
    else:
        ok(False, "a lock never freed: the child never held it")
    with REAL_OPEN(os.path.join(d, "afile"), "w") as fh:
        fh.write("x")
    try:
        with JIO.locked(os.path.join(d, "afile", "x.json")) as L:
            held, e10 = L.held, None
    except Exception as e:                                # noqa: BLE001
        held, e10 = None, e
    ok(e10 is None and held is False, f"a folder that cannot hold the lock file: goes on without it ({e10})")


# ================================================================================================ 4. its users
def users():
    print("4. its users (studio.gta6, studio.gtalink, studio.gtacue)")
    d = os.path.join(TMP, "u")
    os.makedirs(d)
    G.STATE_P = os.path.join(d, "state.json")
    # -- three threads writing one meta.json / finds.json + a reader (the temp name was one per process)
    for name, W_, J_ in (("gta6 _w / _j", G._w, G._j), ("gtacue _w / _j", GC._w, GC._j)):
        mp = os.path.join(d, name.split()[0], "meta.json")
        W_(mp, {"w": -1, "pad": "y" * 2000})
        errs, bad, stop = [], [0], threading.Event()

        def wr(i, W_=W_, mp=mp, errs=errs):
            for k in range(120):
                try:
                    W_(mp, {"w": i, "k": k, "pad": "y" * 2000})
                except Exception as e:                    # noqa: BLE001 - counted
                    errs.append(f"{type(e).__name__}: {str(e)[:120]}")

        def rd(J_=J_, mp=mp, bad=bad, stop=stop):
            while not stop.is_set():
                v = J_(mp, None)
                if not (isinstance(v, dict) and len(v.get("pad", "")) == 2000):
                    bad[0] += 1
                time.sleep(0.0005)
        tr = threading.Thread(target=rd, daemon=True)
        tr.start()
        tw = [threading.Thread(target=wr, args=(i,)) for i in range(3)]
        [t.start() for t in tw]
        [t.join() for t in tw]
        stop.set()
        tr.join(10)
        left = tmps(os.path.dirname(mp))
        ok(not errs and not bad[0] and not left, f"{name}: three threads write one file at once while a reader reads it - every write "
                                                f"lands, every read whole, no temp left ({len(errs)} failed {errs[:1]}, {bad[0]} reads not "
                                                f"whole, temp {left[:2]})")
    # -- _job / job through a rewrite
    for k in ("a", "b", "c"):
        G._job("keep_" + k, status="done", n=1)
    if WIN:
        with Refuse(G.STATE_P, 2):
            try:
                G._job("x", status="running")
                e1 = None
            except Exception as e:                        # noqa: BLE001
                e1 = e
        s = json.load(REAL_OPEN(G.STATE_P, encoding="utf-8"))
        ok(e1 is None and all(("keep_" + k) in s for k in "abc") and (s.get("x") or {}).get("status") == "running",
           f"_job: its read meets a rewrite (refused twice) -> read again; every other job kept ({sorted(s)}, {e1})")
        with Refuse(G.STATE_P, 2):
            j = G.job("keep_b")
        ok(j.get("status") == "done", f"job(): a read that meets a rewrite is read again - never 'no such job' (the page's 404) ({j})")
    else:
        skip("_job / job() through a rewrite (Windows only)")
    raw = REAL_OPEN(G.STATE_P, "rb").read()
    with Refuse(G.STATE_P):
        try:
            G._job("y", status="running")
            e2 = None
        except Exception as e:                            # noqa: BLE001
            e2 = e
    ok(isinstance(e2, PermissionError) and REAL_OPEN(G.STATE_P, "rb").read() == raw,
       f"_job: a state it cannot read is never written over with ONE job - the real error is raised, state.json unchanged ({e2!r})")
    if JIO is not None:
        seen = []
        real_locked = JIO.locked

        class Rec:
            def __init__(self, path):
                seen.append(nc(path))
                self.l = real_locked(path)

            def __enter__(self):
                self.l.__enter__()
                return self

            def __exit__(self, *a):
                return self.l.__exit__(*a)
        JIO.locked = Rec
        try:
            G._job("z", status="done")
            GL._prune()
        finally:
            JIO.locked = real_locked
        ok(seen.count(nc(G.STATE_P)) >= 2, f"_job and gtalink._prune take state.json's lock between processes ({len(seen)} locks)")
    else:
        ok(False, "_job and gtalink._prune take state.json's lock between processes (no studio.jsonio)")
    # -- the notes
    G.NOTES_P = os.path.join(d, "notes.md")
    G.set_notes("- old line 1\n- old line 2")
    if WIN:
        t = hold_open(G.NOTES_P, 0.3)
        try:
            G.set_notes("- old line 1\n- old line 2\n- saved while read")
            e3 = None
        except Exception as e:                            # noqa: BLE001
            e3 = e
        t.join(5)
        ok(e3 is None and "saved while read" in G.notes(), f"the notes: Save while the page reads them -> saved ({e3})")
        with Refuse(G.NOTES_P, 2):
            try:
                G.add_note("a new lesson")
                e4 = None
            except Exception as e:                        # noqa: BLE001
                e4 = e
        n4 = G.notes()
        ok(e4 is None and "old line 1" in n4 and "saved while read" in n4 and "a new lesson" in n4,
           f"add_note: its read meets a rewrite -> read again; the old lines kept + the new one ({n4!r}, {e4})")
    else:
        skip("the notes through a rewrite (Windows only)")
    rawn = REAL_OPEN(G.NOTES_P, "rb").read()
    with Refuse(G.NOTES_P):
        try:
            G.add_note("never written")
            e5 = None
        except Exception as e:                            # noqa: BLE001
            e5 = e
    ok(isinstance(e5, PermissionError) and REAL_OPEN(G.NOTES_P, "rb").read() == rawn,
       f"add_note: a read that stays refused raises - the notes are never cut to one line ({e5!r})")
    # -- the other writes of studio.gta6 that the page / another thread may read meanwhile
    src_rk, src_cs = inspect.getsource(G._rk_convert), inspect.getsource(G._creator_sources)
    ok("JIO.replace(tmp, dst)" in src_rk and "os.replace(tmp, dst)" not in src_rk,
       "_rk_convert: the 1080p copy lands through jsonio.replace (a reader of the old copy no longer fails the conversion at once)")
    ok("JIO.write_text(" in src_cs and "os.replace(" not in src_cs, "_creator_sources: creators.md is written through jsonio.write_text")


# ================================================================================================ 5. the Autopilot state (site 1)
AP_CID, AP_CID2, AP_CID3 = "UC" + "a" * 22, "UC" + "b" * 22, "UC" + "c" * 22
AP_BASE = {                                             # a member's whole Autopilot setup, as state.json holds it
    "channel": {"link": "https://www.youtube.com/@megastories", "cid": AP_CID, "name": "Mega Stories", "subs": 12000,
                "handle": "@megastories"},
    "mode": "autopilot", "on": True, "tracking": True, "style": "documentary", "style_name": "Documentary", "voice": "clone:abc123",
    "voice_name": "Ma voix · 日本", "per_day": 1, "render": "page", "kind": "long", "short_format": None, "sfx": True,
    "queue": ["keep-1", "keep-2"], "catalog": "builtin:story", "catalog_from": "the built-in format", "created": 1763000000.0,
    "angle": {"name": "a0", "status": "follow the winners", "tried": {}}, "track_error": "e0", "script_auto": {"ok": True, "at": 0},
    "channels": [{"cid": AP_CID, "dir": "", "tracking": True, "lane": 0, "added": 1763000000.0},
                 {"cid": AP_CID2, "link": "https://www.youtube.com/@second", "name": "Second Stories", "handle": "@second",
                  "dir": "channels/" + AP_CID2, "tracking": True, "lane": 1, "added": 1763000100.0, "kind": "long"}],
    "archived": [{"cid": AP_CID3, "name": "Old channel", "dir": "channels/" + AP_CID3, "tracking": False, "removed": 1763000200.0}],
}
AP_KEYS = ("channel", "mode", "on", "style", "voice", "queue", "catalog", "created", "channels", "archived")
AP_RACE_S = 2.5
AP_CHILD = r'''
import json, os, sys, time
sys.path.insert(0, os.getcwd())
sys.dont_write_bytecode = True
from studio import autopilot as AP, scripter as SC
SC.auto_ok = lambda: True                                 # (the claude check itself: no claude call)
secs = float(sys.argv[1])
print("ready", flush=True)
sys.stdin.readline()
t0, n, errs, first, last_t = time.time(), 0, 0, "", 0.0
while time.time() - t0 < secs:
    n += 1
    t = time.time()
    try:
        AP._scripts_auto({"script_auto": {"at": 0}}, ask=True)    # the console's step: a fresh read, script_auto changed, saved
        last_t = t
    except BaseException as e:
        errs += 1
        first = first or (type(e).__name__ + ": " + str(e)[:160])
    time.sleep(0.001)
print(json.dumps({"n": n, "errs": errs, "first": first, "last_t": last_t}), flush=True)
'''
AP_NOTES = {"kind": "long", "n": 3, "median": 1000, "pull": [], "flop_words": [], "families": [], "hit_len": None, "flop_len": None,
            "best_day": None, "scoreboard": {"autopilot": {"n": 0, "median_x": None}, "own": {"n": 0, "median_x": None}},
            "angle": {"name": None, "status": "follow the winners"}, "studio": {}}
AP_MD = ("# What works on this channel (Autopilot - measured, rewritten after every track)\n\n- measured lines\n\n## Your notes\n"
         "my own note: Thursdays at 6 pm\n")


def _put(p, obj):
    """a file as the test sets it up (plain json, never the code under test)"""
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with REAL_OPEN(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, ensure_ascii=False)


def _raw(p):
    with REAL_OPEN(p, "rb") as fh:
        return fh.read()


def _old_bytes(obj, ensure_ascii):
    """obj as the old writers wrote it (json.dump into a text-mode file, indent 1) - the bytes every reader knows"""
    p = os.path.join(TMP, "old_format.json")
    with REAL_OPEN(p, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, ensure_ascii=ensure_ascii)
    return _raw(p)


def _same_format(what, p, ensure_ascii=False):
    try:
        b = _raw(p)
        exp = _old_bytes(json.loads(b.decode("utf-8")), ensure_ascii)
    except (OSError, ValueError) as e:
        ok(False, f"{what}: the file keeps its exact bytes - it could not even be read ({type(e).__name__}: {str(e)[:120]})")
        return
    ok(b == exp, f"{what}: the file keeps its exact bytes (indent 1, ensure_ascii {ensure_ascii}, the system's line ends) "
                 f"({len(b)} bytes{'' if b == exp else ', expected ' + str(len(exp))})")


def _num(s, pre):
    s = str(s or "")
    return int(s[len(pre):]) if s.startswith(pre) and s[len(pre):].isdigit() else -1


def ap_race():
    from studio import autopilot as AP, aptrack as APT, scripter as SC
    print(f"5. the Autopilot state: 4 writer threads + another process change one key each, 3 page threads read it ({AP_RACE_S} s)")
    _put(AP.STATE, AP_BASE)
    real_auto, SC.auto_ok = SC.auto_ok, (lambda: True)
    ch = child(AP_CHILD, AP_RACE_S)
    ready = wait_line(ch, "ready")
    ok(ready, "the other process (the Claude console's own step) is up")
    if not ready:
        SC.auto_ok = real_auto
        return
    lk, stop = threading.Lock(), threading.Event()
    last = {"angle": 0, "err": 0, "tracking": True}
    wn = {"angle": 0, "err": 0, "tracking": 0, "queue": 0}
    werr, rerr, wiped, back = [], [], [], []
    rn, unread, chgone = [0, 0, 0], [0, 0, 0], [0, 0, 0]

    def writer(kind):
        k = 0
        while not stop.is_set():
            k += 1
            try:
                if kind == "angle":                     # learn(): the angle it measured -> the state, saved
                    AP._angle_update({"angle": {"name": f"a{k}", "status": "follow the winners", "tried": {}}, "kind": "long"},
                                     {"rows": []}, [])
                    last["angle"] = k
                elif kind == "err":                     # the views check's error for the page (aptrack, the loop thread)
                    APT._ap_error(0, RuntimeError(f"e{k}"))
                    last["err"] = k
                elif kind == "tracking":                # the page's tracking switch
                    AP.set_tracking(k % 2 == 0)
                    last["tracking"] = k % 2 == 0
                else:                                   # the page's Remove from queue (an idea that is not queued: nothing changes)
                    AP.unqueue("never-queued")
                wn[kind] += 1
            except BaseException as e:                  # noqa: BLE001 - counted (a SystemExit too: "set up Autopilot first")
                with lk:
                    werr.append(f"{kind}: {type(e).__name__}: {str(e)[:160]}")
            time.sleep(0.001)

    def reader(i):
        seen = {"a": 0, "e": 0, "at": 0.0}
        while not stop.is_set():
            try:
                st = AP.state()                         # what the page's GET reads
                chs = AP.channels()
            except Exception as e:                      # noqa: BLE001 - counted
                with lk:
                    rerr.append(f"{type(e).__name__}: {str(e)[:160]}")
                continue
            rn[i] += 1
            if not st:
                unread[i] += 1                          # a read that failed: the page shows "set up Autopilot" for a poll
                continue
            miss = [k for k in AP_KEYS if k not in st]
            if miss:
                with lk:
                    wiped.append(miss)                  # a state on disk that lost the member's setup
                continue
            if len(chs) != 2:
                chgone[i] += 1                          # the channel list read as empty: the page loses the 2nd channel for a poll
            vals = (("a", _num((st.get("angle") or {}).get("name"), "a")), ("e", _num(st.get("track_error"), "e")),
                    ("at", (st.get("script_auto") or {}).get("at") or 0))
            for key, v in vals:
                if v < seen[key]:
                    with lk:
                        back.append((key, seen[key], v))   # an older state saved over a newer one: a lost update
                seen[key] = max(seen[key], v)
            time.sleep(0.001)
    th = [threading.Thread(target=writer, args=(k,), daemon=True) for k in ("angle", "err", "tracking", "queue")] + \
         [threading.Thread(target=reader, args=(i,), daemon=True) for i in range(3)]
    for t in th:
        t.start()
    ch.stdin.write("go\n")
    ch.stdin.flush()
    time.sleep(AP_RACE_S)
    stop.set()
    for t in th:
        t.join(60)
    SC.auto_ok = real_auto
    try:
        out, err = ch.communicate(timeout=90)
    except subprocess.TimeoutExpired:
        ch.kill()
        out, err = ch.communicate()
    cr = {}
    for line in (out or "").splitlines():
        if line.startswith("{"):
            try:
                cr = json.loads(line)
            except ValueError:
                pass
    ok(bool(cr), f"the other process reported its writes ({(err or '').strip()[-200:]})")
    try:
        final = json.loads(_raw(AP.STATE).decode("utf-8"))
    except (OSError, ValueError) as e:
        final = {"(unreadable)": str(e)}
    fmiss = [k for k in AP_KEYS if k not in final]
    lost_end = []
    if _num((final.get("angle") or {}).get("name"), "a") != last["angle"]:
        lost_end.append(f"angle {(final.get('angle') or {}).get('name')} != a{last['angle']}")
    if _num(final.get("track_error"), "e") != last["err"]:
        lost_end.append(f"track_error {final.get('track_error')} != e{last['err']}")
    if final.get("tracking") != last["tracking"]:
        lost_end.append(f"tracking {final.get('tracking')} != {last['tracking']}")
    if final.get("queue") != AP_BASE["queue"]:
        lost_end.append(f"queue {final.get('queue')}")
    if cr and ((final.get("script_auto") or {}).get("at") or 0) < (cr.get("last_t") or 0):
        lost_end.append("script_auto (the other process's last claude check)")
    left = tmps(AP.D)
    print(f"  RACE-AP: writes {sum(wn.values())} ok / {len(werr)} failed in the 4 threads, {cr.get('n', 0) - (cr.get('errs') or 0)} ok / "
          f"{cr.get('errs', '?')} failed in the other process; reads {sum(rn)}: {len(wiped)} WIPED (keys lost: "
          f"{wiped[0] if wiped else '-'}), {sum(unread)} unreadable (read as empty), {sum(chgone)} channel lists lost, {len(rerr)} "
          f"raised; lost updates {len(back)} seen going back + {len(lost_end)} at the end; the setup at the end: "
          f"{'all there' if not fmiss else 'LOST ' + str(fmiss)}; temp files left {len(left)}", flush=True)
    ok(not wiped and not fmiss, f"no wipe: no read ever saw a state that lost the member's setup, and all of it is there at the end "
                                f"({len(wiped)} wiped reads {wiped[:1]}, at the end {fmiss})")
    ok(not werr and cr.get("errs") == 0, f"no failed write: the 4 threads and the other process all landed ({len(werr)} + "
                                          f"{cr.get('errs')} failed; first: {(werr[:1] or [cr.get('first')])[0]})")
    ok(not sum(unread) and not sum(chgone) and not rerr,
       f"no unreadable read: the page never read the setup as empty or its channels as gone ({sum(unread)} empty, {sum(chgone)} "
       f"channel lists, {len(rerr)} raised {rerr[:1]})")
    ok(not back and not lost_end, f"no lost update: no key went back in a read, every writer's last change is on disk ({len(back)} back "
                                  f"{back[:2]}, at the end {lost_end[:3]})")
    ok(min(wn.values()) >= 10 and cr.get("n", 0) >= 10 and min(rn) >= 50,
       f"...and the race really ran: every writer >= 10 writes, every reader >= 50 reads ({wn}, other process {cr.get('n')}, reads {rn})")
    ok(not left, f"no temp file left next to state.json ({left[:3]})")
    _same_format("state.json (Autopilot)", AP.STATE)


def ap_refused():
    from studio import autopilot as AP, aptrack as APT, scripter as SC
    print("5b. every Autopilot read-modify-write with all reads of its file refused: the file is left as it was")
    tp, nm = os.path.join(AP.D, "track.json"), os.path.join(AP.D, "notes.md")
    hist = {"videos": {f"vid0000000{i}": {"id": f"vid0000000{i}", "title": f"Upload {i}", "snaps": [[1763000000 + i, 1000 * i]]}
                       for i in range(1, 4)}, "fetched": 1763000000, "read_videos": True}
    real_auto, SC.auto_ok = SC.auto_ok, (lambda: True)

    def second(fn):
        def run():
            with AP.on_channel(AP_CID2):
                fn()
        return run
    cases = [
        ("state.json", "the views check's error (aptrack._ap_error)", lambda: APT._ap_error(0, RuntimeError("could not read"))),
        ("state.json", "learn's angle (_angle_update)",
         lambda: AP._angle_update({"angle": {"name": "z", "status": "x", "tried": {}}}, {"rows": []}, [])),
        ("state.json", "the page's Remove from queue (unqueue)", lambda: AP.unqueue("keep-1")),
        ("state.json", "the page's tracking switch (set_tracking)", lambda: AP.set_tracking(False)),
        ("state.json", "the page's Pause (set_on)", lambda: AP.set_on(False)),
        ("state.json", "the claude check (_scripts_auto)", lambda: AP._scripts_auto({"script_auto": {"at": 0}}, ask=True)),
        ("state.json", "the 2nd channel's tracking switch (its view -> _save_ctx)", second(lambda: AP.set_tracking(False))),
        ("state.json", "the 2nd channel's removal (aptrack.remove_channel)", lambda: APT.remove_channel(AP_CID2)),
        ("track.json", "the channel's history at setup (_seed_track)",
         lambda: AP._seed_track({"videos": [{"id": "vid00000009", "title": "New", "views": 5}], "fetched": time.time()})),
        ("track.json", "the status dot's note (aptrack._note)", lambda: APT._note({"cid": AP_CID}, err="could not read")),
        ("notes.md", "the member's notes (set_member_notes)", lambda: AP.set_member_notes("a new note")),
        ("notes.md", "learn's rewrite of notes.md (_write_md)", lambda: AP._write_md(AP_NOTES, None)),
    ]
    try:
        for fname, what, fn in cases:
            _put(AP.STATE, AP_BASE)
            _put(tp, hist)
            with REAL_OPEN(nm, "w", encoding="utf-8") as fh:
                fh.write(AP_MD)
            p = {"state.json": AP.STATE, "track.json": tp, "notes.md": nm}[fname]
            before = _raw(p)
            e = None
            with Refuse(p) as rf:
                try:
                    fn()
                except BaseException as x:              # noqa: BLE001 - a refused read may raise: that is the point
                    e = x
            after = _raw(p)
            ok(after == before and rf.hits >= 1 and not tmps(AP.D),
               f"{what}: every read of {fname} refused -> {fname} as it was ({'raised ' + type(e).__name__ if e else 'returned'}; "
               f"{'unchanged' if after == before else 'CHANGED to ' + repr(after[:100].decode('utf-8', 'replace'))})")
    finally:
        SC.auto_ok = real_auto
    _put(tp, hist)
    AP._seed_track({"videos": [{"id": "vid00000009", "title": "Nouvelle vidéo", "views": 5}], "fetched": time.time()})
    _same_format("track.json (Autopilot)", tp)
    _put(AP.STATE, AP_BASE)                             # learn() whose OWN read of the state stays refused, the next reads fine (the
    before, nref = _raw(AP.STATE), len(JIO.READ_WAITS) + 1   # verifier's case): its angle came from nothing and was saved over the real one
    with Refuse(AP.STATE, n=nref) as rf:
        AP.learn({"rows": [], "median": None}, [])
    after = _raw(AP.STATE)
    now_ = "unchanged" if after == before else "angle now " + str(json.loads(after.decode("utf-8")).get("angle"))[:120]
    ok(after == before and rf.hits == nref, f"learn(): its own read of state.json refused (the next ones fine) -> state.json as it was, "
                                            f"the angle never reset ({rf.hits} refused; {now_})")
    bad = []                                            # every other save of the state: inside a locked, strict read-modify-write
    for mod in (AP, APT):
        for name, fn in inspect.getmembers(mod, inspect.isfunction):
            if fn.__module__ != mod.__name__ or name in ("_save_state", "_state_edit", "_save_ctx"):
                continue
            src = inspect.getsource(fn)
            if "_save_state(" in src and "_state_lock()" not in src:
                bad.append(f"{mod.__name__.split('.')[-1]}.{name}")
            bad += [f"{mod.__name__.split('.')[-1]}.{name}: {ln.strip()[:60]}" for ln in src.splitlines()
                    if "state()" in ln and "_save_state(" in ln]
    ok(not bad, f"every save of state.json in studio.autopilot / studio.aptrack is a locked, strict read-modify-write "
                f"(_state_edit / _state_lock + state(strict=True)) ({bad[:4]})")


def ap_notes_race():
    from studio import autopilot as AP
    print("5c. the member's notes: the page saves them while learn rewrites notes.md and the page reads them (1.5 s)")
    _put(AP.STATE, AP_BASE)
    nm = os.path.join(AP.D, "notes.md")
    with REAL_OPEN(nm, "w", encoding="utf-8") as fh:
        fh.write(AP_MD)
    AP.set_member_notes("note 0")
    stop, lk = threading.Event(), threading.Lock()
    last, errs, empty, reads, saves, learns = [0], [], [0], [0], [0], [0]

    def saver():
        k = 0
        while not stop.is_set():
            k += 1
            try:
                AP.set_member_notes(f"note {k}")        # the page's Save of "Your notes"
                last[0], saves[0] = k, saves[0] + 1
            except Exception as e:                      # noqa: BLE001 - counted
                with lk:
                    errs.append(f"save: {type(e).__name__}: {str(e)[:120]}")
            time.sleep(0.002)

    def learner():
        while not stop.is_set():
            try:
                AP._write_md(AP_NOTES, None)            # learn(): the measured part rewritten, "## Your notes" kept
                learns[0] += 1
            except Exception as e:                      # noqa: BLE001 - counted
                with lk:
                    errs.append(f"learn: {type(e).__name__}: {str(e)[:120]}")
            time.sleep(0.001)

    def reader():
        while not stop.is_set():
            try:
                t = AP._member_notes()                  # the page's notes box
            except Exception as e:                      # noqa: BLE001 - counted
                with lk:
                    errs.append(f"read: {type(e).__name__}: {str(e)[:120]}")
                continue
            reads[0] += 1
            if not t.startswith("note "):
                empty[0] += 1                           # the box showed no notes: a Save from it would lose them
            time.sleep(0.001)
    th = [threading.Thread(target=f, daemon=True) for f in (saver, learner, reader)]
    for t in th:
        t.start()
    time.sleep(1.5)
    stop.set()
    for t in th:
        t.join(30)
    end = AP._member_notes()
    print(f"  NOTES: {saves[0]} saves, {learns[0]} rewrites, {reads[0]} reads ({empty[0]} without the member's notes), {len(errs)} "
          f"errors {errs[:1]}; at the end {end!r} (last saved: 'note {last[0]}')", flush=True)
    ok(not empty[0] and end == f"note {last[0]}" and not errs and not tmps(AP.D) and saves[0] >= 10 and learns[0] >= 10,
       f"notes.md: the member's notes are never lost or read empty while learn rewrites the file ({empty[0]} reads without them, "
       f"the end {end!r} vs 'note {last[0]}', {len(errs)} errors, {saves[0]} saves / {learns[0]} rewrites)")


# ================================================================================================ 6. the other users (sites 2-6)
def _three(name, write, read, path, whole, n=120):
    """three threads write path at once (n writes each) while a reader reads it -> every write lands, every read whole, no temp"""
    errs, bad, reads, stop = [], [0], [0], threading.Event()

    def wr(i):
        for k in range(n):
            try:
                write(i, k)
            except Exception as e:                      # noqa: BLE001 - counted
                errs.append(f"{type(e).__name__}: {str(e)[:120]}")

    def rd():
        while not stop.is_set():
            try:
                v = read()
            except Exception as e:                      # noqa: BLE001 - a read that raised is not whole either
                v = e
            reads[0] += 1
            if not whole(v):
                bad[0] += 1
            time.sleep(0.0005)
    write(-1, -1)
    tr = threading.Thread(target=rd, daemon=True)
    tr.start()
    tw = [threading.Thread(target=wr, args=(i,)) for i in range(3)]
    [t.start() for t in tw]
    [t.join() for t in tw]
    stop.set()
    tr.join(10)
    try:
        v = json.loads(_raw(path).decode("utf-8"))
    except (OSError, ValueError) as e:
        v = e
    left = tmps(os.path.dirname(path))
    print(f"  {name}: {3 * n} writes, {len(errs)} failed; {reads[0]} reads, {bad[0]} not whole; the file at the end "
          f"{'whole' if whole(v) else 'BROKEN'}; temp files left {len(left)}", flush=True)
    ok(not errs and not bad[0] and whole(v) and not left,
       f"{name}: three threads write one file at once while the page reads it - every write lands, every read whole (valid JSON with "
       f"one of their contents), no temp left ({len(errs)} failed {errs[:1]}, {bad[0]} reads not whole, temp {left[:2]})")


def _refused(what, p, fn):
    """fn() with every read of p refused -> p as it was (fn may raise: a read that stays refused fails loudly)"""
    before = _raw(p)
    e = None
    with Refuse(p) as rf:
        try:
            fn()
        except BaseException as x:                      # noqa: BLE001
            e = x
    after = _raw(p)
    ok(after == before and rf.hits >= 1 and not tmps(os.path.dirname(p)),
       f"{what}: every read of {os.path.basename(p)} refused -> the file as it was ({'raised ' + type(e).__name__ if e else 'returned'}; "
       f"{'unchanged' if after == before else 'CHANGED to ' + repr(after[:100].decode('utf-8', 'replace'))})")


def _new_threads(before):
    for t in threading.enumerate():
        if t not in before and t is not threading.current_thread():
            t.join(15)


PAD = "y" * 2000
whole_d = lambda v: isinstance(v, dict) and v.get("pad") == PAD          # noqa: E731
whole_l = lambda v: isinstance(v, list) and len(v) == 2 and all(isinstance(x, dict) and x.get("pad") == PAD for x in v)   # noqa: E731


def sweep():
    print("6. the other users (sites 2-6): scripter, nichefeed, nichestart, user_styles, app.jobs")
    from studio import scripter as SC, nichefeed as NFD, nichestart as NS, user_styles as U
    from app import jobs as J
    d = os.path.join(TMP, "sweep")
    os.makedirs(d)
    k6 = dict(nfd=(NFD.D, NFD.FEEDS, NFD.SAVED), ns=(NS.D, NS.STATE, NS.BOX, NS.find), proj=J.PROJ,
              retry=getattr(J, "SAVE_RETRY_S", None))
    NFD.D = os.path.join(d, "nichefeed")
    NFD.FEEDS, NFD.SAVED = os.path.join(NFD.D, "feeds.json"), os.path.join(NFD.D, "saved.json")
    NS.D = os.path.join(d, "start")
    NS.STATE, NS.BOX = os.path.join(NS.D, "state.json"), os.path.join(NS.D, "box.json")
    J.PROJ = os.path.join(d, "projects")
    try:
        # -- site 2: scripter (a script's meta.json - the Script Reaper and the GTA 6 page read it; the requests)
        mp = SC.D("scripts", "zz-sweep", "meta.json")
        _three("scripter._w (a script's meta.json)", lambda i, k: SC._w(mp, {"title": "T", "w": i, "k": k, "pad": PAD}),
               lambda: SC._j(mp), mp, whole_d)
        rp = SC.D("requests", "zz-sweep-write.json")
        _put(rp, {"id": "zz-sweep-write", "kind": "write", "args": {"topic": "Deep sea mining", "catalog": "c1"}, "status": "running",
                  "created": 1763000000.0, "detail": "Claude is writing"})
        _refused("scripter._remember (what the prompt was built with -> the request)", rp,
                 lambda: SC._remember({"id": "zz-sweep-write"}, short_format="fact"))
        _refused("scripter.set_status (the request's status)", rp, lambda: SC.set_status("zz-sweep-write", "running", "still writing"))
        from flask import Flask
        from app import scripts_api as SA
        fa = Flask("jsonio_sweep")
        fa.logger.disabled = True
        fa.register_blueprint(SA.bp)
        cl = fa.test_client()
        sd = SC.D("scripts", "zz-sweep-edit")
        os.makedirs(sd, exist_ok=True)
        with REAL_OPEN(os.path.join(sd, "script.md"), "w", encoding="utf-8") as fh:
            fh.write("# The title\n\nThe words of the script, as it was written.\n")
        _put(os.path.join(sd, "meta.json"), {"title": "The title", "kind": "write", "catalog": "c1", "words": 9, "lang": "Français"})
        _refused("the page's script edit (POST /api/scripts/script/<sid>/save -> its meta.json)", os.path.join(sd, "meta.json"),
                 lambda: cl.post("/api/scripts/script/zz-sweep-edit/save", json={"text": "# The title\n\nThe words, edited now.\n"}))
        SC._w(mp, {"title": "Titre · 日本", "kind": "write"})
        _same_format("scripter._w (meta.json)", mp)
        # -- site 3: nichefeed (My feeds: the refresh thread rewrites them while the page polls)
        _three("nichefeed._w (feeds.json)",
               lambda i, k: NFD._w(NFD.FEEDS, [{"id": "s1", "w": i, "k": k, "pad": PAD}, {"id": "s2", "w": i, "k": k, "pad": PAD}]),
               NFD.sections, NFD.FEEDS, whole_l)
        secs = [{"id": "s1", "name": "Mining", "cid": "UC" + "m" * 22, "hidden": [], "hidden_ch": [], "channels": []},
                {"id": "s2", "name": "Ships", "cid": "UC" + "s" * 22, "hidden": [], "hidden_ch": [], "channels": []}]
        _put(NFD.FEEDS, secs)
        _put(NFD.SAVED, [{"id": "v1", "title": "Saved one", "sid": "s1"}, {"id": "v2", "title": "Saved two", "sid": "s2"}])
        _put(os.path.join(NFD.D, "feed_s1.json"), {"items": [{"id": "v1", "title": "One"}, {"id": "v3", "title": "Three"}],
                                                   "refreshed": 1763000000.0})
        _refused("nichefeed.remove (a feed section)", NFD.FEEDS, lambda: NFD.remove("s2"))
        _refused("nichefeed._put (a section saved after its refresh)", NFD.FEEDS, lambda: NFD._put(dict(secs[0], name="Mining 2")))
        _refused("nichefeed.unsave (a saved video)", NFD.SAVED, lambda: NFD.unsave("v1"))
        _refused("nichefeed.hide (\"not for me\": the section's feed)", os.path.join(NFD.D, "feed_s1.json"), lambda: NFD.hide("s1", "v3"))
        _put(NFD.FEEDS, secs)
        NFD._put(dict(secs[1], name="Navires · 日本"))
        _same_format("nichefeed._w (feeds.json)", NFD.FEEDS)
        # -- site 4: nichestart (Don't know where to start: the find thread writes while app/start_api reads)
        _three("nichestart._w (start/state.json)", lambda i, k: NS._w(NS.STATE, {"w": i, "k": k, "pad": PAD}), NS.state, NS.STATE,
               whole_d)
        _put(NS.STATE, {"seen": {"history": 1763000000.0}, "last": {"id": "x", "mode": "long", "niches": [{"label": "History"}]}})
        _put(NS.BOX, [{"cid": "UC" + "k" * 22, "name": "Kept one", "niche": "History"}, {"cid": "UC" + "j" * 22, "name": "Kept two"}])
        _refused("nichestart.unbox (the Saved channels box)", NS.BOX, lambda: NS.unbox("UC" + "j" * 22))
        _refused("nichestart.to_box (a niche into the box)", NS.BOX,
                 lambda: NS.to_box({"label": "Ships", "key": "ships"}, {"cid": "UC" + "n" * 22, "name": "New", "url": "u"}, "long"))

        def find_fails():
            NS.find = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("YouTube said no"))
            th0 = list(threading.enumerate())
            try:
                NS.find_bg("long")
            finally:
                _new_threads(th0)
                NS._RUN.clear()
        _refused("nichestart.find_bg's error (the page's last list kept)", NS.STATE, find_fails)
        NS.find = k6["ns"][3]
        NS._w(NS.STATE, {"last": {"label": "Géographie · 日本"}})
        _same_format("nichestart._w (start/state.json)", NS.STATE)
        # -- site 5: user_styles.write (a Video Reaper request: the download thread rewrites it while the page polls it)
        sid = "zz-sweep-style"
        os.makedirs(U.path(sid), exist_ok=True)
        req = {"id": sid, "name": "Sweep", "niche": "test", "notes": "", "files": [], "status": "downloading", "stage": "download",
               "pct": 0, "detail": "Downloading", "created": 1763000000.0}
        rq = U.path(sid, "request.json")
        _three("user_styles.write (a Video Reaper request)", lambda i, k: U.write(dict(req, w=i, k=k, pad=PAD)),
               lambda: (U.read(sid) if any(r.get("id") == sid for r in U.requests()) else None), rq, whole_d)
        if WIN:
            U.write(dict(req))
            t = hold_open(rq, 1.5)
            t0, e5 = time.time(), None
            try:
                U.write(dict(req, detail="landed while the page held it"))
            except Exception as e:                      # noqa: BLE001
                e5 = e
            dt = time.time() - t0
            t.join(5)
            ok(e5 is None and (U.read(sid) or {}).get("detail") == "landed while the page held it" and not tmps(U.path(sid)),
               f"Windows: user_styles.write meets a reader holding request.json 1.5 s -> it waits and lands, no temp left ({dt:.2f} s, "
               f"{type(e5).__name__ if e5 else 'landed'}: {str(e5 or '')[:120]}, temp {tmps(U.path(sid))[:2]})")
        else:
            skip("user_styles.write held by a reader (Windows only)")
        U.write(dict(req, name="Stil · 日本"))
        _same_format("user_styles.write (request.json)", rq)
        # -- site 6: app.jobs.save (job.json: the studio's job thread writes it while the page / the console read it)
        j = {"id": "zzsweep1", "slug": "zz-sweep-job", "title": "Sweep", "status": "running", "stage": "render", "options": {},
             "stages": {"render": {"label": "Render video", "status": "running", "pct": 10, "detail": ""}}, "created": 1763000000.0}
        jp = os.path.join(J.PROJ, j["slug"], "job.json")
        _three("app.jobs.save (job.json)", lambda i, k: J.save(dict(j, w=i, k=k, pad=PAD)), lambda: J.load_json(jp), jp, whole_d)
        if hasattr(J, "SAVE_RETRY_S"):
            J.SAVE_RETRY_S = 0.5
        if WIN:
            J.save(dict(j))
            t = hold_open(jp, 1.5)
            t0, e6 = time.time(), None
            try:
                J.save(dict(j, status="done"))
            except Exception as e:                      # noqa: BLE001
                e6 = e
            dt = time.time() - t0
            t.join(5)
            ok(e6 is None and (J.load_json(jp) or {}).get("status") == "done" and not tmps(os.path.dirname(jp)),
               f"Windows: jobs.save meets a reader holding job.json 1.5 s -> it waits and lands (it was dropped after 1 s), no temp "
               f"left ({dt:.2f} s, {e6!r}, temp {tmps(os.path.dirname(jp))[:2]})")
            J.save(dict(j, status="running"))
            lp = os.path.join(J.PROJ, j["slug"], "job.log")
            log0 = _raw(lp) if os.path.exists(lp) else b""
            t = hold_open(jp, 3.5)
            t0, e7 = time.time(), None
            try:
                J.save(dict(j, status="error", error="the render failed"))
            except Exception as e:                      # noqa: BLE001 - raising is loud too
                e7 = e
            dt = time.time() - t0
            t.join(6)
            for _ in range(80):                         # its retry (SAVE_RETRY_S) lands it once the reader is gone
                if (J.load_json(jp) or {}).get("status") == "error":
                    break
                time.sleep(0.1)
            log1 = _raw(lp) if os.path.exists(lp) else b""
            said = e7 is not None or len(log1) > len(log0)
            ok(said and (J.load_json(jp) or {}).get("status") == "error" and not tmps(os.path.dirname(jp)),
               f"Windows: jobs.save held 3.5 s is never dropped silently - said (job.log / raised), landed by its retry once the "
               f"reader is gone, no temp left ({dt:.2f} s; {'said' if said else 'SILENT'}; on disk "
               f"{(J.load_json(jp) or {}).get('status')}; temp {tmps(os.path.dirname(jp))[:2]})")
        else:
            skip("jobs.save held by a reader (Windows only)")
        J.save(dict(j, title="Vidéo · 日本"))
        _same_format("app.jobs.save (job.json)", jp, ensure_ascii=True)
    finally:
        NFD.D, NFD.FEEDS, NFD.SAVED = k6["nfd"]
        NS.D, NS.STATE, NS.BOX, NS.find = k6["ns"]
        J.PROJ = k6["proj"]
        if k6["retry"] is not None:
            J.SAVE_RETRY_S = k6["retry"]


keep = dict(state=G.STATE_P, root=G.ROOT, gp=G.GP_D, shots=G.SHOTS_P, media=G.MEDIA_D, notes=G.NOTES_P, tag=G.gameplay_tag,
            blk=G._yt_blocked, pack=G.pack, croot=GC.ROOT, find=GC.FIND_D, ldl=GL._download)
try:
    if not SWEEP_ONLY:
        race()
        link_flow()
        helper()
        users()
    ap_race()
    ap_refused()
    ap_notes_race()
    sweep()
finally:
    builtins.open, os.replace = REAL_OPEN, REAL_REPLACE
    G.STATE_P, G.ROOT, G.GP_D, G.SHOTS_P, G.MEDIA_D, G.NOTES_P = keep["state"], keep["root"], keep["gp"], keep["shots"], keep["media"], keep["notes"]
    G.gameplay_tag, G._yt_blocked, G.pack = keep["tag"], keep["blk"], keep["pack"]
    GC.ROOT, GC.FIND_D, GL._download = keep["croot"], keep["find"], keep["ldl"]
    _stop_children()
    for t_ in threading.enumerate():
        if t_.name.startswith("gta6-link-"):
            t_.join(30)
    shutil.rmtree(TMP, ignore_errors=True)
ok(not NET, f"no connection out of this PC ({NET})")
print(f"ALL OK ({N['ok']} checks)" if not N["bad"] else f"{N['bad']} FAILED of {N['ok'] + N['bad']}", flush=True)
sys.exit(1 if N["bad"] else 0)
