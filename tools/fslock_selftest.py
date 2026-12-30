"""O_EXCL lock files vs the Windows "delete pending" moment (studio/fslock.py excl_open + every lock site that uses it) - no network.

On Windows a lock file that its holder is removing while some other handle is open on it (a waiter reading its pid, the virus
scanner) stays "delete pending", and a new O_EXCL create of it raises PermissionError (errno 13) instead of FileExistsError - the
callers crashed on it (2026-11-14: tools/cloud_export_selftest.py "[Errno 13] Permission denied: ...\\fake\\faults.lock").

  .venv\\Scripts\\python.exe tools\\fslock_selftest.py        -> "ALL OK (N checks)" or the failed checks

  1 excl_open itself: a PermissionError while the file is there -> FileExistsError (busy); one with nothing there is tried again
    (the delete finished in between) -> the fd; one that stays with nothing there is raised as it is (a real permission problem,
    never "busy"); macOS / Linux: os.open's own errors
  2 every lock site that uses it, os.open patched for that one lock path (a live holder = a sleeping child process, not us):
      once     PermissionError once, the file already gone (its delete finished)   -> the site takes the lock (no crash, not busy)
      pending  a live holder's lock file being deleted (PermissionError while it is there, gone after 0.4 s) -> a waiting site
               waits and takes it once the file is gone; a give-up site answers busy - none takes it while the holder's file is there
      held     the same holder's file with the real os.open (FileExistsError, the path as before) -> the same answers
    + srcjson._lock in a folder that refuses its lock file: the PermissionError is raised (it waited forever: wait= was never reached)
  3 the one-time creates: the salts (gemkeys, netproxy: the salt another process writes is kept, never replaced; a real permission
    problem -> this process's own salt and no file claimed) and scripter._fresh (an id file being deleted = taken -> the next id;
    a real permission problem raises - never an id that was not reserved)
  4 a REAL delete-pending file (Windows: a handle open with FILE_SHARE_DELETE + the classic delete disposition on a second one):
    the raw os.open raises PermissionError, excl_open answers busy, a real lock site waits and takes it once the handle closes
  5 every lock site of 2 on a REAL delete-pending lock file (it cannot be read or removed, and stats with its holder's mtime), fresh
    and older than the site's stale time: a waiting site takes it once the handle closes, a give-up site answers busy (or takes it
    once it is gone) - each with at most CAP O_EXCL creates in that time (a stale lock whose remove Windows refuses spun at 100 % CPU:
    2026-11-14 review), and the give-up limits still hold on an old one (gta6 20 s, nicheideas 30 s on a sped-up clock; premiere wait=)
Every file goes to a temp folder."""
import atexit, ctypes, errno, json, os, shutil, socket, subprocess, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.dont_write_bytecode = True
TMP = tempfile.mkdtemp(prefix="fslock_")
atexit.register(shutil.rmtree, TMP, True)
os.environ["YTA_GEMKEYS_DIR"] = os.path.join(TMP, "gem")
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "lab")
os.environ["YTA_ANIMBUILDER_DIR"] = os.path.join(TMP, "ab")
os.environ["YTA_ANIMBUILDER_PROJ"] = os.path.join(TMP, "projects")
os.environ["YTA_NICHE_BOARDS"] = os.path.join(TMP, "boards")
os.environ["YTA_NO_AUTOPILOT"] = "1"


def _no_net(*a, **k):
    raise OSError("no network in the selftest")


socket.socket.connect = _no_net
socket.create_connection = _no_net

WIN = os.name == "nt"
REAL_OPEN = os.open
EXCL = os.O_CREAT | os.O_EXCL | os.O_WRONLY
N = {"ok": 0, "bad": 0}
FAILED = []


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    if not cond:
        FAILED.append(what)
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)


try:
    from studio import fslock as FL
except ImportError as e:                               # (before the fix: no helper - every check below fails, none crashes)
    FL = None
    print(f"  (no studio.fslock: {e})")

HOLDER = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(900)"])      # a live pid that is not ours
atexit.register(HOLDER.kill)
HP = HOLDER.pid
time.sleep(0.3)


def nc(p):
    return os.path.normcase(os.path.abspath(p))


