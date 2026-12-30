# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE.
"""A clip file another program holds open never stops the footage step (2026-12-01 - the owner's timed Autopilot test: the Editor
window played media/shot_17.mp4 while the footage step moved that refused clip to shot_17.alt.mp4: WinError 32, "Footage search
failed (YouTube may be blocking)" and the run went to error after 16 of 267 shots). Fully offline: temp folders only, Flask's test
client (never the live studio on port 8765), fake searches / downloads / picture checks, no window, no network.

    .venv\\Scripts\\python.exe tools\\media_lock_selftest.py      -> "ALL OK (N checks)" or every failed check

1. app/fileserve.py open_shared (Windows: FILE_SHARE_DELETE): the open file can be renamed (os.replace) and removed (os.remove)
   while it is open, the rest of it still reads whole, a new file can take its name, its handle is not inherited; a plain open()
   refuses that rename (WinError 32 - the control); a missing file -> FileNotFoundError
2. the answers (Flask's test client): send_file / send_from_directory give flask's own answer for the same file - status, body,
   Content-Length, Content-Type, Content-Disposition, ETag, Last-Modified, Cache-Control, Accept-Ranges, Content-Range - for a
   full GET, a Range (206 + the right bytes), a suffix range, If-None-Match / If-Modified-Since (304), a range past the end (416),
   HEAD and a download (attachment); a missing file / a path out of the folder -> 404; while an answer is open (a paused <video>)
   its file can be renamed and removed and the answer still sends its own bytes - flask's plain answer refuses that rename
3. the Editor window's routes (app/editor_api.py) on a temp projects/ folder: a shot's clip 200, a Range 206 with the right bytes,
   If-None-Match with its ETag 304, a file gone since the look -> 404; a shot the footage step is still checking (no sources.json
   entry yet: the window shows the candidate) is moved to its .alt.mp4 by fetch._swap while its answer is open - the test's bug
4. studio/fetch.py _swap / _rm: a file a plain open() holds in another thread is retried until it is freed (then done); never freed
   (LOCK_WAIT_S lowered): _rm -> False and the file in _STUCK, _swap -> PermissionError, _moved -> False with the destination as it
   was; a destination the studio's own answer holds (open_shared) is replaced at once (renamed aside - Windows refuses a replace
   ONTO an open file even with FILE_SHARE_DELETE) and its reader still reads its old bytes; _stuck_sweep removes a freed file,
   never one a sources.json entry plays, and a shot's sweep only that shot's files; _shot_file: a shot's new clip goes to its own
   name - and while a refused clip another program holds keeps it (sharing reading only: no write either), to the shot's next
   free name: never onto the held file, never over a file already there; a redo's put-back while the shot's own file is held
   (fetch's _redo_end, the review's _put_back): the old clip goes back under a free name, no exception
5. the footage step for real (python -m studio.fetch's fetch(), one lane): a refused clip whose file another program holds (its
   move to the closest clip: WinError 32 here) is skipped with the plain line, the shot goes on to its next try - written under
   its next free name, never onto the held file - and keeps THAT clip, the next shot runs - no exception leaves the shot; every try
   of a shot held: the shot ends without a clip (a refused clip never becomes its clip), the run goes on, and the run's end
   removes the files once they are free; a refused clip held sharing only READING (a player - the media-lock review: the shot's
   later tries failed, and the library-stock cut onto it ended the whole step with ffmpeg's "Permission denied"): the later tries
   and the library clip go to the next free name. 5b: the subject's own films - a best near-tie take whose name is held goes to
   the next free name, never lost
6. app/jobs.py: the footage step's error names the real cause from the fetch's own last lines - a file lock (with the card's own
   way on: Resume / Try again in Autopilot), the YouTube wording only for a YouTube block, "The footage step stopped: <its error
   line>" otherwise (a chained traceback: its last error; the run file's own end; a stop before the run's file - another fetch of
   the video runs, a GTA 6 video without its pack: its message's first line), its exit code when no line says why; one shot's own
   failed download, a thread's traceback the run went on past are never taken for the run's stop; s_fetch reads the fetch's
   output (a fake fetch's traceback, the lock's message) and keeps rc 5's own message
7. the files: the licence notice on line 1 of app/fileserve.py, every project-file route on the shared answers, the export zip's
   opener, gta6 place's removals through fetch._rm, What's new's Fix entry inside the Fix block"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: never the real index)
import contextlib, io, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
try:
    sys.stdout.reconfigure(errors="backslashreplace")
except Exception:                                           # noqa: BLE001
    pass
WIN = os.name == "nt"
TMP = tempfile.mkdtemp(prefix="media_lock_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_FETCH_INBOX", "YTA_SMARTLIB_UNLOCK", "YTA_GATE_EXP", "YTA_ADAPT"):
    os.environ.pop(k, None)                                 # (the member's own settings never leak into the dry run)
os.environ.update(YTA_NO_GATE="1", YTA_NO_GATE_CACHE="1", YTA_NO_OVERLAY="1", NO_PROXY="", no_proxy="", YTA_SOURCING_QUEUE="0",
                  YTA_NO_POOL="1", YTA_FETCH_NO_SHEETS="1", YTA_NO_SMARTLIB="1", YTA_NO_TWO_TAKE="1", YTA_FETCH_MEMORY="0",
                  YTA_NO_PHOTO_FALLBACK="1", YTA_AUTOPILOT_DIR=os.path.join(TMP, "autopilot"),
                  YTA_TEAM_HOME=os.path.join(TMP, "team"), YTA_USER_STYLES=os.path.join(TMP, "user_styles"),
                  YTA_SMARTLIB_DIR=os.path.join(TMP, "smart"))
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = {"ok": 0, "bad": 0}
NOTICE = "The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL. Proprietary software; see LICENSE."


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(f"  {'ok' if cond else 'FAILED'}  {what}", flush=True)


def _no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = _no_net


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else json.dumps(data, indent=1).encode("utf-8"))


def get(path):
    with open(path, "rb") as fh:
        return fh.read()


def err_of(fn):
    """fn() -> None, or the exception it raised"""
    try:
        fn()
    except Exception as e:                                  # noqa: BLE001
        return e
    return None


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as fh:
        return fh.read()


class Holder:
    """another program holding `path` open: a plain open() in its own thread until release() - on Windows that handle refuses a
    rename or a delete of the file (no FILE_SHARE_DELETE), as a player / an antivirus scan / the old flask answer did. Elsewhere an
    open file blocks none of it: the refusal is made by hand there (os.replace / os.rename / os.remove of that path)"""

    def __init__(self, path):
        self.path, self.go, self.ready, self.real = path, threading.Event(), threading.Event(), {}
        if not WIN:
            mine = os.path.normcase(os.path.abspath(path))
            self.real = {k: getattr(os, k) for k in ("replace", "rename", "remove", "unlink")}

            def refused(k):
                def call(*a, **kw):
                    if any(isinstance(x, (str, os.PathLike)) and os.path.normcase(os.path.abspath(x)) == mine for x in a[:2]):
                        raise PermissionError(13, "in use by another program (test)")
                    return self.real[k](*a, **kw)
                return call
            for k in self.real:
                setattr(os, k, refused(k))
        self.t = threading.Thread(target=self._run, daemon=True)
        self.t.start()
        self.ready.wait(10)

    def _run(self):
        with open(self.path, "rb"):
            self.ready.set()
            self.go.wait(300)

    def release(self):
        self.go.set()
        self.t.join(10)
        for k, f in self.real.items():
            setattr(os, k, f)
        self.real = {}


class ReadHolder(Holder):
    """another program that opens `path` sharing READING only (a player's CreateFileW(GENERIC_READ, FILE_SHARE_READ) - the media-lock
    review's case): on Windows nobody else may rename, remove OR WRITE it - ffmpeg -y onto it fails ("Permission denied"), which a
    plain open() (it shares writing) never made fail. Elsewhere: Holder's own (a rename / a removal of it refused)"""

    def _run(self):
        if not WIN:
            return Holder._run(self)
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                                    wintypes.DWORD, wintypes.HANDLE]
        k32.CreateFileW.restype = wintypes.HANDLE
        k32.CloseHandle.argtypes = [wintypes.HANDLE]
        h = k32.CreateFileW(self.path, 0x80000000, 0x1, None, 3, 0x80, None)   # GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING
        if h in (None, ctypes.c_void_p(-1).value):
            self.ready.set()
            raise OSError(ctypes.get_last_error(), f"could not open {self.path}")
        try:
            self.ready.set()
            self.go.wait(300)
        finally:
            k32.CloseHandle(h)


