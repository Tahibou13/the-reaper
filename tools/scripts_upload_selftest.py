"""Script Reaper: uploading your own voice-over never fails on a temp file Windows holds (bug mwi43ab8-ccd1bd1b1e8f, 2026-11-15).

The member's log: POST /api/scripts/script/<id>/upload answered 500 - app/scripts_api.py upload_voice's os.remove(tmp) raised
PermissionError [WinError 32]: the temp copy of the upload (%TEMP%\\yta_upload_<name>.mp3) was still open in another program (an
antivirus scan of the new file, or a second upload of the same file name writing the same temp file). The voice-over itself was
converted fine. Now each upload has its own temp file, the upload's handle is released before the copy is removed, the remove is
tried again a few times, and a copy that is still held is logged and deleted later (at the next upload, at the studio's exit) -
never an error of the upload.

    .venv\\Scripts\\python.exe tools\\scripts_upload_selftest.py      -> "ALL OK (N checks)" or the first failed check

0. (2026-11-15 review) the studio's start: a temp copy an earlier studio left when it ended without its clean-up (its window
   closed, a licence stop) - a yta_upload_* file older than an hour - is deleted; a copy of the last hour and another program's
   file stay
1. the temp copy held open while the upload is converted (Windows: a file open in Python cannot be deleted - WinError 32; on
   another system os.remove is made to raise that error): the POST answers 200, voice.mp3 is saved, meta voice "uploaded", one
   log line names the copy, the copy waits for a later delete - and the next upload deletes it once it was let go
2. a copy let go during the retries: deleted in the same request, no log line, nothing left for later
3. two uploads of the same file name never share one temp copy
4. as before: no file -> 400, an unknown script -> 404, a file ffmpeg cannot read -> 400 with its error - and no temp copy left
5. (2026-11-15 review) an old copy is deleted at the next upload too; one another program still holds stays (no error) until it
   is let go; an upload's own copy is never deleted while it is converted
6. (2026-11-15 review) two uploads at once while an earlier held copy waits for its delete: both answer 200 (one was a 500 -
   list.remove: x not in list), the copy is deleted once
7. (2026-11-15 review) whatever deleting an earlier copy raises, the upload answers 200
No network, no studio: a temp script lab (YTA_SCRIPT_LAB), the real route through Flask's test client, real ffmpeg on a 1-s tone."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, io, json, os, shutil, socket, subprocess, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="yta_scripts_upload_selftest_")
os.environ["YTA_SCRIPT_LAB"] = os.path.join(TMP, "script_lab")     # before studio.scripter is imported: every script lives here
UP = os.path.join(TMP, "temp")                                    # the route's temp copies land here (and nowhere else)
os.makedirs(UP)
tempfile.tempdir = UP
OLD = time.time() - 2 * 3600                                      # (2026-11-15 review) in the temp folder before the studio starts:
STALE0 = os.path.join(UP, "yta_upload_k3j9x1q2.wav")              # a copy a studio left 2 h ago when its window was closed (no atexit)
FRESH0 = os.path.join(UP, "yta_upload_live1234.wav")              # an upload of a minute ago (another studio converts it)
OTHER0 = os.path.join(UP, "voice_backup.wav")                     # another program's file
for _p in (STALE0, FRESH0, OTHER0):
    with open(_p, "wb") as _fh:
        _fh.write(b"x" * 2048)
for _p in (STALE0, OTHER0):
    os.utime(_p, (OLD, OLD))


def _no_net(*a, **k):
    raise RuntimeError("a network call in the scripts upload selftest")


socket.socket.connect = _no_net
N = [0]


def ok(cond, what, more=""):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}" + (f"\n{more}" if more else ""))
    print(f"  ok  {what}")


from app import scripts_api as SA                                 # noqa: E402
from studio import scripter as SC                                 # noqa: E402
from flask import Flask                                           # noqa: E402

_fl = Flask(__name__)
_fl.register_blueprint(SA.bp)
C = _fl.test_client()
SID = "1115-upload-test"
d = SC.D("scripts", SID)
os.makedirs(d)
open(os.path.join(d, "script.md"), "w", encoding="utf-8").write("# Upload test\n\n## SCRIPT\nA short line for the test.\n")
SC._w(os.path.join(d, "meta.json"), {"title": "Upload test", "kind": "write"})
TONE = os.path.join(TMP, "my voice.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1", TONE], check=True)
_run = subprocess.run
CALLS, HELD = [], []


def tmp_of(cmd):
    """the temp copy an ffmpeg call of the route reads (its -i argument)"""
    return cmd[cmd.index("-i") + 1] if isinstance(cmd, list) and "-i" in cmd else None


def post(sid=SID, name="my voice.mp3", data=None):
    """the page's "Upload your own voice-over" (the real route) -> (status, json, what it printed)"""
    out = io.StringIO()
    files = {} if data is False else {"audio": (io.BytesIO(open(TONE, "rb").read() if data is None else data), name)}
    with contextlib.redirect_stdout(out):
        try:
            r = C.post(f"/api/scripts/script/{sid}/upload", data=files, content_type="multipart/form-data")
        except Exception as e:                                    # (the old route: the PermissionError reached the test client)
            return 500, {"error": f"{type(e).__name__}: {e}"}, out.getvalue()
    return r.status_code, r.get_json(silent=True) or {}, out.getvalue()