class Patch:
    """os.open for ONE path (O_EXCL creates only): "once" = PermissionError once (the file is gone already), "pending" =
    PermissionError while the file is there (a delete-pending lock file), "always" = PermissionError every time (a folder that
    refuses the file), "count" = the real os.open; tries = the O_EXCL creates of that path in every mode"""

    def __init__(self, path, mode):
        self.p, self.mode, self.raised, self.tries = nc(path), mode, 0, 0

    def __call__(self, path, flags, mode=0o777, **k):
        if flags & os.O_EXCL and nc(path) == self.p:
            self.tries += 1
            if (self.mode == "once" and not self.raised) or self.mode == "always" or \
                    (self.mode == "pending" and os.path.lexists(path)):
                self.raised += 1
                raise PermissionError(errno.EACCES, "Permission denied", path)
        return REAL_OPEN(path, flags, mode, **k)

    def __enter__(self):
        os.open = self
        return self

    def __exit__(self, *a):
        os.open = REAL_OPEN


def rm(p):
    for _ in range(80):
        try:
            os.remove(p)
            return
        except FileNotFoundError:
            return
        except PermissionError:
            time.sleep(0.025)


def hold(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def release_later(p, after=0.4):
    t = threading.Thread(target=lambda: (time.sleep(after), rm(p)), daemon=True)
    t.start()
    return t


def body(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def ours(p):
    """the lock file is there and is not the holder's (this process made it)"""
    b = body(p)
    return b is not None and str(HP) not in b


def call(fn, limit=90):
    """fn() in a thread (a hung lock is a FAIL, never a hung selftest) -> "took" / "busy..." / "crash: ..." / "hung" """
    out = []

    def run():
        try:
            out.append(fn())
        except SystemExit as e:                        # a site's own busy answer ("ALREADY RUNNING", "could not take")
            out.append(f"busy (exit: {str(e.code)[:60]!r})")
        except BaseException as e:                     # noqa: BLE001
            out.append(f"crash: {type(e).__name__}: {e}")
    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(limit)
    return out[0] if out else "hung"


def scenarios(name, lock, take, kind, held_text):
    """the three cases for one lock site -> one check line (kind: "wait" or "giveup")"""
    res, why = {}, []
    if WIN:
        rm(lock)
        with Patch(lock, "once") as pt:
            res["once"] = call(take)
        if res["once"] != "took" or pt.raised != 1:
            why.append(f"once: {res['once']} (raised {pt.raised})")
        rm(lock)
        hold(lock, held_text)
        rl = release_later(lock)
        with Patch(lock, "pending") as pt:
            res["pending"] = call(take)
        rl.join()
        want = "took" if kind == "wait" else "busy"
        if not str(res["pending"]).startswith(want) or not pt.raised:
            why.append(f"pending: {res['pending']} (raised {pt.raised}, want {want})")
        rm(lock)
    hold(lock, held_text)
    rl = release_later(lock)
    res["held"] = call(take)
    rl.join()
    want = "took" if kind == "wait" else "busy"
    if not str(res["held"]).startswith(want):
        why.append(f"held: {res['held']} (want {want})")
    rm(lock)
    ok(not why, f"{name} ({kind}): " + (" | ".join(why) if why else ", ".join(f"{k} -> {v}" for k, v in res.items())))


# ================================================================== 1 excl_open
print("1 excl_open:")
if FL is None:
    ok(False, "studio.fslock.excl_open exists")
else:
    p = os.path.join(TMP, "u", "x.lock")
    os.makedirs(os.path.dirname(p))
    if WIN:
        hold(p, "1")
        with Patch(p, "pending") as pt:
            try:
                FL.excl_open(p)
                r = "fd"
            except FileExistsError:
                r = "busy"
            except OSError as e:
                r = f"{type(e).__name__}"
        ok(r == "busy" and pt.raised == 1, f"a PermissionError while the file is there (delete pending) -> FileExistsError ({r})")
        rm(p)
        with Patch(p, "once") as pt:
            fd = FL.excl_open(p)
        os.close(fd)
        ok(pt.raised == 1 and os.path.isfile(p), "a PermissionError with nothing there (the delete just finished) -> tried again -> the fd")
        rm(p)
        with Patch(p, "always") as pt:
            try:
                FL.excl_open(p)
                r = "fd"
            except FileExistsError:
                r = "busy"
            except PermissionError:
                r = "PermissionError"
        ok(r == "PermissionError" and pt.raised == 3 and not os.path.lexists(p),
           f"a PermissionError that stays with nothing there: raised as it is (a real permission problem, never busy) ({r}, {pt.raised} tries)")
    hold(p, "1")
    keep = FL.WINDOWS
    FL.WINDOWS = False
    try:
        with Patch(p, "pending"):
            try:
                FL.excl_open(p)
                r = "fd"
            except FileExistsError:
                r = "busy"
            except PermissionError:
                r = "PermissionError"
    finally:
        FL.WINDOWS = keep
    ok(r == "PermissionError", f"macOS / Linux: a PermissionError stays os.open's own ({r})")
    try:
        FL.excl_open(p)
        r = "fd"
    except FileExistsError:
        r = "busy"
    ok(r == "busy", "a held lock file (no patch): FileExistsError as before")
    rm(p)

# ================================================================== 2 every lock site
print("2 the lock sites:" + ("" if WIN else " (macOS / Linux: the held case only - the PermissionError cases are Windows-only)"))
NOW = time.time()
PIDJ = json.dumps({"pid": HP, "started": round(NOW, 1)})


def _site(name, build):
    """build() -> (lock, take, kind, held_text); an import / setup error is one FAIL line"""
    try:
        lock, take, kind, held = build()
    except BaseException as e:                          # noqa: BLE001
        ok(False, f"{name}: set-up failed ({type(e).__name__}: {e})")
        return
    scenarios(name, lock, take, kind, held)


def b_animbuilder():
    from studio import animbuilder as AB
    lock = os.path.join(TMP, "ab", ".save.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)

    def take():
        r = AB._pidlock(lock)
        if not r:
            return "busy"
        good = ours(lock)
        AB._unlock(r)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "giveup", PIDJ


def b_animindex():
    from studio import animindex as AI
    AI.DIR = os.path.join(TMP, "ab")
    lock = AI._f(".index.lock")

    def take():
        r = AI._take_lock()
        if not r:
            return "busy"
        good = ours(lock)
        AI._drop_lock(r)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "giveup", PIDJ


def b_clipper():
    from studio import clipper as CL
    base = os.path.join(TMP, "clip", "clips.json")
    os.makedirs(os.path.dirname(base), exist_ok=True)

    def take():
        with CL.Lock(base):
            good = ours(base + ".lock")
        return "took" if good else "took WITHOUT its file"
    return base + ".lock", take, "wait", str(HP)


def b_fake():
    from studio.cloudprov import fake as FK
    lock = os.path.join(TMP, "fake", "faults.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)

    def take():
        with FK._Lock(lock):
            good = ours(lock)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "wait", str(HP)


def b_gemkeys_lock():
    from studio import gemkeys as GK
    lock = os.path.join(TMP, "gem", "state.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)

    def take():
        if not GK._take_lock(lock):
            return "busy"
        good = ours(lock)
        rm(lock)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "wait", f"{HP} {NOW:.3f}"


def b_gta6():
    from studio import gta6 as G6
    base = os.path.join(TMP, "gta", "capture.json")
    os.makedirs(os.path.dirname(base), exist_ok=True)

    def take():
        with G6._CapLock(base) as c:
            good = c.mine and ours(base + ".lock")
        return "took" if good else "no lock file (the thread lock only)"
    return base + ".lock", take, "wait", str(HP)


def b_joblock():
    from studio import joblock as J
    J.QDIR = os.path.join(TMP, "sourcing")
    lock = os.path.join(J.QDIR, ".lock")

    def take():
        with J._qlock(wait=20):
            good = ours(lock)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "wait", str(HP)


def b_linkdl():
    from studio import linkdl as LD
    lock = os.path.join(TMP, "projects", ".stream_dl.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)

    def take():
        sl = LD._StreamLock()
        sl.p = lock
        with sl:
            good = ours(lock)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "wait", str(HP)


def b_netproxy_take():
    from studio import netproxy as NP
    NP.LANE_DIR = os.path.join(TMP, "lanes")
    lane = {"locked": True, "id": "abzzlane0001", "label": "selftest lane", "n": 9}
    lock = NP._lock(lane["id"])

    def take():
        if not NP._take(lane, "selftest"):
            return "busy"
        good = ours(lock)
        NP._free(lane["id"])
        return "took" if good else "took WITHOUT its file"
    return lock, take, "giveup", json.dumps({"pid": HP, "what": "selftest holder", "since": NOW, "lane": "selftest lane"})


def b_netproxy_break():
    from studio import netproxy as NP
    NP.LANE_DIR = os.path.join(TMP, "lanes")
    os.makedirs(NP.LANE_DIR, exist_ok=True)
    lid = "abzzlane0002"
    b = NP._lock(lid) + ".break"

    def take():
        return "took" if NP._break(lid) is True and not os.path.lexists(b) else "busy"
    return b, take, "giveup", str(HP)


def b_nichecomments():
    from studio import nichecomments as NC
    NC.CDIR = os.path.join(TMP, "comments")
    NC.RUN_LOCK = os.path.join(NC.CDIR, ".mine.lock")
    lock = NC.RUN_LOCK

    def take():
        with NC._RunLock():
            good = ours(lock)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "giveup", str(HP)


def b_nichefinder():
    from studio import nichefinder as NF
    NF.BLOCK_FILE = os.path.join(TMP, "nf", "blocked.json")
    lock = NF.BLOCK_FILE + ".lock"

    def take():
        with NF._block_lock():
            good = ours(lock)
        return "took" if good else "no lock file (wrote without it)"
    return lock, take, "wait", str(HP)


def b_nicheideas():
    from studio import nicheideas as NI
    NI.BOARDS = os.path.join(TMP, "boards")
    lock = NI._bpath("abzz board") + ".lock"

    def take():
        with NI._BLock("abzz board"):
            good = ours(lock)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "wait", str(HP)


def b_premiere():
    from studio import premiere as PR
    folder = os.path.join(TMP, "exports", "premiere_abzz")
    os.makedirs(os.path.dirname(folder), exist_ok=True)

    def take():
        with PR._Lock(folder, lambda *a: None, wait=20):
            good = ours(folder + ".lock")
        return "took" if good else "took WITHOUT its file"
    return folder + ".lock", take, "wait", f"{HP} {NOW:.0f}"


def b_reapchannel():
    from studio import reapchannel as RC, user_styles as U
    U.DIR = os.path.join(TMP, "user_styles")
    sid = "abzz_reap_style"
    os.makedirs(os.path.join(U.DIR, sid), exist_ok=True)
    lock = RC._lock_path(sid)

    def take():
        with RC._hold(sid, "selftest"):
            good = ours(lock)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "giveup", json.dumps({"pid": HP, "what": "fetch", "started": NOW})


def b_rushes():
    from studio import rushes as RU
    RU.P = lambda slug, *a: os.path.join(TMP, "projects", slug, *a)
    lock = RU.P("abzz-slug", "pool", "cat", ".scan_film1.lock")

    def take():
        with RU._film_lock("abzz-slug", "film1"):
            good = ours(lock)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "wait", json.dumps({"pid": HP, "t": round(NOW, 1)})


def b_user_styles():
    from studio import user_styles as U
    U.DIR = os.path.join(TMP, "user_styles")
    sid = "abzz_dl_style"
    lock = U._dl_lockfile(sid)
    os.makedirs(os.path.dirname(lock), exist_ok=True)

    def take():
        r = U._dl_lock(sid)
        if not r:
            return "busy"
        good = ours(lock)
        rm(r)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "giveup", str(HP)


def b_podcast():
    from app import podcast as PC
    PC.PROJ = os.path.join(TMP, "projects")
    slug = "abzz-pod"
    lock = os.path.join(PC.PROJ, slug, ".download.lock")
    os.makedirs(os.path.dirname(lock), exist_ok=True)

    def take():
        r = PC._dl_lock(slug)
        if not r:
            return "busy"
        good = ours(lock)
        rm(r)
        return "took" if good else "took WITHOUT its file"
    return lock, take, "giveup", str(HP)


def b_srcjson():
    from studio import srcjson as SJ
    target = os.path.join(TMP, "proj", "sources.json")
    os.makedirs(os.path.dirname(target), exist_ok=True)

    def take():
        with SJ._lock(target, wait=20):
            good = ours(target + ".lock")
        return "took" if good else "took WITHOUT its file"
    return target + ".lock", take, "wait", str(HP)


SITES = (("animbuilder._pidlock", b_animbuilder), ("animindex._take_lock", b_animindex), ("clipper.Lock", b_clipper),
         ("cloudprov.fake._Lock", b_fake), ("gemkeys._take_lock", b_gemkeys_lock), ("gta6._CapLock", b_gta6),
         ("joblock._qlock", b_joblock), ("linkdl._StreamLock", b_linkdl), ("netproxy._take", b_netproxy_take),
         ("netproxy._break", b_netproxy_break), ("nichecomments._RunLock", b_nichecomments),
         ("nichefinder._block_lock", b_nichefinder), ("nicheideas._BLock", b_nicheideas), ("premiere._Lock", b_premiere),
         ("reapchannel._hold", b_reapchannel), ("rushes._film_lock", b_rushes), ("user_styles._dl_lock", b_user_styles),
         ("app.podcast._dl_lock", b_podcast), ("srcjson._lock", b_srcjson))
for _n, _b in SITES:
    _site(_n, _b)

# a real permission problem at a site that waits (Patch "always": the folder refuses the lock file, nothing there): the error is
# raised - srcjson._lock took every PermissionError for a busy lock, its wait= check sat behind a getmtime of a file that was not
# there, and it waited forever (2026-11-14 review: hung in C:\Program Files as in a refusing temp folder)
try:
    from studio import srcjson as SJ
    _t = os.path.join(TMP, "proj", "refused", "sources.json")
    os.makedirs(os.path.dirname(_t), exist_ok=True)

    def _take_refused():
        with SJ._lock(_t, wait=1.0):
            return "took"
    with Patch(_t + ".lock", "always") as pt:
        r = call(_take_refused, limit=10)
    ok(r.startswith("crash: PermissionError") and not os.path.lexists(_t + ".lock"),
       f"srcjson._lock(wait=1) in a folder that refuses its lock file: the PermissionError raised, never a wait without end "
       f"({r[:60]}, {pt.tries} tries)")
except BaseException as e:                              # noqa: BLE001
    ok(False, f"srcjson._lock (a real permission problem): set-up failed ({type(e).__name__}: {e})")

# ================================================================== 3 the one-time creates
print("3 the one-time creates:")


def salt_case(name, salt_fn, salt_path, other, reset):
    """once -> its salt written; pending / held -> the salt another process writes is KEPT (never replaced); always (a real
    permission problem) -> this process's own salt, no file claimed"""
    why, res = [], {}
    os.makedirs(os.path.dirname(salt_path), exist_ok=True)
    if WIN:
        reset()
        rm(salt_path)
        with Patch(salt_path, "once") as pt:
            s = call(salt_fn)
        res["once"] = "written" if body(salt_path) == s else f"not written ({str(s)[:40]})"
        if res["once"] != "written" or pt.raised != 1:
            why.append(f"once: {res['once']} (raised {pt.raised})")
        for mode in ("pending", "held"):
            reset()
            hold(salt_path, "")                          # another process made it this instant and writes it now
            w = threading.Thread(target=lambda: (time.sleep(0.2), hold(salt_path, other)), daemon=True)
            w.start()
            if mode == "pending":
                with Patch(salt_path, "pending"):
                    s = call(salt_fn)
            else:
                s = call(salt_fn)
            w.join()
            res[mode] = "kept" if s == other and body(salt_path) == other else f"REPLACED / other ({str(s)[:20]}...)"
            if res[mode] != "kept":
                why.append(f"{mode}: {res[mode]}")
        reset()
        rm(salt_path)
        with Patch(salt_path, "always"):
            s = call(salt_fn)
        res["always"] = "own salt, no file" if isinstance(s, str) and len(s) >= 32 and not os.path.lexists(salt_path) else str(s)
        if res["always"] != "own salt, no file":
            why.append(f"always: {res['always']}")
    else:
        reset()
        hold(salt_path, "")
        w = threading.Thread(target=lambda: (time.sleep(0.2), hold(salt_path, other)), daemon=True)
        w.start()
        s = call(salt_fn)
        w.join()
        res["held"] = "kept" if s == other else "other"
        if res["held"] != "kept":
            why.append(f"held: {res['held']}")
    reset()
    rm(salt_path)
    ok(not why, f"{name}: " + (" | ".join(why) if why else ", ".join(f"{k} -> {v}" for k, v in res.items())))


try:
    from studio import gemkeys as GK
    salt_case("gemkeys._salt (create)", GK._salt, os.path.join(GK._dir(), "salt"), "a" * 64, GK._SALT.clear)
except BaseException as e:                              # noqa: BLE001
    ok(False, f"gemkeys._salt: set-up failed ({type(e).__name__}: {e})")
try:
    from studio import netproxy as NP
    NP.LANE_DIR = os.path.join(TMP, "lanes")
    salt_case("netproxy._salt (create)", NP._salt, os.path.join(NP.LANE_DIR, "salt"), "b" * 32, NP._SALT.clear)
except BaseException as e:                              # noqa: BLE001
    ok(False, f"netproxy._salt: set-up failed ({type(e).__name__}: {e})")

try:
    from studio import scripter as SC
    SC.LAB = os.path.join(TMP, "lab")
    why, res = [], {}
    idf = lambda i: SC.D("selftest", i + ".json")       # noqa: E731
    if WIN:
        rm(idf("abzz")); rm(idf("abzz-2"))
        with Patch(idf("abzz"), "once") as pt:
            res["once"] = call(lambda: SC._fresh("abzz", "selftest", ext=".json"))
        if res["once"] != "abzz" or pt.raised != 1 or not os.path.isfile(idf("abzz")):
            why.append(f"once: {res['once']} (raised {pt.raised})")
        rm(idf("abzz-2"))                               # abzz stays: a reserved id another writer is deleting right now
        with Patch(idf("abzz"), "pending") as pt:
            res["pending"] = call(lambda: SC._fresh("abzz", "selftest", ext=".json"))
        if res["pending"] != "abzz-2" or not pt.raised:
            why.append(f"pending: {res['pending']} (raised {pt.raised}, want abzz-2)")
        rm(idf("abzz")); rm(idf("abzz-2"))
        with Patch(idf("abzz"), "always"):
            res["always"] = call(lambda: SC._fresh("abzz", "selftest", ext=".json"))
        if not str(res["always"]).startswith("crash: PermissionError") or os.path.lexists(idf("abzz")):
            why.append(f"always: {res['always']} (want the PermissionError raised, no id)")
        else:
            res["always"] = "PermissionError raised (no id)"
    rm(idf("abzz")); rm(idf("abzz-2"))
    hold(idf("abzz"), "")
    res["held"] = call(lambda: SC._fresh("abzz", "selftest", ext=".json"))
    if res["held"] != "abzz-2":
        why.append(f"held: {res['held']} (want abzz-2)")
    rm(idf("abzz")); rm(idf("abzz-2"))
    ok(not why, "scripter._fresh (create, an id): " + (" | ".join(why) if why else ", ".join(f"{k} -> {v}" for k, v in res.items())))
except BaseException as e:                              # noqa: BLE001
    ok(False, f"scripter._fresh: set-up failed ({type(e).__name__}: {e})")

# ================================================================== 4 a real delete-pending file
print("4 a real delete-pending file (Windows):")
REAL = False                                            # this PC / folder made a real delete-pending lock file (part 5 runs)
if not WIN:
    print("  skip: Windows only (macOS / Linux remove a file's name at once - no delete-pending state)")
else:
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)   # our own handle: other modules' kernel32 setups stay untouched
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CreateFileW.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                                wintypes.HANDLE)
    k32.SetFileInformationByHandle.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)
    k32.SetFileInformationByHandle.restype = wintypes.BOOL
    k32.CloseHandle.argtypes = (wintypes.HANDLE,)
    BAD = wintypes.HANDLE(-1).value
    SHARE_ALL, GENERIC_READ, DELETE, OPEN_EXISTING, FILE_DISPOSITION_INFO = 1 | 2 | 4, 0x80000000, 0x00010000, 3, 4

    def pend(p, text=None, age=0):
        """p (text, default the holder's pid; mtime age s ago) made delete pending: a reader's handle stays open (FILE_SHARE_DELETE),
        a second handle sets the classic delete disposition and closes -> a function that closes the reader's handle (once, from
        any thread), or None when this PC cannot make that state"""
        hold(p, str(HP) if text is None else text)
        if age:
            os.utime(p, (time.time() - age, time.time() - age))
        h1 =k32.CreateFileW(p, GENERIC_READ, SHARE_ALL, None, OPEN_EXISTING, 0x80, None)
        if not h1 or h1 == BAD:
            return None
        h2 = k32.CreateFileW(p, DELETE, SHARE_ALL, None, OPEN_EXISTING, 0x80, None)
        if not h2 or h2 == BAD:
            k32.CloseHandle(h1)
            return None
        yes = ctypes.c_ubyte(1)
        set_ok = k32.SetFileInformationByHandle(h2, FILE_DISPOSITION_INFO, ctypes.byref(yes), 1)
        k32.CloseHandle(h2)
        if not set_ok:
            k32.CloseHandle(h1)
            return None
        gate = threading.Lock()
        left = [h1]

        def close():
            with gate:
                if left:
                    k32.CloseHandle(left.pop())
        return close

    p = os.path.join(TMP, "real", "faults.lock")
    os.makedirs(os.path.dirname(p))
    close = pend(p)
    if close is None:
        print(f"  skip: this PC / folder cannot hold a delete-pending file (CreateFile / SetFileInformationByHandle: "
              f"error {ctypes.get_last_error()})")
    else:
        try:
            try:
                os.close(REAL_OPEN(p, EXCL))
                raw = "fd"
            except PermissionError as e:
                raw = f"PermissionError {e.errno}"
            except FileExistsError:
                raw = "FileExistsError"
            if not (raw.startswith("PermissionError") and os.path.lexists(p)):
                print(f"  skip: this file system gives no delete-pending refusal here ({raw}) - nothing to test")
            else:
                REAL = True
                print(f"  (the set-up: the raw O_EXCL create of this delete-pending file -> {raw}, the name still listed - the crash "
                      f"of 2026-11-14)")
                if FL is None:
                    ok(False, "excl_open on it: busy (no studio.fslock)")
                else:
                    try:
                        FL.excl_open(p)
                        r = "fd"
                    except FileExistsError:
                        r = "busy"
                    except OSError as e:
                        r = type(e).__name__
                    ok(r == "busy", f"excl_open on it: busy (FileExistsError), not a crash ({r})")
                from studio.cloudprov import fake as FK
                timer = threading.Timer(0.4, close)
                timer.start()

                def take_real():
                    with FK._Lock(p):
                        good = ours(p)
                    return "took" if good else "took WITHOUT its file"
                r = call(take_real, limit=30)
                timer.join()
                ok(r == "took", f"cloudprov.fake._Lock waits for the delete-pending lock and takes it once the handle closes ({r})")
                close = None
        finally:
            if close:
                close()
            rm(p)
    p2 = os.path.join(TMP, "real", "clips.json.lock")
    close = pend(p2)
    if close is not None:
        from studio import clipper as CL
        timer = threading.Timer(0.4, close)
        timer.start()

        def take_clip():
            with CL.Lock(p2[:-5]):
                good = ours(p2)
            return "took" if good else "took WITHOUT its file"
        r = call(take_clip, limit=30)
        timer.join()
        rm(p2)
        ok(r == "took", f"clipper.Lock waits for a real delete-pending lock and takes it ({r})")

# ================================================================== 5 every lock site on a REAL delete-pending lock
print("5 every lock site on a REAL delete-pending lock file, fresh and older than its stale time (Windows):")
HOLD = 0.6               # s the other program keeps its handle open (the file stays delete pending), then the name goes
CAP = 150                # O_EXCL creates in that time: a site that polls makes a few dozen at most; one that spins makes a thousand +
OLD = 7 * 3600           # s: older than every site's stale time (fake 10 s, gta6 30 s ... reapchannel / rushes 6 h)


class FastClock:
    """a module's `time` swapped for a clock that jumps 10 s at every sleep: a site's own 20 s / 30 s give-up comes after a few
    real polls - a site that never sleeps never sees the clock move"""

    def __init__(self, mod):
        self.mod, self.off = mod, 0.0

    def time(self):
        return time.time() + self.off

    def sleep(self, s):
        time.sleep(s)
        self.off += 10

    def __getattr__(self, k):
        return getattr(time, k)

    def __enter__(self):
        self.keep, self.mod.time = self.mod.time, self
        return self

    def __exit__(self, *a):
        self.mod.time = self.keep


def on_pending(lock, text, age, take, hold_s=HOLD, limit=60):
    """take() while lock is a real delete-pending file (text, mtime age s ago) for hold_s s -> (answer, s, O_EXCL creates, CPU s);
    the handle is closed early once take() has answered"""
    rm(lock)
    close = pend(lock, text, age)
    if close is None:
        return "no delete-pending state", 0.0, 0, 0.0
    timer = threading.Timer(hold_s, close)
    timer.start()
    cpu = []

    def timed():
        c0 = time.thread_time()
        try:
            return take()
        finally:
            cpu.append(time.thread_time() - c0)
    t0 = time.time()
    with Patch(lock, "count") as pt:
        r = call(timed, limit=limit)
    dt = time.time() - t0
    timer.cancel()
    close()
    rm(lock)
    return r, dt, pt.tries, (cpu[0] if cpu else -1.0)


if not (WIN and REAL):
    print("  skip: " + ("Windows only" if not WIN else "this PC / folder made no delete-pending file (part 4)"))
else:
    for _n, _b in SITES:
        try:
            lock, take, kind, held = _b()
        except BaseException as e:                      # noqa: BLE001
            ok(False, f"{_n}: set-up failed ({type(e).__name__}: {e})")
            continue
        why, res = [], []
        for label, age in (("fresh", 0), ("old", OLD)):
            r, dt, tries, cpu = on_pending(lock, held, age, take)
            line = f"{label}: {r} in {dt:.1f} s, {tries} creates, {cpu:.2f} s CPU"
            res.append(line)
            good = r == "took" if kind == "wait" else (str(r).startswith("busy") or r == "took")
            if not good:
                why.append(f"{line} (want {'took' if kind == 'wait' else 'busy'})")
            elif tries > CAP:
                why.append(f"{line} (> {CAP} creates: it spins)")
        ok(not why, f"{_n} ({kind}): " + (" | ".join(why) if why else "; ".join(res)))

    # the give-up limits on an OLD delete-pending lock that outlives them (the stale remove is refused): each site's own answer,
    # never the lock taken once the file is gone - a refused remove went straight back to the create, past every limit
    _hold = 3.0
    try:
        from studio import gta6 as G6
        lock, take, _k, held = b_gta6()
        with FastClock(G6):
            r, dt, tries, cpu = on_pending(lock, held, OLD, take, hold_s=_hold)
        ok(r.startswith("no lock file") and dt < _hold - 0.3,
           f"gta6._CapLock gives up after its 20 s (clock sped up) on an old delete-pending lock that stays {_hold:.0f} s "
           f"({r} in {dt:.1f} s, {tries} creates)")
    except BaseException as e:                          # noqa: BLE001
        ok(False, f"gta6._CapLock give-up: set-up failed ({type(e).__name__}: {e})")
    try:
        from studio import nicheideas as NI
        lock, take, _k, held = b_nicheideas()
        with FastClock(NI):
            r, dt, tries, cpu = on_pending(lock, held, OLD, take, hold_s=_hold)
        ok(r.startswith("busy (exit: 'the board is busy") and dt < _hold - 0.3,
           f"nicheideas._BLock answers 'the board is busy' after its 30 s (clock sped up) on an old delete-pending lock that stays "
           f"{_hold:.0f} s ({r} in {dt:.1f} s, {tries} creates)")
    except BaseException as e:                          # noqa: BLE001
        ok(False, f"nicheideas._BLock give-up: set-up failed ({type(e).__name__}: {e})")
    try:
        from studio import premiere as PR
        _folder = os.path.join(TMP, "exports", "premiere_abzw")

        def _take_w1():
            try:
                with PR._Lock(_folder, lambda *a: None, wait=1):
                    return "took"
            except PR.ExportError as e:
                return f"busy (ExportError: {str(e)[:40]})"
        r, dt, tries, cpu = on_pending(_folder + ".lock", f"{HP} {NOW:.0f}", OLD, _take_w1, hold_s=_hold)
        ok(r.startswith("busy (ExportError") and dt < _hold - 0.3,
           f"premiere._Lock(wait=1) raises its ExportError on an old delete-pending lock that stays {_hold:.0f} s "
           f"({r} in {dt:.1f} s, {tries} creates)")
    except BaseException as e:                          # noqa: BLE001
        ok(False, f"premiere._Lock wait=: set-up failed ({type(e).__name__}: {e})")

# ================================================================== the end
os.open = REAL_OPEN
try:
    HOLDER.kill()
except OSError:
    pass
if N["bad"]:
    print(f"FAILED {N['bad']} of {N['ok'] + N['bad']} checks:")
    for f in FAILED:
        print("  - " + f)
    sys.exit(1)
print(f"ALL OK ({N['ok']} checks)")