try:
    # ================================================================================================ 1. open_shared
    print("1. app/fileserve.py open_shared")
    from app import fileserve as FS
    DATA = bytes(range(256)) * 400                          # (102,400 bytes)
    p1 = os.path.join(TMP, "one", "a.mp4")
    put(p1, DATA)
    fh = FS.open_shared(p1)
    try:
        head = fh.read(1000)
        e_mv = err_of(lambda: os.replace(p1, p1 + ".moved"))
        rest = fh.read()
        ok(e_mv is None and head + rest == DATA and os.path.isfile(p1 + ".moved") and not os.path.exists(p1),
           f"a file opened shared is renamed (os.replace) while it is open, and the rest of it still reads whole ({e_mv})")
        e_rm = err_of(lambda: os.remove(p1 + ".moved"))
        ok(e_rm is None and not os.path.exists(p1 + ".moved"), f"...and removed (os.remove) while it is open ({e_rm})")
        put(p1, b"a new file under the old name")
        fh.seek(0)
        ok(fh.read() == DATA and get(p1) == b"a new file under the old name",
           "...a new file takes its name at once, and the open file still reads its own bytes")
        ok(not WIN or os.get_inheritable(fh.fileno()) is False, "...its handle is never inherited by a child process")
    finally:
        fh.close()
    if WIN:
        p1b = os.path.join(TMP, "one", "b.mp4")
        put(p1b, DATA)
        with open(p1b, "rb"):
            e_plain = err_of(lambda: os.replace(p1b, p1b + ".moved"))
        ok(isinstance(e_plain, PermissionError) and getattr(e_plain, "winerror", None) == 32,
           f"the control: a plain open() (flask's old answer) refuses that rename - WinError 32, the error of the test ({e_plain!r})"[:220])
    e_miss = err_of(lambda: FS.open_shared(os.path.join(TMP, "one", "nope.mp4")))
    ok(isinstance(e_miss, FileNotFoundError), f"a missing file -> FileNotFoundError, as open() ({type(e_miss).__name__})")

    # ================================================================================================ 2. the answers
    print("2. send_file / send_from_directory: flask's own answer, the file opened shared")
    import flask
    D = os.path.join(TMP, "served")
    put(os.path.join(D, "clip.mp4"), DATA)
    put(os.path.join(D, "sub", "deep.mp4"), DATA[:5000])
    app = flask.Flask("media_lock_selftest")

    @app.get("/fs/<name>")
    def r_fs(name):
        return FS.send_file(os.path.join(D, name), mimetype="video/mp4", conditional=True, max_age=3600)

    @app.get("/flask/<name>")
    def r_flask(name):
        return flask.send_file(os.path.join(D, name), mimetype="video/mp4", conditional=True, max_age=3600)

    @app.get("/fsd/<path:p>")
    def r_fsd(p):
        return FS.send_from_directory(D, p, conditional=True)

    @app.get("/flaskd/<path:p>")
    def r_flaskd(p):
        return flask.send_from_directory(D, p, conditional=True)

    @app.get("/fsa/<name>")
    def r_fsa(name):
        return FS.send_from_directory(D, name, as_attachment=True, download_name="My video.mp4")

    @app.get("/flaska/<name>")
    def r_flaska(name):
        return flask.send_from_directory(D, name, as_attachment=True, download_name="My video.mp4")

    C = app.test_client()
    HDR = ("Content-Length", "Content-Type", "Content-Disposition", "ETag", "Last-Modified", "Cache-Control", "Accept-Ranges",
           "Content-Range")

    def same(a, b, what, **kw):
        ra, rb = C.open(a, **kw), C.open(b, **kw)
        diff = [h for h in HDR if ra.headers.get(h) != rb.headers.get(h)]
        good = ra.status_code == rb.status_code and ra.get_data() == rb.get_data() and not diff
        ok(good, f"{what}: {ra.status_code} - the same answer as flask's own" + ("" if good else
           f" (status {ra.status_code}/{rb.status_code}, headers {[(h, ra.headers.get(h), rb.headers.get(h)) for h in diff]})"))
        return ra
    full = same("/fs/clip.mp4", "/flask/clip.mp4", "send_file: a full GET")
    ok(full.status_code == 200 and full.get_data() == DATA and full.headers.get("ETag") and full.headers.get("Last-Modified")
       and full.mimetype == "video/mp4" and full.headers.get("Accept-Ranges") == "bytes",
       f"...200, the whole file, its ETag {full.headers.get('ETag')} and Last-Modified, video/mp4, Accept-Ranges: bytes")
    st_ = os.stat(os.path.join(D, "clip.mp4"))
    import zlib
    want_tag = f"\"{st_.st_mtime}-{st_.st_size}-{zlib.adler32(os.path.join(D, 'clip.mp4').encode()) & 0xFFFFFFFF}\""
    ok(full.headers.get("ETag") == want_tag, f"...werkzeug's own ETag for that path: a cached file / a ?v= link stays valid ({want_tag})")
    rg = same("/fs/clip.mp4", "/flask/clip.mp4", "a Range bytes=1000-1999", headers={"Range": "bytes=1000-1999"})
    ok(rg.status_code == 206 and rg.get_data() == DATA[1000:2000] and rg.headers.get("Content-Range") == f"bytes 1000-1999/{len(DATA)}",
       f"...206 with exactly those 1,000 bytes and Content-Range {rg.headers.get('Content-Range')}")
    sfx = same("/fs/clip.mp4", "/flask/clip.mp4", "a suffix Range bytes=-300", headers={"Range": "bytes=-300"})
    ok(sfx.status_code == 206 and sfx.get_data() == DATA[-300:], "...the file's last 300 bytes")
    tag = full.headers.get("ETag")
    r304 = same("/fs/clip.mp4", "/flask/clip.mp4", "If-None-Match with its ETag", headers={"If-None-Match": tag})
    ok(r304.status_code == 304 and not r304.get_data(), "...304, no body")
    rims = same("/fs/clip.mp4", "/flask/clip.mp4", "If-Modified-Since its Last-Modified",
                headers={"If-Modified-Since": full.headers.get("Last-Modified")})
    ok(rims.status_code == 304, "...304")
    r416 = same("/fs/clip.mp4", "/flask/clip.mp4", "a Range past the end", headers={"Range": f"bytes={len(DATA) + 10}-"})
    ok(r416.status_code == 416, "...416")
    rh = same("/fs/clip.mp4", "/flask/clip.mp4", "HEAD", method="HEAD")
    ok(rh.status_code == 200 and rh.headers.get("Content-Length") == str(len(DATA)) and not rh.get_data(), "...200, its length, no body")
    fd = same("/fsd/clip.mp4", "/flaskd/clip.mp4", "send_from_directory: a full GET")
    same("/fsd/sub/deep.mp4", "/flaskd/sub/deep.mp4", "send_from_directory: a file in a sub-folder")
    same("/fsd/clip.mp4", "/flaskd/clip.mp4", "send_from_directory: a Range", headers={"Range": "bytes=0-99"})
    r304d = same("/fsd/clip.mp4", "/flaskd/clip.mp4", "send_from_directory: If-None-Match with its own ETag (werkzeug's, its "
                 "safe_join path)", headers={"If-None-Match": fd.headers.get("ETag")})
    ok(r304d.status_code == 304, f"...304 ({r304d.status_code})")
    att = same("/fsa/clip.mp4", "/flaska/clip.mp4", "a download (as_attachment, its own name)")
    ok(att.headers.get("Content-Disposition", "").startswith("attachment"), f"...{att.headers.get('Content-Disposition')}")
    ok(C.get("/fs/nope.mp4").status_code == 404 and C.get("/fsd/nope.mp4").status_code == 404
       and C.get("/fsd/../one/b.mp4").status_code == 404 and C.get("/fsd/sub").status_code == 404,
       "a missing file, a path out of the folder and a folder -> 404")
    put(os.path.join(D, "held.mp4"), DATA)
    rs = C.get("/fs/held.mp4", buffered=False)              # (an answer still being sent: a paused <video>)
    it = iter(rs.response)
    first = next(it)
    try:
        e_mv = err_of(lambda: os.replace(os.path.join(D, "held.mp4"), os.path.join(D, "held.alt.mp4")))
        e_rm = err_of(lambda: os.remove(os.path.join(D, "held.alt.mp4")))
        body = first + b"".join(it)
    finally:
        rs.close()
    ok(e_mv is None and e_rm is None and body == DATA and not os.path.exists(os.path.join(D, "held.alt.mp4")),
       f"while its answer is open its file is renamed and removed, and the answer still sends its own bytes ({e_mv or e_rm})")
    if WIN:
        put(os.path.join(D, "held.mp4"), DATA)
        rf = C.get("/flask/held.mp4", buffered=False)
        it = iter(rf.response)
        next(it)
        try:
            e_old = err_of(lambda: os.replace(os.path.join(D, "held.mp4"), os.path.join(D, "held.alt.mp4")))
            b"".join(it)
        finally:
            rf.close()
        ok(isinstance(e_old, PermissionError), f"the control: flask's own answer refuses that rename while it is open ({e_old!r})"[:200])

    # ================================================================================================ 3. the Editor window
    print("3. the Editor window's routes (app/editor_api.py)")
    from app import editor as E, editor_api as EA
    PROJ = os.path.join(TMP, "projects")
    E.PROJ = PROJ
    SLUG = "lock-selftest-a1b2"
    PD = os.path.join(PROJ, SLUG)
    CLIP1, CAND2 = b"CLIP1" + bytes(range(256)) * 200, b"CAND2" + bytes(range(256)) * 150
    put(os.path.join(PD, "plan.json"), {"shots": [{"id": 1, "start": 0.0, "kind": "video"}, {"id": 2, "start": 4.0, "kind": "video"}]})
    put(os.path.join(PD, "sources.json"), {"1": {"platform": "youtube", "id": "abcdefghijk", "file": "media/shot_1.mp4", "kind": "video",
                                                  "from": 0.0, "to": 5.0}})
    put(os.path.join(PD, "media", "shot_1.mp4"), CLIP1)
    put(os.path.join(PD, "media", "shot_2.mp4"), CAND2)     # (shot 2 has no entry yet: the footage step is still checking it)
    eapp = flask.Flask("media_lock_editor")
    eapp.register_blueprint(EA.bp)
    EC = eapp.test_client()
    r1 = EC.get(f"/api/editor/{SLUG}/clip/1")
    ok(r1.status_code == 200 and r1.get_data() == CLIP1 and r1.mimetype == "video/mp4" and r1.headers.get("ETag")
       and "max-age=3600" in (r1.headers.get("Cache-Control") or ""),
       f"a shot's clip: 200, its bytes, video/mp4, its ETag, max-age 3600 ({r1.status_code})")
    r2 = EC.get(f"/api/editor/{SLUG}/clip/1", headers={"Range": "bytes=100-199"})
    ok(r2.status_code == 206 and r2.get_data() == CLIP1[100:200] and r2.headers.get("Content-Range") == f"bytes 100-199/{len(CLIP1)}",
       f"...a Range: 206 with the right bytes ({r2.headers.get('Content-Range')})")
    r3 = EC.get(f"/api/editor/{SLUG}/clip/1", headers={"If-None-Match": r1.headers.get("ETag")})
    ok(r3.status_code == 304, f"...If-None-Match with its ETag: 304 ({r3.status_code})")
    keep_clip = E.clip
    E.clip = lambda slug, sid: (os.path.join(PD, "media", "gone.mp4"), "video")
    try:
        r4 = EC.get(f"/api/editor/{SLUG}/clip/1")
    finally:
        E.clip = keep_clip
    ok(r4.status_code == 404, f"...a file gone between the window's look and the open: 404, never a crash ({r4.status_code})")

    # (the footage step's module, set up offline before it is imported: no proxy, its own temp folders)
    from studio import netproxy, progress, gate as G
    netproxy.ENV_FILE = os.path.join(TMP, ".env")
    netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
    os.makedirs(netproxy.LANE_DIR)
    put(netproxy.ENV_FILE, b"")
    from studio import fetch as F
    F.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
    put(F.COOKIES_TXT, b"# Netscape HTTP Cookie File\n")
    rs2 = EC.get(f"/api/editor/{SLUG}/clip/2", buffered=False)
    it = iter(rs2.response)
    first = next(it)
    try:
        t0 = time.time()
        e_sw = err_of(lambda: F._swap(os.path.join(PD, "media", "shot_2.mp4"), os.path.join(PD, "media", "shot_2.alt.mp4")))
        took = time.time() - t0
        body = first + b"".join(it)
    finally:
        rs2.close()
    ok(e_sw is None and took < 1.0 and body == CAND2 and get(os.path.join(PD, "media", "shot_2.alt.mp4")) == CAND2
       and not os.path.exists(os.path.join(PD, "media", "shot_2.mp4")),
       f"the test's bug: the window plays the clip the footage step is still checking (no entry yet) - its move to "
       f"shot_2.alt.mp4 goes through at once ({took:.2f} s) and the window's answer sends its own bytes ({e_sw})")

    # ================================================================================================ 4. _swap / _rm
    print("4. studio/fetch.py _swap / _rm / _moved / _stuck_sweep")
    ok(F.LOCK_WAIT_S == 10.0 and F._tries() == 100 and F.LOCKED == "a clip file was in use by another program - this clip is skipped",
       f"a held file is tried again for about 10 s ({F._tries()} tries, {F.LOCK_STEP_S} s apart); the plain line: {F.LOCKED!r}")
    L = os.path.join(TMP, "lock")
    pa, pb, pc = os.path.join(L, "a.mp4"), os.path.join(L, "b.mp4"), os.path.join(L, "c.mp4")
    put(pa, b"AAA")
    h = Holder(pa)
    threading.Timer(0.6, h.release).start()
    t0 = time.time()
    gone = F._rm(pa)
    took = time.time() - t0
    h.release()
    ok(gone is True and not os.path.exists(pa) and 0.4 <= took < 5,
       f"_rm: a file another program holds is tried again until it is freed, then removed ({took:.1f} s)")
    put(pa, b"AAA")
    h = Holder(pa)
    threading.Timer(0.6, h.release).start()
    t0 = time.time()
    e_sw = err_of(lambda: F._swap(pa, pb))
    took = time.time() - t0
    h.release()
    ok(e_sw is None and get(pb) == b"AAA" and not os.path.exists(pa) and 0.4 <= took < 5,
       f"_swap: the same - moved once it is freed ({took:.1f} s)")
    F.LOCK_WAIT_S, F.LOCK_STEP_S = 0.4, 0.05                # (never freed: the shortened wait)
    put(pa, b"NEW")
    put(pb, b"OLD")
    h = Holder(pa)
    try:
        t0 = time.time()
        gone = F._rm(pa)
        took = time.time() - t0
        key = os.path.normcase(os.path.abspath(pa))
        ok(gone is False and os.path.exists(pa) and key in F._STUCK and 0.3 <= took < 3,
           f"_rm of a file never freed: False after LOCK_WAIT_S ({took:.1f} s), never raised; kept in _STUCK for later")
        e_sw = err_of(lambda: F._swap(pa, pb))
        ok(isinstance(e_sw, PermissionError) and get(pb) == b"OLD" and get(pa) == b"NEW",
           f"_swap of a source never freed: its PermissionError after LOCK_WAIT_S - nothing moved ({type(e_sw).__name__})")
        ok(F._moved(pa, pb) is False and get(pb) == b"OLD" and get(pa) == b"NEW" and not [f for f in os.listdir(L) if f.endswith(".old")],
           "_moved: False, the destination as it was, no file renamed aside left")
    finally:
        h.release()
    put(pc, b"SERVED")
    put(pa, b"FRESH")
    fh = FS.open_shared(pc)                                 # (the studio's own answer holds the destination)
    try:
        t0 = time.time()
        e_sw = err_of(lambda: F._swap(pa, pc))
        took = time.time() - t0
        still = fh.read()
    finally:
        fh.close()
    ok(e_sw is None and took < 0.3 and get(pc) == b"FRESH" and still == b"SERVED" and not os.path.exists(pa)
       and not [f for f in os.listdir(L) if f.endswith(".old")],
       f"_swap ONTO a file the studio's own answer holds: done at once ({took:.2f} s - renamed aside: Windows refuses a replace onto "
       f"an open file even with delete sharing); its reader still reads its old bytes; nothing left aside ({e_sw})")
    put(pa, b"FRESH")
    put(pc, b"HELD")
    h = Holder(pc)
    try:
        e_sw = err_of(lambda: F._swap(pa, pc))
        ok(isinstance(e_sw, PermissionError) and get(pc) == b"HELD" and get(pa) == b"FRESH"
           and not [f for f in os.listdir(L) if f.endswith(".old")],
           "_swap onto a file a plain open() holds: its PermissionError after LOCK_WAIT_S - both files as they were")
    finally:
        h.release()
    SW = os.path.join(TMP, "sweep")
    cx_ = types.SimpleNamespace(root=SW, media=os.path.join(SW, "media"),
                                reg={"7": {"file": "media/shot_7.mp4"}, "9": {"file": None, "kind": "card"}})
    s7, s9, s8, s9p = (os.path.join(cx_.media, n) for n in ("shot_7.mp4", "shot_9.mp4", "shot_8.alt.mp4", "shot_9.prev.mp4"))
    hs = []
    for f in (s7, s9, s8, s9p):
        put(f, b"x")
        hs.append(Holder(f))
    try:
        stuck0 = [F._rm(f) for f in (s7, s9, s8, s9p)]
    finally:
        for hh in reversed(hs):                             # (last first: elsewhere each Holder put back the os functions it found)
            hh.release()
    keys = {os.path.normcase(os.path.abspath(f)) for f in (s7, s9, s8, s9p)}
    ok(stuck0 == [False] * 4 and keys <= F._STUCK, "four held files: each _rm False, each kept in _STUCK")
    left9 = F._stuck_sweep(cx_, "9")
    ok(left9 == [] and not os.path.exists(s9) and os.path.exists(s8) and os.path.exists(s7) and os.path.exists(s9p),
       "a shot's sweep (its end): only that shot's own refused file goes - another shot's stays, a redo's .prev copy stays")
    left = F._stuck_sweep(cx_)
    ok(left == [] and not os.path.exists(s8) and os.path.exists(s7) and os.path.exists(s9p) and not (keys & F._STUCK),
       "the run's sweep (its end): a freed file goes; a file a sources.json entry plays never does (shot 7's), nor a .prev copy - "
       "and none of them stays in _STUCK")
    # (the media-lock review: a held name is never written again - _shot_file gives the shot's next free name)
    SFR = os.path.join(TMP, "shotfile")
    SFM = os.path.join(SFR, "media")
    own4 = os.path.join(SFM, "shot_4.mp4")
    os.makedirs(SFM)
    ok(F._shot_file(SFM, 4) == own4 and F._media_rel(own4) == "media/shot_4.mp4",
       "_shot_file: a shot's new clip goes to its own name (media/shot_4.mp4) while nothing holds it")
    put(own4, b"REFUSED")
    put(os.path.join(SFM, "shot_4_2.mp4"), b"A FILE ALREADY THERE")
    h = ReadHolder(own4)
    try:
        e_w = err_of(lambda: open(own4, "wb").close()) if WIN else PermissionError()
        gone4 = F._rm(own4)
        nxt4 = F._shot_file(SFM, 4)
        ok(isinstance(e_w, PermissionError) and gone4 is False and nxt4 == os.path.join(SFM, "shot_4_3.mp4")
           and get(own4) == b"REFUSED" and get(os.path.join(SFM, "shot_4_2.mp4")) == b"A FILE ALREADY THERE",
           f"...a refused clip another program holds sharing only reading (no write either: {type(e_w).__name__}) that _rm could not "
           f"remove: the next free name - never onto the held file, never over a file already there ({os.path.basename(nxt4)})")
        ok(F._shot_file(SFM, 4, ".jpg") == os.path.join(SFM, "shot_4.jpg") and F._shot_file(SFM, 5) == os.path.join(SFM, "shot_5.mp4"),
           "...only that name: the shot's picture name and another shot's name stay their own")
    finally:
        h.release()
    ok(F._stuck_sweep(types.SimpleNamespace(root=SFR, media=SFM, reg={})) == [] and not os.path.exists(own4)
       and F._shot_file(SFM, 4) == own4, "...freed and swept: the shot's own name is its again")
    # a redo shot that found nothing better: its old clip's copy goes back - under the next free name while a refused try's file
    # holds the shot's own one (the put-back onto it failed, and the old entry then played the refused try's bytes)
    own6, keep6 = os.path.join(SFM, "shot_6.mp4"), os.path.join(SFM, "shot_6.prev.mp4")
    put(own6, b"A REFUSED TRY")
    put(keep6, b"THE OLD CLIP")
    old6 = {"platform": "youtube", "id": "oldOLDold06", "file": "media/shot_6.mp4", "from": 1.0, "to": 6.0}
    put(os.path.join(SFM, "shot_6.prev.json"), {"entry": old6, "copy": "shot_6.prev.mp4", "sig": None})
    cx6 = types.SimpleNamespace(root=SFR, media=SFM, prev={"6": (dict(old6), keep6, None)}, kept=[], claims=F.Claims({}, {}),
                                reg={"6": old6})
    h = ReadHolder(own6)
    try:
        F._rm(own6)                                         # (the refused try's file: still held - _STUCK)
        e6 = F._redo_end(cx6, "6", None, 0.0, lambda m: None) or {}
    finally:
        h.release()
    ok(e6.get("file") == "media/shot_6_2.mp4" and e6.get("kept") and get(os.path.join(SFM, "shot_6_2.mp4")) == b"THE OLD CLIP"
       and get(own6) == b"A REFUSED TRY" and not os.path.exists(keep6) and not os.path.exists(os.path.join(SFM, "shot_6.prev.json")),
       f"a redo that found nothing better while a refused try's file holds the shot's own name: its old clip goes back under the "
       f"next free name, never left behind that held file ({e6.get('file')})")
    F._stuck_sweep(types.SimpleNamespace(root=SFR, media=SFM, reg={"6": e6}))
    # ...and the review's own put-back (studio/review.py _put_back): the redo's new clip came under a free name and the review
    # refused it, while a player still holds the shot's own file sharing only reading - the old clip's copy goes to a name no entry
    # plays (a plain copy onto the held file raised: the whole review step stopped)
    from studio import review as RV
    PB = os.path.join(TMP, "putback")
    own8, new8 = os.path.join(PB, "media", "shot_8.mp4"), os.path.join(PB, "media", "shot_8_2.mp4")
    keep8 = os.path.join(PB, "review", "redo_keep", "8.mp4")
    put(own8, b"THE OLD CLIP")
    put(keep8, b"THE OLD CLIP")
    put(new8, b"THE REFUSED NEW CLIP")
    old8 = {"platform": "youtube", "id": "oldOLDold08", "file": "media/shot_8.mp4", "from": 1.0, "to": 6.0}
    now8 = {"platform": "youtube", "id": "newNEWnew08", "file": "media/shot_8_2.mp4", "from": 3.0, "to": 8.0}
    reg8 = {"8": dict(now8)}
    h = ReadHolder(own8)
    try:
        e8 = err_of(lambda: reg8.update(back=RV._put_back(PB, reg8, "8", old8, keep8, now8, "a talking head")))
    finally:
        h.release()
    b8 = reg8.get("back") or {}
    want8 = "media/shot_8_own.mp4" if WIN else "media/shot_8.mp4"   # (elsewhere an open file never refuses a write)
    ok(e8 is None and b8.get("file") == want8 and b8.get("kept") and reg8["8"] is b8
       and get(os.path.join(PB, *want8.split("/"))) == b"THE OLD CLIP" and not os.path.exists(new8),
       f"the review's put-back while a player holds the shot's own file (sharing only reading): the old clip goes back under a "
       f"name no entry plays, the refused new clip goes - no exception ({e8!r}, {b8.get('file')})")

    # ================================================================================================ 5. the footage step for real
    print("5. the footage step (fetch(), fake searches / downloads / picture checks)")
    WORK = os.path.join(TMP, "work")
    os.makedirs(os.path.join(WORK, "projects"))
    progress.ROOT = WORK
    REC, HELD, PLAN = [], {}, {}

    def fake_search(q, limit=8, cc=True, own_login=None):
        return [{"id": v, "title": f"{q} drone footage {v[-1]}", "duration": 700} for v in PLAN.get(q.split()[0], [])]

    def fake_dl(vid, dest, start, dur, total=0, tell=None):
        REC.append((vid, os.path.basename(dest)))
        if vid in HELD.get("release_on", ()):
            let_go_all()                                    # (the other program lets go of the files)
        with open(dest, "wb") as fh_:                       # (a file another program holds is never this try's: _shot_file)
            fh_.write((b"LOW!" if vid.startswith("low") else b"FACE" if vid.startswith("face") else b"GOOD") + vid.encode()
                      + bytes(6000))
        if vid in HELD.get("hold_on", ()) and vid not in HELD.setdefault("vids", set()):
            HELD["vids"].add(vid)                           # (another program opens the clip right after its first download)
            HELD.setdefault("hs", []).append(HELD.get("cls", Holder)(dest))
        return {"title": vid, "uploader": "Someone", "license": "Creative Commons Attribution license (reuse allowed)"}

    def let_go_all():
        for h_ in reversed(HELD.pop("hs", [])):             # (last first: elsewhere each Holder put back the os functions it found)
            h_.release()

    F._yt_search, F.yt_download = fake_search, fake_dl
    F._probe = lambda p: (1920, 1080, 60.0)
    F.clean_offset = lambda path, need, have: 0.0
    F.has_talking_head = F.has_qr = lambda p: False
    F.openverse_image = F.wiki_image = F.web_image = F.web_screenshot = lambda *a, **k: None
    F.sheets = lambda slug: None
    F._Ahead.start = lambda *a, **k: None
    F._net_ok = lambda timeout=5.0: True
    F.SEARCH_GAP_S = 0.0

    def score(path, texts):
        with open(path, "rb") as fh_:
            return 0.007 if fh_.read(4) == b"LOW!" else 0.5   # (0.007: under the picture check's bar, a closest-clip candidate)
    G.score, G.warm = score, (lambda: None)
    G.clip_emb, G.score_emb = (lambda path: None), (lambda emb, texts: 0.5)
    G.slide_prob = lambda path, ws=None, lt="": None
    G.slide_reason = lambda path, lt="": None
    G.file_reason = lambda path: None
    G.slide_ban = lambda *a, **k: None
    G.prefetch = lambda path, extra=None: None
    STOCK = os.path.join(TMP, "stock")
    put(os.path.join(STOCK, "stock.json"), [])             # (no library clip: what finds nothing ends as a card)
    F.STOCK_DIR = STOCK

    def plan(slug, qs):
        d = os.path.join(WORK, "projects", slug)
        os.makedirs(os.path.join(d, "media"), exist_ok=True)
        shots = [{"id": i + 1, "kind": "video", "start": i * 6.0, "text": f"line {i + 1}", "must_show": f"thing {i + 1}",
                  "queries": [q]} for i, q in enumerate(qs)]
        put(os.path.join(d, "plan.json"), {"subject": "", "photo_every": 0, "commentary": False, "pool": False, "shots": shots})
        put(os.path.join(d, "words.json"), {"duration": len(qs) * 6.0, "words": []})
        return d

    def run(slug):
        out, err = io.StringIO(), None
        cwd = os.getcwd()
        os.chdir(WORK)                                      # (fetch works in projects/<slug> of the folder it runs in)
        try:
            with contextlib.redirect_stdout(out):
                try:
                    F.fetch(slug)
                except BaseException as e:                  # noqa: BLE001 - (SystemExit too)
                    err = e
        finally:
            os.chdir(cwd)
        return out.getvalue().splitlines(), err

    F.LOCK_WAIT_S, F.LOCK_STEP_S = 0.3, 0.02
    # (a) the test's case: shot 1's first clip is refused (its picture) and another program holds its file when the step moves it to
    # the closest clip - WinError 32 stopped the whole step; now that ONE clip is skipped and the shot's next try - written under the
    # shot's next free name, never onto the held file (the media-lock review) - is its clip
    PLAN.update(alock=["lowAAAAAAA1", "goodAAAAAA1"], aok=["goodBBBBBB1"])
    HELD.clear()
    HELD.update(hold_on={"lowAAAAAAA1"})
    REC.clear()
    da = plan("lock-a", ["alock one", "aok two"])
    ma = os.path.join(da, "media")
    t0 = time.time()
    try:
        la, ea = run("lock-a")
    finally:
        still_held = bool(HELD.get("hs"))
        let_go_all()
    took = time.time() - t0
    rega = json.load(open(os.path.join(da, "sources.json"), encoding="utf-8"))
    sh1 = [l for l in la if l.startswith("[fetch] shot 1")]
    ok(ea is None and still_held, f"the run ends without an error while the other program still holds the file ({ea!r}, {took:.1f} s)")
    ok(any(F.LOCKED in l for l in sh1), "...shot 1 says the plain line: " + next((l for l in sh1 if F.LOCKED in l), "-")[:150])
    ok((rega.get("1") or {}).get("id") == "goodAAAAAA1" and (rega.get("1") or {}).get("file") == "media/shot_1_2.mp4"
       and ("goodAAAAAA1", "shot_1_2.mp4") in REC and get(os.path.join(ma, "shot_1_2.mp4"))[:15] == b"GOODgoodAAAAAA1"
       and get(os.path.join(ma, "shot_1.mp4"))[:4] == b"LOW!",
       f"...shot 1 went on to its next try, written under its next free name, and keeps THAT clip - the held file still has the "
       f"refused bytes: never written over, never the shot's clip ({(rega.get('1') or {}).get('file')})")
    ok((rega.get("2") or {}).get("id") == "goodBBBBBB1", f"...and the next shot ran ({(rega.get('2') or {}).get('id')})")
    ok(not os.path.exists(os.path.join(ma, "shot_1.alt.mp4")) and any("still held by another program" in l for l in sh1),
       "...no .alt.mp4 left; its end says the refused file is still held: "
       + next((l for l in sh1 if "still held" in l), "-")[:120])
    swept = F._stuck_sweep(types.SimpleNamespace(root=da, media=ma, reg=rega))
    ok(swept == [] and not os.path.exists(os.path.join(ma, "shot_1.mp4")) and os.path.exists(os.path.join(ma, "shot_1_2.mp4"))
       and not [p for p in F._STUCK if p.startswith(os.path.normcase(os.path.abspath(da)))],
       "...once the other program lets go, the sweep removes the refused file - never the clip shot 1's entry plays")
    # (b) every try of a shot held: each refused clip is skipped, each later try writes the next free name (never a held one), the
    # shot ends without a clip (a refused clip never becomes its clip), the run goes on, its end removes the files once they are free
    PLAN.update(block=["lowCCCCCCC1", "lowDDDDDDD1"], bok=["goodEEEEEE1"])
    HELD.clear()
    HELD.update(hold_on={"lowCCCCCCC1", "lowDDDDDDD1"}, release_on={"goodEEEEEE1"})
    REC.clear()
    db = plan("lock-b", ["block one", "bok two"])
    try:
        lb, eb = run("lock-b")
    finally:
        let_go_all()
    regb = json.load(open(os.path.join(db, "sources.json"), encoding="utf-8"))
    sh1 = [l for l in lb if l.startswith("[fetch] shot 1")]
    dl1 = [(v, f) for v, f in REC if v.startswith("low")]
    ok(eb is None and sum(F.LOCK_WHY in l for l in sh1) >= 2
       and dl1 == [("lowCCCCCCC1", "shot_1.mp4"), ("lowDDDDDDD1", "shot_1_2.mp4")] and REC[-1][0] == "goodEEEEEE1",
       f"both tries of shot 1 refused while their files were held: each skipped with the plain line, the 2nd written under the "
       f"next free name - never onto the held one -, no error ({eb!r}, {dl1})")
    ok((regb.get("1") or {}).get("file") is None and (regb.get("1") or {}).get("platform") == "none",
       f"...shot 1 ends without a clip - a refused clip never becomes its clip ({regb.get('1')})")
    ok(any("still held by another program" in l for l in sh1),
       "...its end says the files are still held: " + next((l for l in sh1 if "still held" in l), "-")[:150])
    ok((regb.get("2") or {}).get("id") == "goodEEEEEE1" and not [f for f in os.listdir(os.path.join(db, "media"))
                                                                if f.startswith("shot_1")]
       and not [p for p in F._STUCK if p.startswith(os.path.normcase(os.path.abspath(db)))],
       "...the next shot ran (the other program let go meanwhile) and the run's end removed the refused files: nothing under shot "
       "1's names")
    # (c) the media-lock review: a refused clip held by a program that shares READING only (a player) - nothing may write it. The
    # shot's later tries and the library-stock cut it falls back to went onto that name: each try's download failed, then ffmpeg's
    # "Permission denied" ended the whole footage step. Now they write the shot's next free name: the library clip is its clip
    STOCK2 = os.path.join(TMP, "stock2")
    os.makedirs(STOCK2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=25:duration=12", "-pix_fmt",
                    "yuv420p", "-c:v", "libx264", "-preset", "ultrafast", os.path.join(STOCK2, "xlock_one_stock.mp4")],
                   check=True, capture_output=True)
    put(os.path.join(STOCK2, "stock.json"), [{"file": "xlock_one_stock.mp4", "words": ["xlock", "one", "thing"]}])
    PLAN.update(xlock=["faceAAAAAA1"], yok=["goodFFFFFF1"])
    HELD.clear()
    HELD.update(hold_on={"faceAAAAAA1"}, cls=ReadHolder)
    REC.clear()
    keep_face, keep_stock = F.has_talking_head, F.STOCK_DIR
    F.has_talking_head, F.STOCK_DIR = (lambda p: get(p)[:4] == b"FACE"), STOCK2   # (its clips: a talking head - refused)
    dc = plan("lock-c", ["xlock one", "yok two"])
    mc = os.path.join(dc, "media")
    try:
        lc, ec = run("lock-c")
    finally:
        still_c = bool(HELD.get("hs"))
        let_go_all()
        F.has_talking_head, F.STOCK_DIR = keep_face, keep_stock
    regc = json.load(open(os.path.join(dc, "sources.json"), encoding="utf-8"))
    e1 = regc.get("1") or {}
    tries_c = [f for v, f in REC if v == "faceAAAAAA1"]
    ok(ec is None and still_c and (regc.get("2") or {}).get("id") == "goodFFFFFF1",
       f"a refused clip another program holds sharing only reading: the run ends without an error and the next shot ran ({ec!r})"[:230])
    ok(len(tries_c) >= 2 and tries_c[0] == "shot_1.mp4" and set(tries_c[1:]) == {"shot_1_2.mp4"},
       f"...the shot's later tries are written under its next free name, never onto the held file ({tries_c})")
    ok(e1.get("platform") == "library" and e1.get("file") == "media/shot_1_2.mp4"
       and os.path.getsize(os.path.join(mc, "shot_1_2.mp4")) > 1000 and get(os.path.join(mc, "shot_1.mp4"))[:4] == b"FACE",
       f"...the library clip it falls back to is cut to that free name - the shot's clip; the held file keeps its refused bytes "
       f"({e1.get('platform')}, {e1.get('file')})")
    ok(F._stuck_sweep(types.SimpleNamespace(root=dc, media=mc, reg=regc)) == [] and not os.path.exists(os.path.join(mc, "shot_1.mp4"))
       and os.path.exists(os.path.join(mc, "shot_1_2.mp4")), "...and the refused file goes once it is free - the shot's clip stays")
    # (c) the subject's own films (_film_pick): near-tie takes are juggled between the shot's own name and shot_<id>.film.mp4
    print("5b. the subject's own films: a held file while near-tie takes are compared (_film_pick)")
    FD = os.path.join(WORK, "projects", "film-lock")
    FM = os.path.join(FD, "media")
    os.makedirs(FM, exist_ok=True)
    TAKES = [{"a": 0.0, "e": 7.0, "ims": ["a0.jpg", "a1.jpg"]}, {"a": 30.0, "e": 37.0, "ims": ["b0.jpg", "b1.jpg"]}]
    FCFG = {}

    def fake_cut(src, dest, off, dur, *a, **k):
        n = FCFG["n"] = FCFG.get("n", 0) + 1
        sc_ = FCFG["sc"][0 if off < 20 else 1]               # (take A's window starts in 0-7 s, take B's in 30-37 s)
        with open(dest, "wb") as fh_:
            fh_.write(f"S={sc_:.3f}".encode() + bytes(6000))
        if n == FCFG.get("hold_after"):
            FCFG["h"] = Holder(dest)                        # (another program opens the take right after its cut)

    def film_score(path, texts):
        with open(path, "rb") as fh_:
            head_ = fh_.read(7)
        return float(head_[2:].decode()) if head_.startswith(b"S=") else score(path, texts)
    keep_g = (F._local_cut, F._films_reread, F._chan_bans, F._line_species, F._owner_text, G.score, G.score_pics_cached,
              G.owner_mark)
    F._local_cut, F._films_reread, F._chan_bans = fake_cut, (lambda cx: None), (lambda cx, shot: set())
    F._line_species, F._owner_text = (lambda cx, shot: (None, "")), (lambda cx, shot: "")
    G.score, G.owner_mark = film_score, (lambda *a, **k: None)
    G.score_pics_cached = lambda key, ims, texts: [0.50, 0.49, 0.495, 0.49]   # (two takes within FILM_TIE on their thumbnails)

    def film_pick(sc, hold_after):
        for f_ in os.listdir(FM):
            os.remove(os.path.join(FM, f_))
        FCFG.clear()
        FCFG.update(sc=sc, hold_after=hold_after)
        film = {"id": "filmAAAAAA1", "name": "Ocean film", "title": "The ocean film", "channel": "Ocean Channel", "why": "the "
                "subject's own film", "src": os.path.join(FD, "film.mp4"), "license": "standard", "takes": [dict(t) for t in TAKES]}
        shot = {"id": 1, "kind": "video", "start": 0.0, "end": 5.0, "text": "the ocean", "must_show": "the ocean",
                "queries": ["ocean waves"]}
        cxf = types.SimpleNamespace(films=[film], com=False, any_lic=True, film_word=None, prev={}, media=FM, root=FD,
                                    slug="film-lock", claims=F.Claims({}, {"1": 0.0}), plan={"subject": "ocean", "shots": [shot]},
                                    lang=None)
        said_ = []
        try:
            got_ = F._film_pick(cxf, 0, "1", shot, said_.append, any_line=True)
            e_f = None
        except Exception as ex:                             # noqa: BLE001
            got_, e_f = None, ex
        dest_ = os.path.join(FD, *str((got_ or {}).get("file") or "media/shot_1.mp4").split("/"))   # (the file its entry names)
        body_ = get(dest_)[:7] if os.path.exists(dest_) else b""
        if FCFG.get("h"):
            FCFG.pop("h").release()
        return got_, e_f, said_, body_, cxf.claims, os.listdir(FM)
    try:
        got, e_f, said, body, cl_, left = film_pick((0.30, 0.20), 1)
        ok(e_f is None and (got or {}).get("take") == [0.0, 7.0] and body == b"S=0.300" and "shot_1.film.mp4" not in left
           and any(F.LOCK_WHY in s and "this take is used" in s for s in said) and cl_.used.get("filmAAAAAA1") == [(0.0, 7.0)],
           f"the first passing take cannot be set aside (held): it passed every check and is in the shot's own name - used, the "
           f"near-ties are not cut, its take claimed ({(got or {}).get('take')}, {e_f!r})")
        got, e_f, said, body, cl_, left = film_pick((0.30, 0.60), 2)
        ok(e_f is None and (got or {}).get("take") == [30.0, 37.0] and body == b"S=0.600" and "shot_1.film.mp4" not in left
           and any("the other near-tie takes are not cut: this take is used" in s for s in said)
           and cl_.used.get("filmAAAAAA1") == [(30.0, 37.0)] and not cl_.res,
           f"a BETTER near-tie take that cannot be set aside (held): it is used where it is, the kept one goes and its take is "
           f"free again ({(got or {}).get('take')}, {e_f!r})")
        got, e_f, said, body, cl_, left = film_pick((0.60, 0.30), 2)
        ok(e_f is None and (got or {}).get("take") == [0.0, 7.0] and (got or {}).get("file") == "media/shot_1_2.mp4"
           and body == b"S=0.600" and get(os.path.join(FM, "shot_1.mp4"))[:7] == b"S=0.300" and "shot_1.film.mp4" not in left
           and cl_.used.get("filmAAAAAA1") == [(0.0, 7.0)] and not cl_.res and any(F.LOCKED in s for s in said),
           f"the best take cannot go back under the shot's own name (a no-better take's file held there - the media-lock review: it "
           f"was given up): it goes to the shot's next free name and is used, its take claimed; the held take is never its clip "
           f"({(got or {}).get('file')}, {e_f!r})")
        ok(F._stuck_sweep(types.SimpleNamespace(root=FD, media=FM, reg={"1": got or {}})) == []
           and not os.path.exists(os.path.join(FM, "shot_1.mp4")) and os.path.exists(os.path.join(FM, "shot_1_2.mp4")),
           "...the refused take's file goes once it is free - never the best take its entry plays")
    finally:
        (F._local_cut, F._films_reread, F._chan_bans, F._line_species, F._owner_text, G.score, G.score_pics_cached,
         G.owner_mark) = keep_g
    F.LOCK_WAIT_S, F.LOCK_STEP_S = 10.0, 0.1

    # ================================================================================================ 6. the job's error
    print("6. app/jobs.py: the footage step's error names the real cause")
    from app import jobs as J
    page_j, ap_j = {"options": {}}, {"options": {"autopilot": True}}
    TB = ["[fetch] shot 16: OK  Some clip @ 12s", "Traceback (most recent call last):",
          '  File "C:\\x\\studio\\fetch.py", line 8080, in _do_shot', "    os.replace(dest, alt_file)"]
    LOCK = TB + ["PermissionError: [WinError 32] Le processus ne peut pas acceder au fichier car ce fichier est utilise par un autre "
                 "processus: 'projects\\\\a\\\\media\\\\shot_17.mp4' -> 'projects\\\\a\\\\media\\\\shot_17.alt.mp4'"]
    m = J.fetch_failed(page_j, LOCK, 1)
    ok(m.startswith("The footage step stopped: a clip file was in use by another program") and "press Resume" in m
       and "finished shots" in m and "YouTube" not in m, f"a file lock (WinError 32): {m}")
    m = J.fetch_failed(ap_j, LOCK, 1)
    ok("in use by another program" in m and "press Try again on its card in Autopilot" in m, f"...an Autopilot video: its own button ({m[-70:]})")
    ok("in use by another program" in J.fetch_failed(page_j, TB + ["PermissionError: [WinError 5] Access is denied: "
                                                                  "'projects\\\\a\\\\media\\\\shot_3.mp4'"], 1),
       "...a replace onto a held file (WinError 5) too")
    m = J.fetch_failed(page_j, TB + ["YouTubeBlocked: ERROR: [youtube] abc: Sign in to confirm you're not a bot"], 1)
    ok(m == "Footage search failed (YouTube may be blocking: see log)", f"a real YouTube block keeps the YouTube wording: {m}")
    m = J.fetch_failed(page_j, TB + ["KeyError: 'shots'"], 1)
    ok(m == "The footage step stopped: KeyError: 'shots'", f"anything else: its own last error line ({m})")
    chained = TB + ["ValueError: the first", "", "During handling of the above exception, another exception occurred:", "",
                    "Traceback (most recent call last):", '  File "y.py", line 2, in <module>', "RuntimeError: the second"]
    m = J.fetch_failed(page_j, chained, 1)
    ok(m == "The footage step stopped: RuntimeError: the second", f"...a chained traceback: its last error ({m})")
    m = J.fetch_failed(page_j, ["[fetch] shot 3: download failed: HTTP Error 403: Forbidden", "[fetch] shot 4 (lane 2): try 1/8"], 3)
    ok(m == "The footage step stopped (exit code 3) - see the log",
       f"one shot's own failed download is never taken for the run's stop: its exit code ({m})")
    m = J.fetch_failed(page_j, ["[fetch] the last line"], 1, how="error: [WinError 32] The process cannot access the file because "
                                                                "it is being used by another process: 'x'")
    ok("in use by another program" in m, f"no traceback: the run file's own end names it ({m[:80]})")
    m = J.fetch_failed(page_j, [], 1, how="stopped: [fetch] no internet for 5 h - the fetch stopped.")
    ok(m == "The footage step stopped: [fetch] no internet for 5 h - the fetch stopped.", f"...a stop it said itself ({m})")
    # (the media-lock review: a stop before the run's file - no traceback, no run end - said "exit code 1"; a thread's traceback the
    # run went on past named the stop)
    from studio import joblock as JL
    BUSY = JL._busy_msg("my-video", {"pid": 4242, "started": time.time() - 300, "what": "footage fetch (studio.fetch)"},
                        "start another fetch / download").splitlines()
    m = J.fetch_failed(page_j, BUSY, 1)
    ok(m == "The footage step stopped: [lock] footage fetch (studio.fetch) is ALREADY RUNNING for my-video (pid 4242, started 5 min "
            "ago).", f"a stop before the run's file (no traceback, no run end): its own message's first line - another fetch of "
                     f"the video runs ({m[:120]})")
    from studio import gta6 as G6
    keep_np = (G6.needs_pack, G6.gameplay_list)
    G6.needs_pack, G6.gameplay_list = (lambda slug: True), (lambda: [])
    try:
        NOPACK = F.no_pack_stop("my-video") or ""
    finally:
        G6.needs_pack, G6.gameplay_list = keep_np
    m = J.fetch_failed(page_j, NOPACK.splitlines(), 1)
    ok(NOPACK.startswith("GTA 6 VIDEO WITHOUT THE OFFICIAL FOOTAGE PACK") and m == "The footage step stopped: " + NOPACK.splitlines()[0],
       f"...a GTA 6 video without its pack: the message's first line, never a later one of it ({m[:110]})")
    THR = ["Exception in thread fetch-ahead:", "Traceback (most recent call last):", '  File "x.py", line 1, in run',
           '    raise ValueError("ahead failed")', "ValueError: ahead failed", "[fetch] shot 30: OK  clip @ 3s",
           "[fetch] shot 31: OK  clip @ 9s"]
    m = J.fetch_failed(page_j, THR, 1, how="stopped: [fetch] no internet for 5 h - the fetch stopped.")
    ok(m == "The footage step stopped: [fetch] no internet for 5 h - the fetch stopped.",
       f"a thread's traceback the run went on past never names the stop - the run file's own end does ({m})")
    m = J.fetch_failed(page_j, THR[1:], 1)
    ok(m == "The footage step stopped (exit code 1) - see the log",
       f"...nor a traceback the run's own lines came after, with no end in the run file ({m})")
    J.PROJ = os.path.join(TMP, "jobprojects")
    JS = "zz-lock-job"
    put(os.path.join(J.PROJ, JS, "plan.json"), {"shots": [{"id": 1, "kind": "video", "start": 0.0}]})
    jj = {"id": "zzlockjob1", "slug": JS, "options": {}, "stages": {"fetch": {}}}
    J.RT[jj["id"]] = {}

    class _Fake:
        def __init__(self, rc, lines):
            self.pid, self.returncode, self.stdout = 424242, rc, iter([l + "\n" for l in lines])

        def poll(self):
            return self.returncode

        def wait(self, timeout=None):
            return self.returncode
    real_popen, fakes = subprocess.Popen, []
    subprocess.Popen = lambda *a, **k: fakes.pop(0)
    res = []
    try:
        for rc_, lines_ in ((1, LOCK), (5, ["[fetch] every lane's saved login looks stale"]), (0, ["[fetch] done"]), (1, BUSY)):
            fakes.append(_Fake(rc_, lines_))
            try:
                J.s_fetch(jj, redo=[1])
                res.append(None)
            except RuntimeError as e:
                res.append(str(e))
    finally:
        subprocess.Popen = real_popen
    ok(res[0] and res[0].startswith("The footage step stopped: a clip file was in use by another program"),
       f"s_fetch reads the fetch's own output: its traceback's WinError 32 is named ({str(res[0])[:90]})")
    ok(res[1] and res[1].startswith("No download lane could reach YouTube") and res[2] is None,
       f"...exit 5 keeps its own message, exit 0 goes on ({str(res[1])[:50]} / {res[2]})")
    ok(res[3] and res[3].startswith("The footage step stopped: [lock] footage fetch (studio.fetch) is ALREADY RUNNING"),
       f"...a fetch that stopped because another one runs: its own words ({str(res[3])[:100]})")

    # ================================================================================================ 7. the files
    print("7. the files")
    FSRC, API, SRV = read("app", "fileserve.py"), read("app", "editor_api.py"), read("app", "server.py")
    ok(FSRC.splitlines()[0].startswith("# " + NOTICE) and "_yta_require()" in FSRC and "FILE_SHARE_DELETE" in FSRC,
       "app/fileserve.py: the licence notice on line 1, the licence call, FILE_SHARE_DELETE")

    def body(src, head):
        """the source of the function whose def line contains head (to the next top-level line)"""
        i = src.find(head)
        if i < 0:
            return ""
        nxt = re.search(r"\n(?=@|def |class |[A-Za-z_])", src[i + len(head):])
        return src[i: i + len(head) + (nxt.start() if nxt else len(src))]
    routes = [("app/editor_api.py _file", body(API, "def _file("), "FS.send_file("),
              ("app/server.py /media", body(SRV, "def media("), "FS.send_from_directory(jobs.PROJ"),
              ("app/autopilot_api.py video", body(read("app", "autopilot_api.py"), "def video(rid)"), "FS.send_from_directory("),
              ("app/livewatch_api.py live_file", body(read("app", "livewatch_api.py"), "def live_file("), "FS.send_from_directory("),
              ("app/livewatch_api.py live_idea_file", body(read("app", "livewatch_api.py"), "def live_idea_file("), "FS.send_from_directory("),
              ("app/livehunt_api.py hunt_prev", body(read("app", "livehunt_api.py"), "def hunt_prev("), "FS.send_from_directory("),
              ("app/animbuilder_api.py clip", body(read("app", "animbuilder_api.py"), "def clip(eid)"), "FS.send_from_directory(")]
    bad = [n for n, b, want in routes if want not in b or re.search(r"(?<![.\w])send_(?:file|from_directory)\(", b)]
    ok(not bad, f"every route that serves a project's files answers through app/fileserve.py: {len(routes)} routes {bad or ''}")
    zp = body(read("studio", "premiere.py"), "def stream_zip(")
    ok("open_shared(p)" in zp and 'open(p, "rb")' not in zp, "the Premiere / Fast export zip opens each file shared")
    gp = body(read("studio", "gta6.py"), "def _place(")
    ok('F._rm(P("media", f))' in gp and 'os.remove(P("media", f))' not in gp and "del picks[sid]" in gp,
       "studio/gta6.py place removes a shot's files through fetch._rm, its own file last - one still held skips only that shot "
       "(a bare os.remove turned the fetch's official-moment tier off for the rest of the run)")
    wn = json.loads(read("library", "whatsnew.json"))
    isfx = lambda e_: str(e_.get("title", "")).startswith(("Fix:", "Fixes:"))     # noqa: E731
    k = next((i for i, e_ in enumerate(wn) if e_.get("id") == "2026-12-01-fix-editor-file-lock"), None)
    f0 = next((i for i, e_ in enumerate(wn) if isfx(e_)), None)
    e_ = wn[k] if k is not None else {}
    ok(k is not None and isfx(e_) and f0 is not None and f0 <= k and all(isfx(x) for x in wn[f0:k + 1]) and len(e_.get("items") or []) >= 3
       and e_.get("try") and "Editor window" in e_.get("title", "") and [x.get("id") for x in wn].count(e_["id"]) == 1,
       f"What's new: the Fix entry is inside the Fix block (never above a release or a feature), with its items and a try line "
       f"(at {k}, the block starts at {f0})")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not N['bad'] else str(N['bad']) + ' FAILED'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