def left():
    """temp copies of the route still on disk"""
    return sorted(glob.glob(os.path.join(UP, "yta_upload_*")))


def later():
    return list(getattr(SA, "_LATER", []) or [])


real_remove = os.remove


def same(a, b):
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


try:
    print("0. the studio's start: an old temp upload a studio left when it ended without its clean-up is deleted")
    ok(not os.path.exists(STALE0), f"a yta_upload_ copy left 2 h ago (the window closed: no atexit) is deleted at the start ({left()})")
    ok(os.path.exists(FRESH0) and os.path.exists(OTHER0), "a copy of the last hour (an upload in progress) and another program's file stay")
    for _p in (STALE0, FRESH0, OTHER0):
        with contextlib.suppress(OSError):
            os.remove(_p)

    print("1. the temp copy is still open in another program while the upload is converted")

    def held_run(cmd, *a, **k):                                   # ffmpeg converts it, then "an antivirus" opens the copy
        r = _run(cmd, *a, **k)
        p = tmp_of(cmd)
        CALLS.append(p)
        if p and os.path.exists(p):
            HELD.append(open(p, "rb"))
        return r
    subprocess.run = held_run
    if os.name != "nt":                                           # (only Windows locks an open file: elsewhere the same error)
        def locked_remove(p, *a, **k):
            if any(not h.closed and os.path.samefile(h.name, p) for h in HELD if os.path.exists(p)):
                raise PermissionError(13, "The process cannot access the file because it is being used by another process", p, 32)
            return real_remove(p, *a, **k)
        os.remove = locked_remove
    st, js, said = post()
    ok(st == 200 and js.get("ok"), f"the POST answers 200 although the temp copy cannot be deleted (it was a 500): {st} {js}")
    ok(os.path.isfile(os.path.join(d, "voice.mp3")) and os.path.getsize(os.path.join(d, "voice.mp3")) > 1000,
       "the voice-over is saved as voice.mp3")
    ok((SC._j(os.path.join(d, "meta.json"), {}) or {}).get("voice") == "uploaded", "meta.json says voice: uploaded")
    first = CALLS[-1] if CALLS else None
    ok(bool(first) and os.path.exists(first) and first in later(),
       f"the held copy is left for a later delete ({first} in {later()})")
    ok(bool(first) and os.path.basename(first) in said and "later" in said.lower(),
       "one log line names the held copy and says it is deleted later", said)
    for h in HELD:
        h.close()
    HELD.clear()
    subprocess.run = _run
    os.remove = real_remove
    st, js, said = post()
    ok(st == 200 and not left() and not later(),
       f"the next upload deletes the copy the other program has let go of since - nothing is left ({left()}, {later()})")

    print("2. a copy let go during the retries is deleted in the same request")

    def brief_run(cmd, *a, **k):
        r = _run(cmd, *a, **k)
        p = tmp_of(cmd)
        if p and os.path.exists(p):
            h = open(p, "rb")
            HELD.append(h)
            threading.Timer(0.3, h.close).start()                 # the scan ends a moment later
        return r
    subprocess.run = brief_run
    if os.name != "nt":
        os.remove = locked_remove
    st, js, said = post()
    subprocess.run = _run
    os.remove = real_remove
    ok(st == 200 and not left() and not later() and "later" not in said.lower(),
       f"200, the copy deleted after a retry, no log line, nothing for later ({left()}, {later()})", said)
    HELD.clear()

    print("3. two uploads of the same file name never share one temp copy")
    CALLS.clear()

    def rec_run(cmd, *a, **k):
        CALLS.append(tmp_of(cmd))
        return _run(cmd, *a, **k)
    subprocess.run = rec_run
    post(name="take.mp3")
    post(name="take.mp3")
    subprocess.run = _run
    ok(len(CALLS) == 2 and all(CALLS) and CALLS[0] != CALLS[1],
       f"each upload converts its own temp copy ({[os.path.basename(c or '') for c in CALLS]})")
    ok(all(os.path.basename(c).startswith("yta_upload_") and c.endswith(".mp3") for c in CALLS),
       "the copy keeps the yta_upload_ name and the file's own extension (ffmpeg reads it as before)")
    ok(not left(), "...and both copies are gone after their upload")

    print("4. as before")
    st, js, _ = post(data=False)
    ok(st == 400 and "Choose an audio file" in str(js.get("error")), f"no file -> 400 Choose an audio file ({st} {js})")
    st, js, _ = post(sid="1115-no-such-script")
    ok(st == 404 and js.get("error") == "unknown script", f"an unknown script -> 404 ({st} {js})")
    os.remove(os.path.join(d, "voice.mp3"))
    st, js, _ = post(name="notes.mp3", data=b"this is not audio at all" * 40)
    ok(st == 400 and str(js.get("error", "")).startswith("Could not read that file"),
       f"a file ffmpeg cannot read -> 400 with its error ({st} {str(js)[:120]})")
    ok(not left(), f"...and its temp copy is deleted too ({left()})")

    print("5. old temp uploads go at the next upload too; one still held waits; an upload's own copy never")
    AB1 = os.path.join(UP, "yta_upload_abandon1.mp3")             # left 2 h ago by a studio that ended without its clean-up
    AB2 = os.path.join(UP, "yta_upload_scanning.wav")             # the same, still open in another program
    for p_ in (AB1, AB2):
        with open(p_, "wb") as fh:
            fh.write(b"x" * 2048)
        os.utime(p_, (OLD, OLD))
    HELD.append(open(AB2, "rb"))
    if os.name != "nt":
        os.remove = locked_remove
    st, js, said = post()
    os.remove = real_remove
    ok(st == 200 and not os.path.exists(AB1), f"the next upload deletes an old copy an earlier studio left ({st}, {left()})", said)
    ok(os.path.exists(AB2), "an old copy another program still holds stays - no error, the upload answers 200")
    for h in HELD:
        h.close()
    HELD.clear()
    st, js, said = post()
    ok(st == 200 and not left(), f"...and it goes at the next upload once it was let go ({left()})", said)
    stale = getattr(SA, "STALE_S", None)
    if stale is not None:
        SA.STALE_S = 0                                            # (every copy counts as old: only "in use" keeps one)
    seen = []

    def mid_run(cmd, *a, **k):                                    # another upload's clean-up runs while this one is converted
        p = tmp_of(cmd)
        SA._drop_later()
        seen.append(bool(p) and os.path.exists(p))
        return _run(cmd, *a, **k)
    subprocess.run = mid_run
    try:
        st, js, said = post()
    finally:
        subprocess.run = _run
        if stale is not None:
            SA.STALE_S = stale
    ok(st == 200 and seen == [True] and not left(), f"an upload's own copy is never deleted while it is converted ({st}, {seen})", said)

    print("6. two uploads at once while an earlier held copy waits for its delete")
    SID2 = "1115-upload-test-2"
    d2 = SC.D("scripts", SID2)
    os.makedirs(d2)
    open(os.path.join(d2, "script.md"), "w", encoding="utf-8").write("# Upload test 2\n\n## SCRIPT\nAnother short line.\n")
    SC._w(os.path.join(d2, "meta.json"), {"title": "Upload test 2", "kind": "write"})
    EARLY = os.path.join(UP, "yta_upload_earlier.mp3")            # an earlier upload's copy, let go of since: waiting in _LATER
    with open(EARLY, "wb") as fh:
        fh.write(b"x" * 4096)
    SA._LATER[:] = [EARLY]
    bar = threading.Barrier(2, timeout=2)

    def synced_remove(p, *a, **k):                                # both uploads reach the delete of that copy at the same moment
        if isinstance(p, str) and same(p, EARLY):
            with contextlib.suppress(threading.BrokenBarrierError):
                bar.wait()
        return real_remove(p, *a, **k)
    res, tone = {}, open(TONE, "rb").read()

    def up(k, sid):                                               # (its own test client; nothing redirected: two threads)
        try:
            r = _fl.test_client().post(f"/api/scripts/script/{sid}/upload", data={"audio": (io.BytesIO(tone), f"take{k}.wav")},
                                       content_type="multipart/form-data")
            res[k] = r.status_code
        except Exception as e:                                    # noqa: BLE001
            res[k] = f"{type(e).__name__}: {e}"
    os.remove = synced_remove
    try:
        ts = [threading.Thread(target=up, args=(k, s)) for k, s in ((1, SID), (2, SID2))]
        for t in ts:
            t.start()
        for t in ts:
            t.join(60)
    finally:
        os.remove = real_remove
    ok(res == {1: 200, 2: 200}, f"both uploads answer 200 - one was a 500 (list.remove: x not in list) ({res})")
    ok(not os.path.exists(EARLY) and not later() and not left(), f"the earlier copy is deleted once, nothing waits ({later()}, {left()})")

    print("7. whatever deleting an earlier copy raises, the upload is saved")
    ODD = os.path.join(UP, "yta_upload_odd.mp3")
    with open(ODD, "wb") as fh:
        fh.write(b"x" * 1024)
    SA._LATER[:] = [ODD]

    def odd_remove(p, *a, **k):
        if isinstance(p, str) and same(p, ODD):
            raise RuntimeError("an unexpected error of the file system")
        return real_remove(p, *a, **k)
    os.remove = odd_remove
    try:
        st, js, said = post()
    finally:
        os.remove = real_remove
    ok(st == 200 and js.get("ok"), f"the POST answers 200 and the voice-over is saved ({st} {js})", said)
    SA._LATER[:] = []
    real_remove(ODD)
finally:
    subprocess.run = _run
    os.remove = real_remove
    for h in HELD:
        with contextlib.suppress(Exception):
            h.close()
    tempfile.tempdir = None
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
