"""Security report 1, M-04 (2026-11-22 / 28): the copies of a YouTube login that the studio hands yt-dlp never pile up in the temp folder
(291 of them on the owner's PC in five weeks - a new one before nearly every yt-dlp call, none ever removed - and each one opens the
account without its password or 2FA). ONE mechanism makes, records, drops and sweeps every copy: studio/cookiecopy.py. A dry run,
fully offline: tempfile.tempdir is a test folder (never this PC's %TEMP%), the lanes are the real studio.netproxy lanes on made-up
proxies in a temp .env / .lanes folder (never dialled), the lane's login and cookies.txt are fake files, yt-dlp is a stand-in that
reads its cookie file when made and writes its cookie jar back into it when closed (as YoutubeDL.close does), and a fetch run's own
work is a stand-in that only asks studio.fetch._yt_base for its options (no YouTube, no yt-dlp).

  .venv\\Scripts\\python.exe tools\\cookie_copies_selftest.py      -> "ALL OK (N checks)" or every failed check (exit 1)

1 netproxy.with_lane_login: this thread's copy of the lane's login (yta_cookies_lane_<pid>_<start>_<thread>_<hex>.txt), recorded,
  another thread's is its own and goes when that thread ends, the same thread gets the same file refreshed; drop_all - the atexit
  hook - removes every one; a copy of a read-only login file is never read-only itself
2 studio.fetch: the run's copy of cookies.txt (cookiecopy.shared: one for the run, one per lane with several) exists during the
  run and is gone after it - after a run that stops with an error too; a lane's OWN login is never copied a second time for the
  run (netproxy.apply hands yt-dlp the thread's copy of it - with_lane_login), and that copy goes at exit, like a copy yt-dlp
  writes back after the run's drop (a YoutubeDL that closes late); two runs at once in one process: the first to end leaves the
  other's copy alone, the last one drops it
3 at exit, for real: a process that made every kind of copy and ended leaves none (atexit); a killed one (os._exit) leaves them -
  and the sweep removes them, its pid being gone; a copy another program still holds open when its process ends: no error at
  exit, and the sweep takes it once it is let go
4 cookiecopy.sweep: copies of dead pids removed (this module's names and the names the studio's code made before it, a read-only
  one too), this process's and another running process's kept, a copy older than the process that has its number now removed (the
  number was reused - a process that really runs since before the copy keeps it, whatever its age), the old fixed names removed
  after 6 h, a name that only looks like a pid's (studio.linkdl's old random names) never read as one; ONLY what the studio made
  goes: a yta_cookies_* name no studio code ever made (a by-hand copy, a look-alike), other files / a folder / a link / a junction
  (and what they point to) untouched, a temp folder that is a junction never swept through, no file opened, a copy held open
  (Windows) skipped without an error and removed by the next sweep, a missing folder -> nothing, never an error; a number that
  now belongs to a process this PC may not ask about (no start time to compare): its copy goes once it is older than the PC's
  last start, or was not written for 24 h - a younger one stays; a copy this process holds right now is never its own sweep's;
  a name with its maker's start (this module's): kept only while the process with that number started then - a copy whose
  number a new process took 5 s / 115 s after its maker started goes (the copy's date kept those), this process's own name and
  that of a process that runs with its own start stay whatever their date, a real child maker's copies stay while it runs and go
  once it is killed; names without the start keep the date's rule
5 wired in: app/server.py starts the sweep in a background thread at the studio's start (and every hour while it runs);
  `python -m studio.preflight` runs it before its checks; no other module (nor tool) keeps a mechanism of its own
6 the mechanism: copy() gives every call its own name (200 copies from 4 threads: no two alike, the maker's pid, start and thread
  in each); a file or a link someone put at a copy's name first is never written into, nor removed by drop(); no file -> None;
  drop() removes only what it made (the member's cookies.txt and a stranger's yta_cookies_* file stay); held() keeps the copy
  until the YoutubeDL in its block has written its jar back, then removes it (an error in the block too); mine() = one per thread,
  refreshed, gone when the thread ends (8 threads at once: 8 names); shared() = one per key until drop_tag(), then a fresh one
  (a dropped one leaves no record - 20 in a row: none kept -, its late write-back goes with the next retry or drop_all);
  guarded() hands yt-dlp a copy in place of whatever cookie file its options
  name that is no copy yet (no caller has to say whose it is; one of this module's own copies passes as it is); a copy Windows
  keeps open: drop() says so, no error, exit removes it later - and in a studio that stays open the next sweep (hourly) or the
  next copy (at most once a minute) does, like a dropped copy that a YoutubeDL which closed late wrote back (never a link put at
  such a name); a login the member removes: its long-session copies go at the holder's next call, an idle thread's with the next
  sweep, a proxy lane's at once when its login is taken off, deleted with its proxy or parked; a copy that goes while its
  YoutubeDL is still open (a login taken off mid-download): what that YoutubeDL writes back on closing goes with the maker's own
  drop right after (held()), a thread's copy at its next call (a replaced login's, a login taken off's) - no retry, no sweep
7 every call site, run for real with a fake yt-dlp (no network): scripter.fetch (three YoutubeDLs on one copy; a video YouTube
  refuses) and _ydl_base (per thread), shorts._ydl_cookies + the Niche Finder's _cookiefile (a long session: one copy per thread
  until it ends), hookdoc.clips, voices' session, headcast.ref, the rushes download (one lane; two lanes at once, one with its own
  login; one lane whose every film is refused), linkdl (cookies.txt and a lane's own login), reapchannel's fetch session (and its
  Safari retry; a cookies.txt it cannot read: no login, no error), the GTA 6 pack (the member's cookies.txt, a lane's own login,
  none), netproxy's lane test, tools/fetch_sections.py, studio.fetch's own search (the run's shared copy, gone at the run's
  end) and the other long-session readers (shorts.search, Shorts reverse's read, the GTA 6 official-uploads check): yt-dlp gets
  a copy cookiecopy made - never the member's cookies.txt nor a lane's login file -, every copy is still there when its YoutubeDL
  writes its jar back, no yta_cookies_* file is left, the member's files are never written; and no copy is made that no
  YoutubeDL uses: on a lane with its own login only the thread's copy of THAT login (never a second one from fetch / rushes /
  hookdoc), a copy per clip in hookdoc (gone before the clip's transcription), none for the Niche Finder's shared requests
  session (it only reads cookies.txt), none left by studio.ytdeps' signed-out test lookup; on a PC whose FIRST saved proxy has
  its own login (an AdsPower download account) the readers - scripter, studio.shorts' helper and the Niche Finder's (a channel's
  list; a search: no login and no copy at all; the comment miner; Clone this style's reference download), shorts.source (a
  YouTube link; a TikTok link keeps its copy of cookies.txt), the voice session, the Video Reaper's session,
  tools/fetch_sections.py, shorts.search / Shorts reverse / the GTA 6 check - carry THAT login and copy no cookies.txt, while on
  a lane without a login of its own (the first proxy has one) the copy of cookies.txt is made on that lane and carried; a login
  taken off mid-download: linkdl._drop, voices._yt_close and reapchannel._close remove what the YoutubeDL wrote back at once
8 What's new: ONE Fix entry (2026-11-28-cookie-copies) inside the Fix block, in plain words"""
import ast, builtins, contextlib, io, json, os, re, runpy, shutil, stat, subprocess, sys, tempfile, threading, time, traceback, types
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cookie_copies_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ.update(YTA_SOURCING_QUEUE="0", YTA_NO_YT_LOCK="1", YTA_TEAM_HOME=os.path.join(TMP, "team"), NO_PROXY="", no_proxy="",
                  YTA_SCRIPT_LAB=os.path.join(TMP, "script_lab"))
TEMP = os.path.join(TMP, "tmp")
os.makedirs(TEMP)
tempfile.tempdir = TEMP                                         # every copy lands here: never this PC's own temp folder
N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if cond:
        print(f"  ok    {what}", flush=True)
    else:
        BAD.append(what)
        print(f"  FAIL  {what}", flush=True)


def chk(what, fn):
    """ok() on fn() - an error is a FAIL with its message (code without the fix fails the check, never crashes the test)"""
    try:
        cond, why = bool(fn()), ""
    except Exception as e:                                       # noqa: BLE001 - a selftest reports every error as a FAIL
        cond, why = False, f"  ({e.__class__.__name__}: {str(e)[:160]})"
    ok(cond, what + why)


from studio import cookiecopy as CC, netproxy, fetch            # noqa: E402

ENV, LANES = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes")
netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.HANDOVER_S = ENV, LANES, 0
netproxy.relay = lambda up: "RELAY<lane>"                        # the options only name the lane: no local relay is started
fetch.COOKIES_TXT = CK = os.path.join(TMP, "cookies.txt")
FAKE = "# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tSID\t{}\n"
PW = "fakeCopiesPassw0rd"
os.makedirs(LANES)
open(CK, "w", encoding="utf-8").write(FAKE.format("fake-home-login"))
SPARE = os.path.join(LANES, "cookies_Lspare.txt")
open(SPARE, "w", encoding="utf-8").write(FAKE.format("fake-spare-login"))
open(ENV, "w", encoding="utf-8").write(f"YTA_PROXY=http://alice:{PW}@127.0.0.1:9311   # login:Lspare\n"
                                        f"YTA_PROXIES=http://bob:{PW}@127.0.0.1:9312\n")
LS = netproxy.lanes()
PID, TID = os.getpid(), threading.get_ident()
HOME0 = open(CK, "rb").read()


def stamp(t):
    """a process's start as a copy's name carries it (ms since 1970, base 36) - "" when this PC does not say (macOS)"""
    if not t:
        return ""
    n, s = int(round(t * 1000)), ""
    while True:
        n, r = divmod(n, 36)
        s = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + s
        if not n:
            return s


ST = stamp(CC._started(PID))                                     # this process's start, as its copies' names carry it
ME = f"{PID}_{ST}" if ST else f"{PID}"                           # this process's part of its copies' names: its pid and start
SP = r"[0-9a-z]{1,13}_" if ST else ""                            # another process's start in a name (this PC says when one started)
JUNCTIONS = []                                                   # (Windows) the test's junctions: unlinked with cmd /c rmdir at the end


def names(kind=""):
    """the yta_cookies_<kind>* names in the test temp folder"""
    return sorted(n for n in os.listdir(TEMP) if n.startswith("yta_cookies_" + kind))


def recorded():
    return dict(getattr(CC, "_COPIES", None) or {})


def read(p):
    return open(p, encoding="utf-8").read()


def clean():
    """between two parts: every copy out of the test temp folder by hand (whatever the code under test did), its records too"""
    for n in names():
        p = os.path.join(TEMP, n)
        with contextlib.suppress(OSError):
            os.chmod(p, stat.S_IREAD | stat.S_IWRITE)            # (a read-only one: Windows deletes it only once writable)
        with contextlib.suppress(OSError):
            os.remove(p)
    with contextlib.suppress(Exception):
        CC._COPIES.clear()


def junction(link, target):
    """(Windows) a junction link -> target (no right needed, unlike a symbolic link) -> True; False where none can be made"""
    try:
        import _winapi
        _winapi.CreateJunction(target, link)
    except (ImportError, AttributeError, OSError):
        return False
    JUNCTIONS.append(link)
    return True


def unlink_junction(link):
    """a junction goes with cmd /c rmdir (the link only - never what it points to)"""
    if os.path.lexists(link):
        subprocess.run(["cmd", "/c", "rmdir", link], capture_output=True, timeout=60)
    return not os.path.lexists(link)


@contextlib.contextmanager
def busy(path):
    """another program holds this copy open for a moment (an antivirus scan, the search indexer): Windows then refuses to remove
    it - a real open handle there; on macOS / Linux (which remove an open file) a removal that fails the same way is acted out"""
    if os.name == "nt":
        with open(path, "rb"):
            yield
        return
    real_rm = CC._rm

    def rm(p):
        if p == path:
            raise PermissionError(13, "held open by another program (test)")
        real_rm(p)
    CC._rm = rm
    try:
        yield
    finally:
        CC._rm = real_rm


class FakeYDL:
    """yt-dlp's cookie handling, acted out: it reads its cookie file when made and writes its cookie jar back into it when closed
    (YoutubeDL.close -> save_cookies) - re-creating the file when it was removed meanwhile, as yt-dlp does"""
    log = []                                                     # (cookie file, was it still there when the jar was written back)

    def __init__(self, params):
        self.ck = params.get("cookiefile")
        self.jar = read(self.ck) if self.ck and os.path.exists(self.ck) else ""

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
        return False

    def close(self):
        if self.ck:
            FakeYDL.log.append((self.ck, os.path.exists(self.ck)))
            with open(self.ck, "w", encoding="utf-8") as fh:
                fh.write(self.jar + "# written back on close\n")


ok(len(LS) == 2 and LS[0]["cookies"].endswith("cookies_Lspare.txt") and not LS[1]["cookies"],
   "the fake lanes: proxy 1 with its own (fake) YouTube login, proxy 2 without")

# ---------------------------------------------------------------- 1. with_lane_login
print("1. netproxy.with_lane_login: this thread's copy, recorded, its own per thread, gone with the thread / at exit")
o = netproxy.with_lane_login({"cookiefile": CK, "cookiesfrombrowser": ("chrome",)})   # outside a lane: the first proxy's lane
lane_copy = o.get("cookiefile") or ""
ok(os.path.dirname(lane_copy) == TEMP and re.fullmatch(rf"yta_cookies_lane_{ME}_{TID}_[0-9a-f]{{8}}\.txt", os.path.basename(lane_copy))
   and os.path.isfile(lane_copy) and "fake-spare-login" in read(lane_copy) and "cookiesfrombrowser" not in o,
   "the lane's own login as a copy in the temp folder (yta_cookies_lane_<pid>_<start>_<thread>_<hex>.txt), cookies.txt left out")
chk("...recorded by studio.cookiecopy as this thread's copy of the lane's login file",
    lambda: recorded()[lane_copy]["kind"] == "thread" and CC.source(lane_copy) == os.path.abspath(SPARE))
other = []
th = threading.Thread(target=lambda: other.append((threading.get_ident(), netproxy.with_lane_login({})["cookiefile"],
                                                   os.path.isfile(netproxy.with_lane_login({})["cookiefile"]))))
th.start(); th.join()
ok(bool(other) and other[0][1] != lane_copy and os.path.basename(other[0][1]).startswith(f"yta_cookies_lane_{ME}_{other[0][0]}_")
   and other[0][2], "another thread: a copy of its own (two calls at once never share or swap a login)")
ok(bool(other) and not os.path.exists(other[0][1]) and other[0][1] not in recorded(),
   "...gone as soon as that thread ended (its YoutubeDLs were closed in its own with-blocks)")
open(SPARE, "a", encoding="utf-8").write(".youtube.com\tTRUE\t/\tTRUE\t0\tFRESH\tfresh-export\n")
again = netproxy.with_lane_login({})["cookiefile"]
ok(again == lane_copy and "fresh-export" in read(lane_copy) and len(names("lane_")) == 1,
   "the same thread again: the same file, refreshed from the lane's login (a fresh export is used at once) - no new one per call")
chk("drop_all() (what the atexit hook runs) removes every copy", lambda: (CC.drop_all(), not names("lane_"))[1])
os.chmod(SPARE, stat.S_IREAD)                                    # a read-only login file (an export the member locked)
try:
    ro = netproxy.with_lane_login({})["cookiefile"]
    ok(ro != lane_copy and os.access(ro, os.W_OK), "a copy of a read-only login file is never read-only itself (a new name after the drop)")
    chk("...and drop_all removes it", lambda: (CC.drop_all(), not os.path.exists(ro))[1])
finally:
    os.chmod(SPARE, stat.S_IREAD | stat.S_IWRITE)
clean()
with netproxy.using(LS[1]):
    ok(netproxy.with_lane_login({"cookiefile": CK}) == {"cookiefile": CK} and not names(),
       "control: a lane without its own login - nothing copied (cookies.txt stays the caller's)")

# ---------------------------------------------------------------- 2. a fetch run
print("2. studio.fetch: the run's copies exist while it goes on and are gone after it")
SEEN, CFG = {}, {}
A_IN, B_IN, A_OUT = threading.Event(), threading.Event(), threading.Event()


def fetch_copies():
    """{name: the login file it copies} of studio.fetch's copies on the disk now (cookiecopy's records)"""
    return {os.path.basename(p): r["src"] for p, r in recorded().items() if r["tag"] == "fetch" and os.path.exists(p)}


def fake_once(slug, redo=None, retry=False):
    """the run's own work, a stand-in: its YouTube options on lane 1 (its own login) and on lane 2 (cookies.txt) - the copies
    noted while the run goes on"""
    with netproxy.using(LS[0]):
        o1 = fetch._yt_base()
    with netproxy.using(LS[1]):
        o2 = fetch._yt_base()
    SEEN[slug] = {"files": names(), "fetch": fetch_copies(), "o1": o1.get("cookiefile") or "", "o2": o2.get("cookiefile") or "",
                  "src1": CC.source(o1.get("cookiefile") or ""),
                  "there": all(os.path.isfile(p) for p in (o1.get("cookiefile"), o2.get("cookiefile")) if p)}
    if slug == "cc-a":                                           # two runs at once: A waits until B runs, B until A has ended
        A_IN.set(); B_IN.wait(20)
    elif slug == "cc-b":
        B_IN.set(); A_OUT.wait(20)
    if CFG.get("fail"):
        raise fetch.NoLane("test: the run stops (NoLane: raised at once, no internet check)")
    return "done"


_saved = (fetch._fetch_once, fetch.subject_films, fetch._net_ok)
fetch._fetch_once, fetch.subject_films, fetch._net_ok = fake_once, (lambda slug: None), (lambda: True)
cwd0 = os.getcwd()
os.chdir(TMP)                                                    # the run's lock and journal: projects/<slug>/ in the test folder
try:
    with contextlib.redirect_stdout(io.StringIO()):
        out = fetch.fetch("cc-one", redo=[1])
    s = SEEN.get("cc-one") or {}
    fc = s.get("fetch") or {}
    ONE = os.path.basename(s.get("o2", "")) or "?"
    FLANE = os.path.basename(s.get("o1", "")) or "?"
    ok(out == "done" and fc == {ONE: os.path.abspath(CK)} and s.get("there")
       and bool(re.fullmatch(rf"yta_cookies_fetch_{ME}_0_[0-9a-f]{{8}}\.txt", ONE)),
       f"during the run: the run's copy of cookies.txt ({ONE}) is there and used on the lane without a login of its own")
    ok(bool(re.fullmatch(rf"yta_cookies_lane_{ME}_\d+_[0-9a-f]{{8}}\.txt", FLANE)) and s.get("src1") == os.path.abspath(SPARE)
       and s.get("files") == sorted([ONE, FLANE]),
       f"...the lane with its OWN login gets this thread's copy of that login ({FLANE}: netproxy.apply) - never a second copy of "
       f"it made for the run that apply replaced at once and nobody used ({s.get('files')})")
    ok(not names("fetch_"), f"after the run: the run's copy is gone ({names('fetch_')})")
    lanec = [n for n in s.get("files", []) if n.startswith(f"yta_cookies_lane_{PID}_")]
    ok(bool(lanec) and all(n in names("lane_") for n in lanec),
       "with_lane_login's copy made in the run (apply on the lane with its own login) stays while its thread lives...")
    chk("...recorded, and removed by the atexit hook's drop", lambda: all(recorded().get(os.path.join(TEMP, n), {}).get("kind") == "thread"
                                                                        for n in lanec) and (CC.drop_all(), not names())[1])
    late = os.path.join(TEMP, ONE)
    with open(late, "w", encoding="utf-8") as fh:                # a YoutubeDL still open somewhere closes after the run's drop:
        fh.write(FAKE.format("written back late"))              # yt-dlp writes its cookie jar back to that path
    chk("a copy yt-dlp writes back after the run's drop (a YoutubeDL that closes late) still goes at exit - this process noted its "
        "name when it dropped it", lambda: (CC.drop_all(), not os.path.exists(late))[1])
    clean()
    CFG["fail"] = True
    err = None
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            fetch.fetch("cc-err", redo=[1])
        except fetch.NoLane as e:
            err = e
    CFG.clear()
    s = SEEN.get("cc-err") or {}
    ok(err is not None and any(n.startswith(f"yta_cookies_fetch_{ME}_0_") for n in s.get("files", [])) and not names("fetch_"),
       "a run that stops with an error: its copies existed during it and are gone after it too")
    clean()
    # the unlock fix list's SMALL-1: the community round's end (communitylib.round_done, guarded by suppress(Exception) only)
    # raising a KeyboardInterrupt - a 2nd Ctrl+C while it drains its reports - still ends the journal and drops the copies; the
    # control: a RuntimeError there (suppressed) ends the run the same way
    from studio import communitylib as cl_mod
    keep_rd, keep_cd, cd_calls = cl_mod.round_done, fetch._copies_done, []

    def counted_done():
        cd_calls.append(1)
        keep_cd()
    for kind_, slug_ in ((RuntimeError, "cc-rd-err"), (KeyboardInterrupt, "cc-rd-int")):
        def stop_rd(slug, say=None, kind_=kind_):
            raise kind_("test: the community round's end stops")
        cd_calls.clear()
        got_ = None
        cl_mod.round_done, fetch._copies_done = stop_rd, counted_done
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                got_ = fetch.fetch(slug_, redo=[1])
        except (KeyboardInterrupt, Exception) as e:              # noqa: BLE001 - the KeyboardInterrupt is the case itself
            got_ = e
        finally:
            cl_mod.round_done, fetch._copies_done = keep_rd, keep_cd
        end_ = {}
        with contextlib.suppress(OSError, ValueError):
            with open(os.path.join(TMP, "projects", slug_, fetch.RUN_FILE), encoding="utf-8") as fh:
                end_ = json.load(fh)
        runs_, left_ = fetch._RUNS["n"], names("fetch_")
        fetch._RUNS["n"] = 0                                     # (code without the fix leaves 1: the checks below start clean)
        clean()
        ok((got_ == "done" if kind_ is RuntimeError else isinstance(got_, KeyboardInterrupt)) and bool(end_.get("ended"))
           and cd_calls == [1] and runs_ == 0 and not left_,
           f"round_done raising {kind_.__name__}: the run still ends its journal (fetch_run.json 'ended'), drops its login copies "
           f"once and counts itself out ({type(got_).__name__}, ended {bool(end_.get('ended'))}, {len(cd_calls)} drop(s), "
           f"{runs_} run(s) left, {left_})")
    res = {}

    def run(slug):
        try:
            res[slug] = fetch.fetch(slug, redo=[1])
        except BaseException as e:                               # noqa: BLE001
            res[slug] = e
    ta, tb = threading.Thread(target=run, args=("cc-a",)), threading.Thread(target=run, args=("cc-b",))
    with contextlib.redirect_stdout(io.StringIO()):              # (once, here: sys.stdout is one for every thread)
        ta.start()
        A_IN.wait(20)
        tb.start()
        ta.join(30)
        mid = names("fetch_")
        A_OUT.set()
        tb.join(30)
    sa, sb = SEEN.get("cc-a") or {}, SEEN.get("cc-b") or {}
    ok(res.get("cc-a") == "done" and res.get("cc-b") == "done" and len(mid) == 1 and set(mid) == set(sb.get("fetch") or {})
       and sa.get("fetch") == sb.get("fetch"),
       f"two runs at once in one process: ONE copy of cookies.txt for both, and the first to end leaves the copy the other "
       f"still uses ({mid})")
    ok(not names("fetch_"), "...the last one to end drops it")
    ok(not names("lane_"), "...and the lane copies of the two run threads went when those threads ended")
    clean()
    fetch._RUNS["n"] = 1                                         # inside a run: its several-lane part ends (fetch._lm_off)
    with netproxy.using(LS[1]):
        p1 = fetch._yt_base().get("cookiefile")
    fetch._lm_off()
    ok(p1 and not os.path.exists(p1), "the several-lane part of a run ends alone (_lm_off): the run's copies go - through cookiecopy")
    with netproxy.using(LS[1]):
        p2 = fetch._yt_base().get("cookiefile")
    fetch._RUNS["n"] = 2                                         # another run of this process goes on
    fetch._lm_off()
    ok(p2 and p2 != p1 and os.path.exists(p2), "...while another run of this process goes on: kept for it (the last run's end drops them)")
    fetch._RUNS["n"] = 1
    fetch._copies_done()
    ok(not names("fetch_") and fetch._RUNS["n"] == 0, "...and the last run's end drops them")
    clean()
finally:
    fetch._fetch_once, fetch.subject_films, fetch._net_ok = _saved
    fetch._RUNS["n"] = 0
    os.chdir(cwd0)

# ---------------------------------------------------------------- 3. at exit, for real
print("3. at exit: a process that ended leaves no copy; a killed one's copies go with the sweep; one held open: no error")
CHILD = os.path.join(TMP, "child_run.py")
with open(CHILD, "w", encoding="utf-8") as f:
    f.write("import os, sys, tempfile\n"
            "ROOT, TEMP, ENV, LANES, CK, MODE = sys.argv[1:7]\n"
            "sys.path.insert(0, ROOT)\n"
            "tempfile.tempdir = TEMP\n"
            "from studio import cookiecopy, netproxy, fetch\n"
            "netproxy.ENV_FILE, netproxy.LANE_DIR = ENV, LANES\n"
            "netproxy.relay = lambda up: 'RELAY<lane>'\n"
            "fetch.COOKIES_TXT = CK\n"
            "l1, l2 = netproxy.lanes()[:2]\n"
            "netproxy.with_lane_login({})                      # outside a lane: the first proxy's own login (this thread's copy)\n"
            "with netproxy.using(l1):\n"
            "    fetch._yt_base()                              # fetch on the lane with its own login (that thread copy, no 2nd one)\n"
            "with netproxy.using(l2):\n"
            "    fetch._yt_base()                              # fetch on a lane without one: the copy of cookies.txt\n"
            "cookiecopy.copy(CK, 'kept')                       # a copy for one use its maker never dropped\n"
            "me = str(os.getpid())\n"
            "print(me)\n"
            "print('\\n'.join(sorted(n for n in os.listdir(TEMP) if n.startswith('yta_cookies_') and ('_' + me + '_') in n)), flush=True)\n"
            "if MODE == 'kill':\n"
            "    os._exit(0)                                   # killed: no atexit hook runs\n")


def child(mode):
    r = subprocess.run([sys.executable, CHILD, ROOT, TEMP, ENV, LANES, CK, mode], capture_output=True, text=True, timeout=600,
                       cwd=TMP, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    lines = [x.strip() for x in (r.stdout or "").splitlines() if x.strip()]
    pid = lines[0] if lines and lines[0].isdigit() else ""
    return r.returncode, pid, lines[1:], (r.stderr or "")[-400:]


def of(pid):
    return [n for n in names() if pid and f"_{pid}_" in n]


rc, cpid, made, err = child("exit")
kinds = (len([n for n in made if n.startswith(f"yta_cookies_lane_{cpid}_")]) == 1,
         len([n for n in made if re.match(rf"yta_cookies_fetch_{cpid}_{SP}0_", n)]) == 1,
         any(n.startswith(f"yta_cookies_kept_{cpid}_") for n in made))
ok(rc == 0 and cpid and all(kinds) and len(made) == 3,
   f"a child process made every kind of copy (its thread's copy of the lane's login, a fetch run's, one never dropped) {kinds}"
   + (f" (rc {rc}: {err})" if rc else ""))
ok(cpid and not of(cpid), f"...it ended: none of them is left - the atexit hook removed them ({of(cpid)})")
rc, kpid, made_k, err = child("kill")
left = of(kpid)
ok(rc == 0 and kpid and len(left) == len(made_k) == 3, f"a killed child (os._exit: no atexit) leaves its copies ({len(left)})"
   + (f" (rc {rc}: {err})" if rc else ""))
gone = []
chk("...the sweep removes them: their process is gone", lambda: (gone.extend(CC.sweep()), not of(kpid) and set(left) <= set(gone))[1])
ok(cpid != kpid and made and made_k and set(made).isdisjoint(made_k) and all(f"_{cpid}_" in n for n in made)
   and all(f"_{kpid}_" in n for n in made_k) and not [n for n in made + made_k if f"_{PID}_" in n],
   "two processes making the same kinds of copies: names of their own, each naming its maker's pid (never this process's)")
HOLD = os.path.join(TMP, "child_hold.py")
with open(HOLD, "w", encoding="utf-8") as f:
    f.write("import os, sys, tempfile\n"
            "ROOT, TEMP, CK = sys.argv[1:4]\n"
            "sys.path.insert(0, ROOT)\n"
            "tempfile.tempdir = TEMP\n"
            "from studio import cookiecopy\n"
            "cookiecopy.EXIT_GAP_S = 0.05\n"
            "p = cookiecopy.copy(CK, 'held')\n"
            "print(os.getpid()); print(p, flush=True)\n"
            "sys.stdin.readline()                              # the parent holds the copy open now: this process ends normally\n")
hp = subprocess.Popen([sys.executable, HOLD, ROOT, TEMP, CK], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                      text=True, cwd=TMP, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
hpid, hpath = (hp.stdout.readline().strip(), hp.stdout.readline().strip())
fh = open(hpath, "rb") if hpath and os.path.exists(hpath) else None
try:
    hp.stdin.write("\n"); hp.stdin.flush()
    herr = hp.communicate(timeout=300)[1] or ""
    still = os.path.exists(hpath)
finally:
    if fh:
        fh.close()
ok(fh is not None and hp.returncode == 0 and "Traceback" not in herr and (still if os.name == "nt" else not still),
   "a copy another program still holds open when its process ends: no error at exit (tried a few times, then left)"
   + (f" (rc {hp.returncode}: {herr[-300:]})" if hp.returncode or "Traceback" in herr else ""))
chk("...and the sweep takes it once it is let go (its process is gone)",
    lambda: (not os.path.exists(hpath)) or (os.path.basename(hpath) in CC.sweep() and not os.path.exists(hpath)))

# ---------------------------------------------------------------- 4. the sweep
print("4. cookiecopy.sweep: what goes, what stays")
clean()
SLEEPER = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)"], cwd=TMP)   # another process that runs
DEAD = kpid if kpid and not CC._alive(kpid) else "4000000000"    # the killed child's number (no process has it now)
H, NOW, LIVE = 3600, time.time(), SLEEPER.pid
S_LIVE = CC._started(LIVE)                                       # when that process started (None: this PC does not say - macOS)


def put(name, age_s=0.0, folder=False, ro=False):
    p = os.path.join(TEMP, name)
    if folder:
        os.makedirs(p)
    else:
        with open(p, "w", encoding="utf-8") as fh_:
            fh_.write(FAKE.format("fake-" + name))
    os.utime(p, (NOW - age_s, NOW - age_s))
    if ro:
        os.chmod(p, stat.S_IREAD)                                # read-only (a copy of a read-only cookies.txt, made before)
    return name


GOES = [put(f"yta_cookies_lane_{DEAD}_4242_cookies_Lspare.txt", 60), put(f"yta_cookies_fetch_{DEAD}.txt", 60),
        put(f"yta_cookies_fetch_{DEAD}_readonly.txt", 60, ro=True),
        put(f"yta_cookies_fetch_{DEAD}_direct.txt", 8 * H), put(f"yta_cookies_fetch_{DEAD}_cookies_Lspare.txt", 30),
        put(f"yta_cookies_shorts_{DEAD}_77_0a1b2c3d.txt", 30), put(f"yta_cookies_fetch_{DEAD}_0_9f86d081.txt", 30),
        put(f"yta_cookies_rushes_{DEAD}_12_deadbeef.txt", 30, ro=True),
        put(f"yta_cookies_rushes_{LIVE}_6_0b1c2d3e.txt", 1 * H), put(f"yta_cookies_fetch_{LIVE}_old.txt", 7 * H),
        put(f"yta_cookies_test_{DEAD}.txt", 60), put(f"yta_cookies_test_{DEAD}_1_ab12cd.txt", 7 * H),
        put(f"yta_cookies_copy_direct_{DEAD}.txt", 60), put(f"yta_cookies_copy_px-0a1b2c3d4e5f_{DEAD}.txt", 30, ro=True),
        put("yta_cookies_copy.txt", 7 * H), put("yta_cookies_ref.txt", 7 * H), put("yta_cookies_train.txt", 30 * 24 * H),
        put("yta_cookies_linkdl_old_5x9q.txt", 7 * H), put("yta_ck_sec.txt", 7 * H),
        put("yta_cookies_fetch_99999999999999999999.txt", 60), put("yta_cookies_linkdl_99999999999999999999_1_0a1b2c3d.txt", 60),
        put(f"yta_cookies_shorts_{DEAD}_{stamp(NOW - 60)}_77_0a1b2c3e.txt", 30),           # (a name with its maker's start too)
        put(f"yta_cookies_fetch_{DEAD}_{stamp(NOW - 60)}_0_9f86d082.txt", 30)]
# review 3: a crashed run's copy whose number a NEW process took seconds later - Windows hands a freed number on within seconds.
# The copy's date kept it (written within START_SLACK_S before that process started) for as long as that process lived; the
# maker's start in the name tells them apart: these makers started (and wrote) 5 s / 115 s before the process that has the
# number now
REUSED = [put(f"yta_cookies_shorts_{LIVE}_{stamp(S_LIVE - lag)}_1_{lag:08x}.txt", NOW - (S_LIVE - lag)) for lag in (5, 115)] \
    if S_LIVE else []
GOES += REUSED
STAYS = [put(f"yta_cookies_lane_{PID}_4242_cookies_Lspare.txt"), put(f"yta_cookies_fetch_{PID}.txt"),
         put(f"yta_cookies_scripter_{PID}_9_0a1b2c3d.txt"), put(f"yta_cookies_fetch_{LIVE}_none.txt"),
         put(f"yta_cookies_rushes_{LIVE}_5_0a1b2c3d.txt"), put(f"yta_cookies_copy_direct_{LIVE}.txt"),
         put("yta_cookies_linkdl_k3j4h5x9.txt", 60), put("yta_cookies_linkdl_3_abcdef.txt", 60),
         put(f"yta_cookies_scripter_{ME}_9_0a1b2c4d.txt")]                 # (this process's pid and start)
LIVE_OWN = [put(f"yta_cookies_shorts_{LIVE}_{stamp(S_LIVE)}_2_0a1b2c3f.txt", 7 * H)] if S_LIVE else []   # (its own start)
STAYS += LIVE_OWN
UNTOUCHED = [put("cookies.txt", 7 * H), put("my_yta_cookies_copy.txt", 7 * H), put("yta_cookie_copy.txt", 7 * H),
             put("yta_ck_sec.txt.bak", 7 * H), put("yta_cookies_copy.txt.bak", 7 * H), put("yta_cookies_folder", 7 * H, folder=True),
             put(f"yta_cookies_fetch_{DEAD}_folder", 7 * H, folder=True),          # (a folder named like a dead pid's copy)
             put("yta_cookies_headcast.txt", 7 * H), put("yta_cookies_copy_lore.txt", 7 * H),   # names no studio code ever made
             put("yta_cookies_backup.txt", 30 * 24 * H), put(f"yta_cookies_copy_Lbob_{DEAD}.txt", 7 * H),   # (a by-hand copy, an
             put("yta_cookies_linkdl_toolongname.txt", 7 * H), put("yta_cookies_fetch_x.txt", 7 * H),       #  old look-alike ...):
             put(f"yta_cookies_Shorts_{DEAD}_1_0a1b2c3d.txt", 7 * H)]                                     #  never the sweep's
OUTSIDE = os.path.join(TMP, "not_in_temp.txt")
open(OUTSIDE, "w", encoding="utf-8").write("a file the sweep must never reach")
OUT_DIR = os.path.join(TMP, "not_in_temp_dir")
os.makedirs(OUT_DIR)
open(os.path.join(OUT_DIR, "inside.txt"), "w", encoding="utf-8").write("a file the sweep must never reach")
LINK = os.path.join(TEMP, f"yta_cookies_lane_{DEAD}_link.txt")
try:
    os.symlink(OUTSIDE, LINK)                                    # (Windows: only with the right to make links - else skipped)
except (OSError, NotImplementedError, AttributeError):
    LINK = None
JUNC = os.path.join(TEMP, f"yta_cookies_fetch_{DEAD}_junction.txt")
if not junction(JUNC, OUT_DIR):                                  # (a junction named like a dead pid's copy: Windows only)
    JUNC = None
opened = []
_open, _ioopen, _osopen = builtins.open, io.open, os.open


def watch(fn):
    def w(p, *a, **k):
        if os.path.abspath(str(p)).startswith(TEMP):
            opened.append(os.path.basename(str(p)))
        return fn(p, *a, **k)
    return w


got = None
builtins.open, io.open, os.open = watch(_open), watch(_ioopen), watch(_osopen)
try:
    got = CC.sweep()
except Exception as e:                                           # noqa: BLE001
    got = e
finally:
    builtins.open, io.open, os.open = _open, _ioopen, _osopen
ok(isinstance(got, list) and sorted(got) == sorted(GOES), "it returns the names it removed: "
   + (f"{len(got)} as expected" if isinstance(got, list) and sorted(got) == sorted(GOES) else f"{got!r}"))
ok(not [n for n in GOES if os.path.exists(os.path.join(TEMP, n))],
   "removed: a dead pid's copies - this module's names (yta_cookies_<tag>_<pid>_<start>_<thread>_<hex>.txt and its earlier ones "
   "without the start, a read-only one too) and the names the studio's code made before it with the maker's pid (security-1's "
   "lane / fetch copies, the lane test's, rushes' locked-lane copy - a 30-second-old one too) - and the older fixed names once "
   "older than 6 h (yta_cookies_copy / ref / train, studio.linkdl's mkstemp name, tools/fetch_sections.py's yta_ck_sec.txt)")
ok(not [n for n in GOES if f"_{LIVE}_" in n and n not in REUSED and os.path.exists(os.path.join(TEMP, n))],
   "removed: a name without its maker's start, written before the process that has its number now started (1 h / 7 h before "
   "it: the number was reused, its maker is gone)")
if S_LIVE:
    ok(len(REUSED) == 2 and not [n for n in REUSED if os.path.exists(os.path.join(TEMP, n))],
       "removed: a copy whose name carries its maker's start while its number belongs to a process that started 5 s / 115 s "
       "after that maker (Windows hands a crashed run's number on within seconds: the copy's date kept these while it lived)")
    ok(all(os.path.exists(os.path.join(TEMP, n)) for n in LIVE_OWN),
       "kept: a copy whose name carries the start of the process that has its number now - a running maker, whatever its date (7 h)")
else:
    print("  (this PC does not say when a process started - macOS: the names carry no start, the copy's date decides)")
ok(all(os.path.exists(os.path.join(TEMP, n)) for n in STAYS),
   "kept: this process's copies (a name with its pid and start too) and another running process's (an older version's rushes "
   "copy too), studio.linkdl's old random names while young - one that only looks like a pid's too")
for n in LIVE_OWN:                                               # (the checks below act out other start times for that number)
    os.remove(os.path.join(TEMP, n))
    STAYS.remove(n)
ok(all(os.path.exists(os.path.join(TEMP, n)) for n in UNTOUCHED),
   "untouched, whatever their age: cookies.txt, every name no studio code ever made (an old yta_cookies_headcast / copy_lore / "
   "backup.txt, a lane id no studio ever had, look-alikes of the fixed names), a folder named like a dead pid's copy")
if LINK:
    ok(os.path.lexists(LINK) and os.path.exists(OUTSIDE), "untouched: a link named like a dead pid's copy, and the file it points to")
if JUNC:
    ok(os.path.lexists(JUNC) and os.path.exists(os.path.join(OUT_DIR, "inside.txt")),
       "untouched: a junction named like a dead pid's copy, and the folder it points to (never swept through)")
ok(not opened, f"names and dates only: no file opened ({opened})")
real_started = CC._started
LONG = put(f"yta_cookies_shorts_{LIVE}_3_0c1d2e3f.txt", 7 * H)
CC._started = lambda pid: (NOW - 8 * H) if str(pid) == str(LIVE) else real_started(pid)    # that process runs for 8 h already
try:
    kept_long = CC.sweep() == [] and os.path.exists(os.path.join(TEMP, LONG))
finally:
    CC._started = real_started
ok(kept_long, "a process that runs since before its copy was written keeps it, whatever its age (7 h): a live maker wins over age")
chk("...the same copy once the number belongs to a process that started after it: gone",
    lambda: CC.sweep() == [LONG] and not os.path.exists(os.path.join(TEMP, LONG)))
# a number that now belongs to a process this PC will not let us ask about (another account's, a service - on macOS: every
# process): no start time to compare. A crash followed by a restart often hands a dead run's number to one of those, and its
# login copy then stayed until that process ended
real_boot = getattr(CC, "_boot", lambda: None)                   # (code without the fix: its checks fail, the test goes on)
B_OLD, B_LANE = put(f"yta_cookies_shorts_{LIVE}_3_0c1d2e3f.txt", 3 * H), put(f"yta_cookies_lane_{LIVE}_4242_cookies_Lspare.txt", 3 * H)
B_NEW = put(f"yta_cookies_fetch_{LIVE}_0_1c2d3e4f.txt", 1 * H)
B_OLDS = put(f"yta_cookies_shorts_{LIVE}_{stamp(NOW - 3 * H)}_3_0c1d2e40.txt", 3 * H)      # (names with their maker's start: no
B_NEWS = put(f"yta_cookies_fetch_{LIVE}_{stamp(NOW - 1 * H)}_0_1c2d3e50.txt", 1 * H)       #  start of that process to compare)
CC._started, CC._boot = (lambda pid: None), (lambda: NOW - 2 * H)        # (no process says when it started; the PC started 2 h ago)
try:
    got_b = CC.sweep()
except Exception as e:                                           # noqa: BLE001
    got_b = e
finally:
    CC._started, CC._boot = real_started, real_boot
ok(isinstance(got_b, list) and sorted(got_b) == sorted([B_OLD, B_LANE, B_OLDS]) and os.path.exists(os.path.join(TEMP, B_NEW))
   and os.path.exists(os.path.join(TEMP, B_NEWS)) and all(os.path.exists(os.path.join(TEMP, n)) for n in STAYS),
   f"a number that now belongs to a process this PC may not ask about: a copy written BEFORE the PC last started has no living "
   f"maker - gone (it used to stay 'whatever its age', until that process ended); one written since then stays - a name with "
   f"its maker's start the same ({got_b!r})")
D_OLD, D_NEW = put(f"yta_cookies_rushes_{LIVE}_7_0d1e2f3a.txt", 25 * H), put(f"yta_cookies_rushes_{LIVE}_8_0e1f2a3b.txt", 23 * H)
D_OLDS = put(f"yta_cookies_rushes_{LIVE}_{stamp(NOW - 25 * H)}_7_0d1e2f3b.txt", 25 * H)
D_NEWS = put(f"yta_cookies_rushes_{LIVE}_{stamp(NOW - 23 * H)}_8_0e1f2a3c.txt", 23 * H)
CC._started, CC._boot = (lambda pid: None), (lambda: None)                # (a PC that does not say when it started: macOS)
try:
    got_d = CC.sweep()
except Exception as e:                                           # noqa: BLE001
    got_d = e
finally:
    CC._started, CC._boot = real_started, real_boot
ok(isinstance(got_d, list) and sorted(got_d) == sorted([D_OLD, D_OLDS])
   and all(os.path.exists(os.path.join(TEMP, n)) for n in [D_NEW, B_NEW, D_NEWS, B_NEWS] + STAYS),
   f"...and where the PC does not say when it started: such a copy goes once it was not written for 24 h (a running maker's "
   f"comes back by itself at its next call) - a younger one stays; a name with its maker's start the same ({got_d!r})")
for n in (B_NEW, D_NEW, B_NEWS, D_NEWS):
    with contextlib.suppress(OSError):
        os.remove(os.path.join(TEMP, n))
b_real = real_boot()
ok((b_real is not None and b_real <= (real_started(PID) or NOW) + 5 and 0 < NOW - b_real < 3 * 366 * 86400)
   if os.name == "nt" or sys.platform.startswith("linux") else b_real is None,
   "this PC's last start: known on Windows / Linux (before this process started, never in the future) - not asked on macOS")
mine_old = CC.copy(CK, "tsix")
os.utime(mine_old, (NOW - 9 * H, NOW - 9 * H))                   # its date set back (a clock that jumped, another tool)
hand = put(f"yta_cookies_tsix_{PID}_1_0f1a2b3c.txt", 9 * H)      # the same pattern and number - NOT a copy this process holds
S_ME = real_started(PID)
hand_own = put(f"yta_cookies_tsix_{ME}_1_0f1a2b3d.txt", 9 * H) if ST else None             # this number AND this start, not held
hand_prev = put(f"yta_cookies_tsix_{PID}_{stamp(S_ME - 5)}_1_0f1a2b3e.txt") if ST else None   # this number, an earlier start
got_m = CC.sweep()
ok(os.path.exists(mine_old) and CC.made(mine_old) and isinstance(got_m, list)
   and (hand in got_m if S_ME is not None else got_m == []),
   f"a copy this process holds right now is never its own sweep's, whatever its date; a file of the same pattern it does not "
   f"hold, older than this process (its number was reused), goes ({got_m!r})")
if ST:
    ok(sorted(got_m) == sorted([hand, hand_prev]) and os.path.exists(os.path.join(TEMP, hand_own)),
       f"...a name with this process's pid AND start is a running maker's (kept, whatever its date: 9 h); the same number with "
       f"another start - a process that had this number before this one started 5 s later - goes ({got_m!r})")
    chk("this process's start is read once, from the kernel, and every name it makes carries it",
        lambda: CC._ME.get(PID) == ST and os.path.basename(mine_old).startswith(f"yta_cookies_tsix_{ME}_")
        and abs(int(ST, 36) / 1000.0 - S_ME) < 0.002)
CC.drop(mine_old)
for n in (hand, hand_own):
    with contextlib.suppress(OSError, TypeError):
        os.remove(os.path.join(TEMP, n))
# a REAL maker (a child process running the module): its copies' names carry its pid and its start - this process's sweep keeps
# them while it runs, whatever their date; once it is killed (a crash: no exit hook ran) the next sweep removes them
MAKER = os.path.join(TMP, "child_maker.py")
with open(MAKER, "w", encoding="utf-8") as f:
    f.write("import os, sys, tempfile\n"
            "ROOT, TEMP, CK = sys.argv[1:4]\n"
            "sys.path.insert(0, ROOT)\n"
            "tempfile.tempdir = TEMP\n"
            "from studio import cookiecopy\n"
            "made = [cookiecopy.copy(CK, 'maker'), cookiecopy.shared(CK, 'maker', 'k'), cookiecopy.mine(CK, 'maker')]\n"
            "print(os.getpid()); print('\\n'.join(os.path.basename(p) for p in made), flush=True)\n"
            "sys.stdin.readline()\n"
            "os._exit(0)                                       # killed: no exit hook runs\n")
mkp = subprocess.Popen([sys.executable, MAKER, ROOT, TEMP, CK], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True, cwd=TMP, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
mk_pid, mk_names, mk_kept, mk_start = "", [], None, None
try:
    mk_pid = mkp.stdout.readline().strip()
    mk_names = [mkp.stdout.readline().strip() for _ in range(3)]
    mk_start = real_started(mk_pid) if mk_pid.isdigit() else None
    for n in mk_names:                                           # (their dates set back: the start in the name decides)
        with contextlib.suppress(OSError):
            os.utime(os.path.join(TEMP, n), (NOW - 9 * H, NOW - 9 * H))
    mk_kept = CC.sweep()
finally:
    with contextlib.suppress(Exception):
        mkp.stdin.write("\n")
        mkp.stdin.flush()
    with contextlib.suppress(Exception):
        mkp.communicate(timeout=120)
mk_form = rf"yta_cookies_maker_{mk_pid}_{stamp(mk_start) + '_' if ST else ''}\d+_[0-9a-f]{{8}}\.txt"
ok(mk_pid.isdigit() and len(mk_names) == 3 and all(re.fullmatch(mk_form, n) for n in mk_names) and mk_kept == [],
   f"another running maker (a child process that made a copy, a shared one and its thread's): its names carry its pid and "
   f"its start, and this process's sweep keeps them while it runs, whatever their date (9 h) ({mk_names}, {mk_kept!r})")
mk_gone = CC.sweep()
ok(mkp.returncode == 0 and bool(mk_names) and sorted(mk_gone) == sorted(mk_names)
   and not [n for n in mk_names if os.path.exists(os.path.join(TEMP, n))],
   f"...killed (os._exit: no exit hook ran) - the next sweep removes them ({mk_gone!r})")
held = os.path.join(TEMP, put(f"yta_cookies_fetch_{DEAD}_held.txt", 60))
fh = open(held, "rb")
try:
    try:
        again_ = CC.sweep()
    except Exception as e:                                       # noqa: BLE001
        again_ = e
    if os.name == "nt":
        ok(again_ == [] and os.path.exists(held), "a copy held open (Windows refuses to delete it): skipped, no error")
    else:
        ok(again_ == [os.path.basename(held)], "a copy held open: removed (macOS / Linux allow it), no error")
finally:
    fh.close()
chk("...the next sweep removes it", lambda: (CC.sweep(), not os.path.exists(held))[1])
chk("a folder that does not exist: nothing, no error", lambda: CC.sweep(os.path.join(TMP, "no_such_folder")) == [])
REAL_T, LINK_T = os.path.join(TMP, "real_temp"), os.path.join(TMP, "temp_junction")
os.makedirs(REAL_T)
behind = os.path.join(REAL_T, f"yta_cookies_fetch_{DEAD}_0_0d1e2f3a.txt")
open(behind, "w", encoding="utf-8").write(FAKE.format("behind a junction"))
if junction(LINK_T, REAL_T):
    ok(CC.sweep(LINK_T) == [] and os.path.exists(behind), "a temp folder that is a junction: never swept through (nothing removed)")
    ok(CC.sweep(REAL_T) == [os.path.basename(behind)], "...control: the same copy in the folder itself goes")
chk("a process this PC may not ask about (Windows' System, pid 4 / init, pid 1) counts as running - whose copy it is then: by "
    "the PC's last start and the copy's age (above)", lambda: CC._alive(4 if os.name == "nt" else 1))
chk("...a number no process has: gone", lambda: not CC._alive(99999999999999999999) and not CC._alive("x") and not CC._alive(-3))
SLEEPER.kill()
SLEEPER.wait(30)
clean()
for j in list(JUNCTIONS):
    ok(unlink_junction(j) and os.path.exists(os.path.join(OUT_DIR, "inside.txt")) and os.path.isdir(REAL_T),
       f"(the test's junction {os.path.basename(j)} unlinked with cmd /c rmdir - what it pointed to is still there)")
    JUNCTIONS.remove(j)
if LINK:
    with contextlib.suppress(OSError):
        os.remove(LINK)
for n in STAYS + UNTOUCHED:
    p = os.path.join(TEMP, n)
    with contextlib.suppress(OSError):
        os.rmdir(p) if os.path.isdir(p) else os.remove(p)

# ---------------------------------------------------------------- 5. wired in
print("5. wired in: the studio's start, studio.preflight - and no mechanism of its own anywhere else")


def main_block(path):
    """the LAST `if __name__ == "__main__":` block of a file -> (its node, the file's source)"""
    src = open(path, encoding="utf-8").read()
    blocks = [n for n in ast.parse(src).body if isinstance(n, ast.If) and "__main__" in ast.unparse(n.test)]
    return (blocks[-1] if blocks else None), src


def calls(node):
    return [c for c in ast.walk(node) if isinstance(c, ast.Call)]


def sweeps(node):
    """the calls in node of studio.cookiecopy's sweep (`from studio import cookiecopy as X` ... X.sweep())"""
    al = {a.asname or a.name for i in ast.walk(node) if isinstance(i, ast.ImportFrom) and i.module == "studio"
          for a in i.names if a.name == "cookiecopy"} | {"cookiecopy"}
    return [c for c in calls(node) if isinstance(c.func, ast.Attribute) and c.func.attr == "sweep" and ast.unparse(c.func.value) in al]


def server_starts_sweep():
    blk, _ = main_block(os.path.join(ROOT, "app", "server.py"))
    fns = {f.name: f for f in ast.walk(blk) if isinstance(f, ast.FunctionDef) and sweeps(f)}
    loops = {n for n, f in fns.items() if any(isinstance(w, ast.While) and sweeps(w) for w in ast.walk(f))}
    for c in calls(blk):                                         # threading.Thread(target=<that function>, daemon=True).start()
        f = c.func
        if isinstance(f, ast.Attribute) and f.attr == "start" and isinstance(f.value, ast.Call) \
                and ast.unparse(f.value.func) == "threading.Thread" \
                and any(k.arg == "target" and ast.unparse(k.value) in loops for k in f.value.keywords) \
                and any(k.arg == "daemon" and ast.unparse(k.value) == "True" for k in f.value.keywords):
            return True
    return False


def preflight_sweeps_first():
    blk, _ = main_block(os.path.join(ROOT, "studio", "preflight.py"))
    sw = [c.lineno for c in sweeps(blk)]
    rn = [c.lineno for c in calls(blk) if ast.unparse(c.func) == "run"]
    return bool(sw and rn and min(sw) < min(rn))


def no_second_mechanism():
    """no module of studio/ or app/ but cookiecopy - nor a tool of tools/ (its selftests aside) - names a yta_cookies_ / yta_ck_ file,
    copies a cookie file with shutil or keeps a clean-up of its own for one: the one way stays the only way (security report 1, M-04)"""
    bad = []
    for top in ("studio", "app", "tools"):
        for dp, _dn, fs in os.walk(os.path.join(ROOT, top)):
            for fn in fs:
                if not fn.endswith(".py") or (top == "studio" and fn == "cookiecopy.py") or (top == "tools" and fn.endswith("_selftest.py")):
                    continue
                src = open(os.path.join(dp, fn), encoding="utf-8", errors="replace").read()
                code = "\n".join(l.split("#", 1)[0] for l in src.splitlines())      # (comments may name the old files)
                if re.search(r"[\"']yta_(?:cookies|ck)_", code) or re.search(r"\bsweep_cookie_copies\b|\bdrop_copies\b|\bcopied\(", code) \
                        or re.search(r"shutil\.copy\w*\([^)\n]*(?:cookie|\b(?:l?ck|tmpck|ckf)\b)", code):
                    bad.append(fn)
    return not bad or print("    (", bad, ")")


chk("app/server.py: its start runs the sweep in a background thread, then every hour (never on the page's requests)", server_starts_sweep)
chk("`python -m studio.preflight` runs it before its checks", preflight_sweeps_first)
chk("no other module of studio/ or app/ (nor a tool) makes, names or sweeps a cookies copy itself (one mechanism)", no_second_mechanism)

# ---------------------------------------------------------------- 6. the mechanism itself
print("6. cookiecopy: a name of its own per copy, drop only what it made, after the YoutubeDL closed; per thread; per key")
clean()
mk, errs = {}, []


def maker(k):
    try:
        mk[k] = (threading.get_ident(), [CC.copy(CK, "tsix") for _ in range(50)])
    except Exception as e:                                       # noqa: BLE001
        errs.append(repr(e))


ths = [threading.Thread(target=maker, args=(k,)) for k in range(4)]
for t in ths:
    t.start()
for t in ths:
    t.join()
allp = [p for _tid, ps in mk.values() for p in ps]
ok(not errs and len(allp) == 200 and len(set(allp)) == 200
   and all(re.fullmatch(rf"yta_cookies_tsix_{ME}_{tid}_[0-9a-f]{{8}}\.txt", os.path.basename(p)) for tid, ps in mk.values() for p in ps),
   f"200 copies from 4 threads at once: 200 names, none shared - each names its maker's pid, start and thread {errs[:1]}")
ok(all(CC.made(p) and read(p) == read(CK) for p in allp), "...each one a whole copy of the login, recorded")
chk("...dropped one by one: none left", lambda: all(CC.drop(p) for p in allp) and not names())
ok(CC.copy(None) is None and CC.copy(os.path.join(TMP, "no_cookies.txt")) is None and not names(), "no login file: no copy (None)")
try:
    CC.copy(CK, "Bad_Tag")
    bad_tag = False
except ValueError:
    bad_tag = True
ok(bad_tag and not names(), "a tag that is not one short lowercase word is refused before any file is made")
os.chmod(CK, stat.S_IREAD)
try:
    rp = CC.copy(CK, "tsix")
    ok(os.access(rp, os.W_OK) and (os.name == "nt" or stat.S_IMODE(os.stat(rp).st_mode) & 0o077 == 0),
       "a copy of a read-only cookies.txt is never read-only; owner-only on macOS / Linux")
    CC.drop(rp)
finally:
    os.chmod(CK, stat.S_IREAD | stat.S_IWRITE)
planted = os.path.join(TEMP, f"yta_cookies_tsix_{ME}_{TID}_deadbeef.txt")
open(planted, "w", encoding="utf-8").write("a file someone put at the next copy's name")
_hex, picks = CC.secrets.token_hex, iter(["deadbeef", "0badc0de"])
CC.secrets.token_hex = lambda n=None: next(picks, None) or _hex(n)
try:
    pc = CC.copy(CK, "tsix")
finally:
    CC.secrets.token_hex = _hex
ok(pc and os.path.basename(pc) == f"yta_cookies_tsix_{ME}_{TID}_0badc0de.txt" and read(planted) == "a file someone put at the next copy's name"
   and planted not in recorded() and CC.drop(planted) is False and os.path.exists(planted),
   "a file someone put at a copy's name first: never written into nor removed - the copy takes another name")
CC.drop(pc)
os.remove(planted)
stranger = os.path.join(TEMP, f"yta_cookies_other_{PID}_1_0a1b2c3d.txt")
open(stranger, "w", encoding="utf-8").write("a file this module did not make")
ok(CC.drop(CK) is False and open(CK, "rb").read() == HOME0 and CC.drop(stranger) is False and os.path.exists(stranger)
   and CC.drop(None) is False, "drop() removes only what it made: the member's cookies.txt and a stranger's yta_cookies_* file stay")
os.remove(stranger)
lk_copy = CC.copy(CK, "tsix")
os.remove(lk_copy)
J_T = os.path.join(TMP, "junction_target")
os.makedirs(J_T)
open(os.path.join(J_T, "keep.txt"), "w", encoding="utf-8").write("behind the junction")
if junction(lk_copy, J_T):                                       # a junction put at a recorded copy's name (Windows)
    ok(CC.drop(lk_copy) is False and os.path.lexists(lk_copy) and os.path.exists(os.path.join(J_T, "keep.txt")),
       "a junction put at a copy's name: drop() leaves it (and what it points to) alone, no error")
    CC.drop_all()
    ok(os.path.lexists(lk_copy) and os.path.exists(os.path.join(J_T, "keep.txt")), "...the exit's drop_all too")
    ok(CC.sweep() == [] and os.path.lexists(lk_copy) and os.path.exists(os.path.join(J_T, "keep.txt")),
       "...and the sweep, which tries this process's own leftovers again: never a link put at one's name")
    ok(unlink_junction(lk_copy) and os.path.exists(os.path.join(J_T, "keep.txt")),
       "(the test's junction unlinked with cmd /c rmdir - what it pointed to is still there)")
    JUNCTIONS.remove(lk_copy)
CC._COPIES.pop(lk_copy, None)
FakeYDL.log.clear()
with CC.held(CK, "tsix") as tmp_, FakeYDL({"cookiefile": tmp_}):
    inside = (tmp_, os.path.isfile(tmp_), CC.made(tmp_))
ok(inside[1] and inside[2] and FakeYDL.log == [(tmp_, True)] and not os.path.exists(tmp_) and open(CK, "rb").read() == HOME0,
   "held(): the copy is there until the YoutubeDL in its block has written its cookie jar back INTO it, then it goes - nothing "
   "re-created, the member's cookies.txt never written")
try:
    with CC.held(CK, "tsix") as tmp2:
        raise RuntimeError("an error inside the block")
except RuntimeError:
    pass
ok(not os.path.exists(tmp2) and tmp2 not in recorded(), "...an error inside the block: gone all the same")
with CC.held(None, "tsix") as tmp3:
    ok(tmp3 is None, "held(None): nothing to copy, nothing made")
box = {}


def thread_copies(k, ev):
    a = CC.mine(CK, "tsix")
    b = CC.mine(CK, "tsix")
    box[k] = (threading.get_ident(), a, b, os.path.isfile(a))
    ev.wait(20)


ev = threading.Event()
ths = [threading.Thread(target=thread_copies, args=(k, ev)) for k in range(8)]
for t in ths:
    t.start()
for _ in range(400):
    if len(box) == 8:
        break
    time.sleep(0.05)
during = names("tsix_")
ev.set()
for t in ths:
    t.join()
ok(len(box) == 8 and all(a == b and there for _tid, a, b, there in box.values()) and len({a for _t, a, _b, _x in box.values()}) == 8
   and len(during) == 8, f"mine(): 8 threads at once - one copy each (the same file on every call), never one shared ({len(during)})")
ok(not names("tsix_") and not [a for _t, a, _b, _x in box.values() if a in recorded()], "...every one gone when its thread ended")
m1 = CC.mine(CK, "tsix")
open(CK, "a", encoding="utf-8").write(".youtube.com\tTRUE\t/\tTRUE\t0\tNEW\tnew-export\n")
m2 = CC.mine(CK, "tsix")
ok(m1 == m2 and "new-export" in read(m2), "mine() in a long session (this thread): ONE copy, refreshed from the file on every call")
open(CK, "wb").write(HOME0)
with open(m2, "rb"):                                             # another program reads that copy right now (it is only read)
    mr = CC.mine(CK, "tsix")
ok(mr == m2 and "new-export" not in read(mr), "...a copy another program only reads right now: refreshed all the same")
os.chmod(m2, stat.S_IREAD)                                       # a copy that cannot be written now (another program locks it)
m3 = CC.mine(CK, "tsix")
ok(m3 != m2 and os.path.isfile(m3) and not os.path.exists(m2) and m2 not in recorded(),
   "...a copy that cannot be refreshed: a new one takes its place, the old one dropped (never an error)")
s1, s2, s3 = CC.shared(CK, "tsix", "a"), CC.shared(CK, "tsix", "a"), CC.shared(SPARE, "tsix", "b")
ok(s1 == s2 and s1 != s3 and os.path.isfile(s1) and os.path.isfile(s3) and re.fullmatch(rf"yta_cookies_tsix_{ME}_0_[0-9a-f]{{8}}\.txt",
                                                                                         os.path.basename(s1)),
   "shared(): one copy per key in this process (thread 0 in its name), another key another copy")
with open(s1, "a", encoding="utf-8") as fh:
    fh.write("# yt-dlp's write-back\n")
ok(CC.shared(CK, "tsix", "a") == s1 and "write-back" in read(s1), "...the same file on every call: yt-dlp's write-back carried")
ok(sorted(CC.drop_tag("tsix")) == sorted({s1, s3, m3}) and not names("tsix_"), "drop_tag(): every copy of that maker goes")
ok(not {s1, s3} & set(recorded()) and {s1, s3} <= set(getattr(CC, "_GONE", ())),
   "...a shared copy's record goes with it, like any copy's (its name noted for a late write-back) - a process that runs for "
   "days never keeps a record of every shared copy it ever made")
s4 = CC.shared(CK, "tsix", "a")
ok(s4 != s1 and os.path.isfile(s4) and "write-back" not in read(s4) and not os.path.exists(s1),
   "...and the next shared() call makes a fresh copy (a new name of its own)")
with open(s1, "w", encoding="utf-8") as fh:                      # a YoutubeDL that was still open closes after the drop_tag:
    fh.write("# written back late\n")                           # its jar re-creates the dropped copy
retried = CC._retry()
chk("...a dropped shared copy a late YoutubeDL wrote back: the next retry removes it (before a new copy, by every sweep) - the "
    "key's live copy stays", lambda: s1 in retried and not os.path.exists(s1) and os.path.isfile(s4) and CC.made(s4))
with open(s1, "w", encoding="utf-8") as fh:                      # (written back late once more)
    fh.write("# written back late\n")
CC.drop_tag("tsix")
chk("...or the exit's drop_all", lambda: (CC.drop_all(), not os.path.exists(s1) and not os.path.exists(s4))[1])
n_rec = len(recorded())
for _ in range(20):                                              # (a process that runs for days: one fetch run after another)
    CC.shared(CK, "tsix", "loop")
    CC.drop_tag("tsix")
ok(len(recorded()) <= n_rec and not names("tsix_"),
   f"20 shared copies made and dropped one after another: no record of any is kept ({len(recorded())} records, {n_rec} before)")
opts = {"quiet": True, "cookiefile": CK}
with CC.guarded(opts, "tsix") as go, FakeYDL(go):
    g_in = (go.get("cookiefile"), CC.source(go.get("cookiefile") or ""), opts["cookiefile"])
ok(g_in[0] != CK and g_in[1] == os.path.abspath(CK) and g_in[2] == CK and not os.path.exists(g_in[0]) and open(CK, "rb").read() == HOME0,
   "guarded(): options that name the member's cookies.txt -> yt-dlp gets a copy in its place (the options themselves unchanged), "
   "gone after; the member's file never written - and no caller has to say which file is the member's")
SPARE0 = open(SPARE, "rb").read()
with CC.guarded({"cookiefile": SPARE}, "tsix") as go2, FakeYDL(go2):
    g2 = (go2.get("cookiefile"), CC.source(go2.get("cookiefile") or ""))
ok(g2[0] != SPARE and g2[1] == os.path.abspath(SPARE) and not names() and open(SPARE, "rb").read() == SPARE0,
   "...ANY cookie file that is not a copy yet (a lane's saved login, a file by hand) gets one: yt-dlp is never handed an "
   "original because a caller left an argument out")
own_copy = CC.copy(CK, "tsix")
with CC.guarded({"cookiefile": own_copy, "quiet": True}, "tsix") as go4, CC.guarded({"quiet": True}, "tsix") as go5:
    ok(go4 == {"cookiefile": own_copy, "quiet": True} and go5 == {"quiet": True} and names() == [os.path.basename(own_copy)],
       "...options that name one of this module's own copies (a lane's login, from netproxy.apply) or no cookie file: as they "
       "are - never a copy of a copy")
CC.drop(own_copy)
os.rename(CK, CK + ".off")
try:
    with CC.guarded({"cookiefile": CK, "quiet": True}, "tsix") as go3:
        ok(go3 == {"quiet": True}, "...a file that is gone meanwhile: no cookie file at all (never a path yt-dlp writes a jar into)")
finally:
    os.rename(CK + ".off", CK)
c_in = CC.copy(CK, "tsix")
fh = open(c_in, "rb")
try:
    d1 = CC.drop(c_in)
    if os.name == "nt":
        ok(d1 is False and os.path.exists(c_in) and c_in in recorded(),
           "a copy Windows keeps open (another program reads it): drop() says so - no error, it stays recorded")
    else:
        ok(d1 is True and not os.path.exists(c_in), "a copy held open: removed (macOS / Linux allow it)")
finally:
    fh.close()
chk("...the exit's drop_all removes it once it is let go", lambda: (CC.drop_all(), not os.path.exists(c_in))[1])
# a studio that stays open for days (app/server.py): its own leftovers never wait for its exit - the sweep never takes a running
# process's copies, so each sweep (hourly there) and each new copy (at most once a minute) tries them again first
st1 = CC.copy(CK, "tsix")
with busy(st1):
    d_busy = CC.drop(st1)
ok(d_busy is False and os.path.exists(st1) and not CC.made(st1),
   "a copy another program holds open for a moment: its drop fails (no error) - the file is still there once it is let go")
chk("...the same process's next sweep removes it and names it (the studio's hourly sweep - never only its exit)",
    lambda: os.path.basename(st1) in CC.sweep() and not os.path.exists(st1))
st2 = CC.copy(CK, "tsix")
with busy(st2):
    CC.drop(st2)
RETRIED = getattr(CC, "_RETRIED", [0.0])                         # (code without the fix: the check fails, the test goes on)
RETRIED[0] = time.monotonic()                                    # (its leftovers were tried a moment ago)
nx1 = CC.copy(CK, "tsix")
in_gap = os.path.exists(st2)
RETRIED[0] = time.monotonic() - getattr(CC, "RETRY_GAP_S", 60.0) - 1     # (a minute later)
nx2 = CC.copy(CK, "tsix")
ok(in_gap and not os.path.exists(st2) and os.path.isfile(nx1) and os.path.isfile(nx2),
   "...and so does the next copy this process makes, at most once a minute (a long run by hand has no hourly sweep)")
CC.drop(nx1)
CC.drop(nx2)
late_y = {}
th = threading.Thread(target=lambda: late_y.update(y=FakeYDL({"cookiefile": CC.mine(CK, "tsix")})))
th.start(); th.join()
lp = late_y["y"].ck
gone_first = not os.path.exists(lp)                              # (the thread ended: its copy was dropped)
late_y["y"].close()                                              # a YoutubeDL that outlived its thread closes now: its cookie jar
back = os.path.exists(lp) and "SID" in read(lp)                  # is written back - the login is in the temp folder again
chk("a dropped copy that a YoutubeDL which closed late wrote back (the login is in it again): the next sweep of the same "
    "process removes it too", lambda: gone_first and back and os.path.basename(lp) in CC.sweep() and not os.path.exists(lp))
sh1 = CC.shared(CK, "tsix", "late")
CC.drop_tag("tsix")
with open(sh1, "w", encoding="utf-8") as fh:                     # (a run's shared copy, written back after the run's drop)
    fh.write(FAKE.format("written back late"))
chk("...and a run's shared copy written back after the run's drop",
    lambda: os.path.basename(sh1) in CC.sweep() and not os.path.exists(sh1))
# a copy that goes while its YoutubeDL is still open (the member takes that login off mid-download - drop_src; settle / _retry:
# its file is gone) is written back when that YoutubeDL closes: the maker's own drop right after the close removes it at once -
# no retry, no sweep in between (it waited for the next retry: up to an hour in a studio left open)
LH = os.path.join(TMP, "cookies_Lheld.txt")
open(LH, "w", encoding="utf-8").write(FAKE.format("fake-held-lane-login"))
real_retry, mid_ = CC._retry, None
no_retry = lambda gap=0.0: []                                    # noqa: E731 - (the retry switched off: it removes nothing here)
FakeYDL.log.clear()
try:
    with CC.held(LH, "tsix") as hp, FakeYDL({"cookiefile": hp}):
        CC._retry = no_retry                                     # (from here on: no retry, no sweep - only the block's own drop)
        mid_ = (CC.drop_src(LH) == [hp], os.path.exists(hp), CC.made(hp))
finally:
    CC._retry = real_retry
ok(mid_ == (True, False, False) and FakeYDL.log == [(hp, False)] and not os.path.exists(hp) and not names(),
   f"a login taken off while a YoutubeDL is open on its copy (drop_src): the copy goes at once, the YoutubeDL writes it back when "
   f"it closes - held()'s own drop right after removes that at once, with no retry or sweep in between ({mid_}, {names()})")
seen_r = {}


def early_thread():
    """a thread's long-session copy (mine) that goes early while a YoutubeDL of the thread is open on it: the login REPLACED (a
    new file at the same name) - then taken OFF"""
    a = CC.mine(LH, "tsix")
    y_ = FakeYDL({"cookiefile": a})
    CC.drop_src(LH)                                              # the member gives that lane another login (the same file name)
    open(LH, "w", encoding="utf-8").write(FAKE.format("fake-new-lane-login"))
    y_.close()                                                   # the download ends: its jar written back at the old copy's name
    back_ = os.path.exists(a)
    b = CC.mine(LH, "tsix")                                      # the thread's next call: a copy of the new login
    seen_r["replaced"] = (back_, not os.path.exists(a), b != a and "fake-new-lane-login" in read(b))
    y2 = FakeYDL({"cookiefile": b})
    CC.drop_src(LH)                                              # ... and then takes it off (its file goes)
    os.rename(LH, LH + ".off")
    y2.close()
    back2 = os.path.exists(b)
    CC.settle()                                                  # the thread's next call (mine / netproxy.apply run this first)
    seen_r["off"] = (back2, not os.path.exists(b))


CC._retry = no_retry                                             # (no retry, no sweep: only the thread's own calls)
try:
    th = threading.Thread(target=early_thread)
    th.start(); th.join()
finally:
    CC._retry = real_retry
    if os.path.exists(LH + ".off"):
        os.rename(LH + ".off", LH)
ok(seen_r.get("replaced") == (True, True, True) and seen_r.get("off") == (True, True) and not names(),
   f"...a thread's long-session copy (mine) the same: what its YoutubeDL wrote back after the early drop goes at the thread's next "
   f"call - a replaced login's when the new one is copied, a login taken off's with settle ({seen_r}, {names()})")
for n_ in names():                                               # (code without the fix leaves those written-back copies: the
    with contextlib.suppress(OSError):                           #  next checks start from a clean temp folder all the same)
        os.remove(os.path.join(TEMP, n_))
# a login the member removes is gone from the temp folder: at the holder's next call, with the next sweep for a thread that does
# not call again, at once for a proxy lane's own login taken off / deleted with its proxy / parked (studio.netproxy)
H2, H3 = os.path.join(TMP, "home2_cookies.txt"), os.path.join(TMP, "home3_cookies.txt")
for p_ in (H2, H3):
    open(p_, "w", encoding="utf-8").write(FAKE.format("fake-home-login-" + os.path.basename(p_)))
spare0, env0 = open(SPARE, "rb").read(), open(ENV, "rb").read()
go_, done_, seen_ = threading.Event(), threading.Event(), {}


def long_lived():
    """a long-lived thread of the studio (the Autopilot loop, a job worker) that reads YouTube now and then"""
    seen_["home1"] = CC.mine(H2, "tsix")                         # (studio.shorts' helper: this thread's copy of a cookies.txt)
    seen_["lane1"] = netproxy.apply({}).get("cookiefile")        # outside a lane: the first proxy's own login
    seen_["held"] = names()
    done_.set(); go_.wait(30); go_.clear()
    seen_["lane2"] = netproxy.apply({}).get("cookiefile")        # its next read, after the member removed both logins
    seen_["left"] = names()
    seen_["home2"] = CC.mine(H2, "tsix")
    done_.set(); go_.wait(30)


th = threading.Thread(target=long_lived, daemon=True)
th.start(); done_.wait(30); done_.clear()
os.remove(H2)                                                    # the member deletes that cookies.txt ...
os.rename(SPARE, SPARE + ".off")                                 # ... and the lane's own login file is gone too
go_.set(); done_.wait(30)
ok(len(seen_.get("held") or []) == 2 and bool(seen_.get("lane1")) and seen_.get("lane2") is None and seen_.get("left") == []
   and seen_.get("home2") is None,
   f"the member removes a login (deletes cookies.txt; a lane's own login file goes): a long-lived thread's copies of BOTH are "
   f"gone with its next call - never kept until that thread ends or the studio is closed (left: {seen_.get('left')})")
go_.set(); th.join(30)
os.rename(SPARE + ".off", SPARE)
park, hold = threading.Event(), {}


def idle():
    """a thread that holds its copies and does not call again for hours"""
    hold["c"] = CC.mine(H3, "tsix")
    hold["l"] = netproxy.apply({}).get("cookiefile")
    done_.set(); park.wait(60)


done_.clear()
th = threading.Thread(target=idle, daemon=True)
th.start(); done_.wait(30)
os.remove(H3)
swept = CC.sweep()
ok(bool(hold.get("c")) and os.path.basename(hold["c"]) in swept and not os.path.exists(hold["c"]) and os.path.isfile(hold.get("l") or ""),
   "a thread that does not call again (an idle worker): its copy of a removed login goes with the next sweep of the process - "
   "its copy of a login that is still there stays")
with contextlib.redirect_stdout(io.StringIO()):
    off_err = None
    try:
        netproxy.attach_cookies(str(LS[0]["n"]), "off")          # the member takes the lane's own login off (`cookies <n> off`)
    except Exception as e:                                       # noqa: BLE001 - reported by the check below
        off_err = e
ok(off_err is None and not os.path.exists(SPARE) and bool(hold.get("l")) and not os.path.exists(hold["l"]) and not CC.made(hold["l"])
   and not names(),
   f"the member takes a proxy lane's own login off: the temp copies of it this process holds - another thread's too - go at "
   f"once, with the file {off_err or ''}")
park.set(); th.join(30)
open(ENV, "wb").write(env0)
open(SPARE, "wb").write(spare0)
OLD1, OLD2 = os.path.join(LANES, "cookies_Lold1.txt"), os.path.join(LANES, "cookies_Lold2.txt")
for p_ in (OLD1, OLD2):
    open(p_, "w", encoding="utf-8").write(FAKE.format("fake-old-lane-login"))
oc1, oc2 = CC.copy(OLD1, "tsix"), CC.shared(OLD2, "tsix", "old2")
netproxy._drop_cookies({"Lspare", "Lold2"})                      # (Lold1's proxy was removed: its login file is deleted)
netproxy._park([{"lid": "Lold2", "hp": "127.0.0.1:9399", "was": 3}])   # (Lold2's proxy became a new session: its login is parked)
ok(not os.path.exists(OLD1) and not os.path.exists(OLD2) and not os.path.exists(oc1) and not os.path.exists(oc2)
   and os.path.exists(SPARE) and not names(),
   "...and when a lane's login file is deleted with its proxy, or parked for a new one: its temp copies go with it")
netproxy.lost_logins()                                           # (no proxy on that address: the parked file and its entry go)
CC.drop_all()
ok(open(CK, "rb").read() == HOME0 and not names(), "the member's (fake) cookies.txt was never written; no copy is left")

# ---------------------------------------------------------------- 7. every call site, run for real with a fake yt-dlp
print("7. the call sites: each one run with a fake cookies.txt and a fake yt-dlp that writes its cookie jar back when it closes")
clean()
HOME = os.path.join(TMP, "home")                                 # the tool's folder as these modules see it (ROOT): its cookies.txt
os.makedirs(HOME)
HOME_CK = os.path.join(HOME, "cookies.txt")
open(HOME_CK, "w", encoding="utf-8").write(FAKE.format("fake-home-login"))
LANE_CK = SPARE
open(ENV, "w", encoding="utf-8").write("")                       # no proxy: the home internet, as most members have
BEFORE = {p: open(p, "rb").read() for p in (HOME_CK, LANE_CK)}
OWN = {os.path.normcase(os.path.abspath(p)) for p in (HOME_CK, LANE_CK, CK)}
_check0 = netproxy.check
netproxy.check = lambda *a, **k: ""                              # a proxy is never dialled
from studio import scripter, shorts, nichefinder, hookdoc, voices, headcast, rushes, linkdl, reapchannel, gta6, ytlock, progress, ytrange  # noqa: E402,E501

LOG = {"made": [], "bad": []}
YCFG = {"fail": None}                                            # (params, url) -> YouTube's error text, or None: it works
WHO = ["?"]


class DownloadError(Exception):
    pass


def _out(params, ext):
    t = params.get("outtmpl")
    t = (t or {}).get("default") if isinstance(t, dict) else t
    return t.replace("%(ext)s", ext) if t else None


class SiteYDL:
    """yt_dlp.YoutubeDL's cookie handling, acted out: the cookie file is read when it is made and the cookie jar written back into
    it when it is closed (re-created if it was removed meanwhile - so a copy removed too early shows up as a leftover too)"""

    def __init__(self, params=None, auto_init=True):
        self.params = dict(params or {})
        ck = self.params.get("cookiefile")
        self.ck = ck if isinstance(ck, str) else None
        self.rec = {"ck": self.ck, "src": CC.source(self.ck), "copy": CC.made(self.ck), "closed": False,
                    "thread": threading.get_ident(), "who": WHO[0]}
        if self.ck and os.path.normcase(os.path.abspath(self.ck)) in OWN:
            LOG["bad"].append(f"{WHO[0]}: yt-dlp was handed the original login file {os.path.basename(self.ck)}")
        elif self.ck and not self.rec["copy"]:
            LOG["bad"].append(f"{WHO[0]}: yt-dlp was handed a cookie file cookiecopy did not make ({os.path.basename(self.ck)})")
        self.jar = open(self.ck, encoding="utf-8").read() if self.ck and os.path.exists(self.ck) else ""
        LOG["made"].append(self.rec)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
        return False

    def close(self):
        if self.rec["closed"]:
            return
        self.rec["closed"] = True
        if self.ck:
            if not os.path.exists(self.ck):
                LOG["bad"].append(f"{WHO[0]}: the copy {os.path.basename(self.ck)} was removed before its YoutubeDL closed")
            with open(self.ck, "w", encoding="utf-8") as fh_:
                fh_.write(self.jar + "# written back on close\n")

    def _info(self, url):
        why = YCFG["fail"](self.params, url) if YCFG.get("fail") else None
        if why:
            raise DownloadError(why)
        if self.params.get("extract_flat") or "/channel/" in url or url.rstrip("/").endswith("/videos"):
            return {"_type": "playlist", "id": "UCfake", "channel": "Fake channel", "entries": [
                {"id": f"vid{k:08d}", "title": f"Upload {k}", "view_count": 1000 * k, "duration": 300, "url": f"https://youtu.be/vid{k:08d}"}
                for k in range(1, 4)]}
        vid = re.sub(r"[^\w-]", "", url.rsplit("=", 1)[-1].rsplit("/", 1)[-1])[:11] or "vidfakefake"
        return {"_type": "video", "id": vid, "title": "Fake video", "channel": "Fake channel", "duration": 120, "language": "en",
                "channel_url": "https://www.youtube.com/channel/UCfakefakefakefakefakefa", "upload_date": "20260101",
                "view_count": 5, "subtitles": {"en": [{"ext": "vtt"}]}, "automatic_captions": {}, "width": 1920, "height": 1080,
                "webpage_url": url, "extractor_key": "Youtube", "ext": "mp4",
                "formats": [{"format_id": "137", "url": "https://example.invalid/v", "vcodec": "avc1", "acodec": "none",
                             "width": 1920, "height": 1080, "ext": "mp4"},
                            {"format_id": "140", "url": "https://example.invalid/a", "vcodec": "none", "acodec": "mp4a", "ext": "m4a"}]}

    def _write(self, info):
        if self.params.get("writesubtitles") or self.params.get("writeautomaticsub"):
            p = _out(self.params, "en.vtt")
            if p:
                open(p, "w", encoding="utf-8").write("WEBVTT\n\n00:00.000 --> 00:01.000\nhello from the fake video\n")
            return
        p = _out(self.params, self.params.get("merge_output_format") or info.get("ext") or "mp4")
        if p and info.get("_type", "video") == "video":
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            open(p, "wb").write(b"not really a video")

    def extract_info(self, url, download=True, process=True, **k):
        info = self._info(url)
        if download and not self.params.get("skip_download"):
            self._write(info)
        return info

    def process_ie_result(self, info, download=True, **k):
        if download:
            self._write(info)
        return dict(info)

    def download(self, urls):
        for u in urls:
            self.extract_info(u, download=True)
        return 0

    @staticmethod
    def post_extract(info):                                      # (the comment miner's comment pages: none in this stand-in)
        return None


FAKE_YTDLP = types.ModuleType("yt_dlp")
FAKE_YTDLP.YoutubeDL, FAKE_YTDLP.DownloadError = SiteYDL, DownloadError
FAKE_YTDLP.utils = types.SimpleNamespace(DownloadError=DownloadError, download_range_func=lambda *a, **k: None)
REAL_YTDLP, REAL_YTU = sys.modules.get("yt_dlp"), sys.modules.get("yt_dlp.utils")
sys.modules["yt_dlp"], sys.modules["yt_dlp.utils"] = FAKE_YTDLP, FAKE_YTDLP.utils


@contextlib.contextmanager
def site_run(label, *patches):
    """one path: (obj, attr, value) patches set, its YoutubeDLs, the copies cookiecopy made (st["new"]: path, tag, the login
    file) and errors noted, the patches put back"""
    WHO[0] = label
    saved = [(o_, a, getattr(o_, a)) for o_, a, _ in patches]
    st_ = {"m0": len(LOG["made"]), "b0": len(LOG["bad"]), "err": None, "out": io.StringIO(), "new": []}
    real_new = CC._new

    def noting_new(src, tag, kind, tid=None):
        path = real_new(src, tag, kind, tid)
        st_["new"].append((path, tag, os.path.abspath(src)))
        return path
    CC._new = noting_new
    try:
        for o_, a, v in patches:
            setattr(o_, a, v)
        with contextlib.redirect_stdout(st_["out"]):
            yield st_
    except BaseException as e:                                   # noqa: BLE001 - a selftest reports every error as a FAIL
        st_["err"] = e
        st_["tb"] = traceback.format_exc()
    finally:
        CC._new = real_new
        for o_, a, v in reversed(saved):
            setattr(o_, a, v)
        st_["ydls"] = LOG["made"][st_["m0"]:]
        st_["bad"] = LOG["bad"][st_["b0"]:]


def verdict(label, st_, expect_err=None, want_login=True, n_min=1, srcs=None):
    """the rules for one path: a copy (never an original), kept until its YoutubeDL closed, none left, nothing written - and no
    copy made that no YoutubeDL used (a login in the temp folder for nothing)"""
    e = st_.get("err")
    err_ok = (e is None) if expect_err is None else isinstance(e, expect_err)
    ydls = st_.get("ydls") or []
    logged = [r for r in ydls if r["ck"]]
    srcs = srcs or (os.path.abspath(HOME_CK), os.path.abspath(LANE_CK))
    ok(err_ok and len(ydls) >= n_min and all(r["closed"] for r in ydls) and not st_.get("bad")
       and (not want_login or (logged and all(r["copy"] and r["src"] in srcs for r in logged))),
       f"{label}: yt-dlp got a temp copy of the login ({len(logged)} of {len(ydls)} YoutubeDLs), never the original, and every "
       f"copy was still there when its YoutubeDL wrote its jar back"
       + (f" -- {st_['bad'][:2]}" if st_.get("bad") else "") + (f" -- error: {e!r}" if not err_ok else "")
       + (f"\n{st_.get('tb', '')[-1500:]}" if not err_ok and st_.get("tb") else ""))
    left_ = names()
    ok(not left_, f"{label}: no yta_cookies_* file left ({left_})")
    ok(all(open(p, "rb").read() == b for p, b in BEFORE.items()), f"{label}: the member's cookies.txt and the lane's login never written")
    used_ = {r["ck"] for r in ydls if r["ck"]}
    idle_ = [f"{t} <- {os.path.basename(src_)}" for path_, t, src_ in st_.get("new") or [] if path_ not in used_]
    ok(not idle_, f"{label}: every copy made was handed to a YoutubeDL - none made for nothing ({idle_})")


def sweep_by_hand():
    """between two paths: whatever a failed path left (so the next path's verdict is its own)"""
    for n in names():
        with contextlib.suppress(OSError):
            os.chmod(os.path.join(TEMP, n), stat.S_IREAD | stat.S_IWRITE)
            os.remove(os.path.join(TEMP, n))


nullctx = lambda *a, **k: contextlib.nullcontext()             # noqa: E731
NOSLEEP = (time, "sleep", lambda s: None)
VID = "dQw4w9WgXcQ"
seen7 = {}

print("7a. Script Reaper: a video's sources (three YoutubeDLs on ONE copy), the length lookups' long session")
with site_run("scripter.fetch", (scripter, "ROOT", HOME)) as st:
    out = scripter.fetch(f"https://www.youtube.com/watch?v={VID}", with_channel=True)
    st["files"] = sorted(os.listdir(out))
verdict("scripter.fetch", st, n_min=3)
ok({"meta.json", "transcript.txt", "channel.json"} <= set(st.get("files") or []) and len({r["ck"] for r in st["ydls"]}) == 1,
   f"...the read really ran (meta, transcript, channel: {st.get('files')}) - one copy for its three YoutubeDLs")
sweep_by_hand()
YCFG["fail"] = lambda params, url: "ERROR: [youtube] AAAAAAAAAA1: Video unavailable"
with site_run("scripter.fetch (YouTube refuses the video)", (scripter, "ROOT", HOME)) as st:
    scripter.fetch("https://www.youtube.com/watch?v=AAAAAAAAAA1", with_channel=True)
YCFG["fail"] = None
verdict("scripter.fetch (YouTube refuses the video)", st, expect_err=DownloadError)   # (the error goes on to the caller, as before)
sweep_by_hand()


def base_thread():
    a, b = scripter._ydl_base(), scripter._ydl_base()
    with SiteYDL(a):
        pass
    seen7.update(a=a.get("cookiefile"), b=b.get("cookiefile"), there=os.path.isfile(a.get("cookiefile") or ""))


with site_run("scripter._ydl_base", (scripter, "ROOT", HOME)) as st:
    th = threading.Thread(target=base_thread)
    th.start(); th.join()
ok(seen7.get("a") and seen7.get("a") == seen7.get("b") and seen7.get("there") and (CC._COPIES.get(seen7["a"]) is None),
   "scripter._ydl_base (the length / channel-list lookups, GTA 6 watch + creators): this thread's copy, the same one on every call, "
   "dropped when the thread ended")
verdict("scripter._ydl_base", st)
sweep_by_hand()

print("7b. shorts._ydl_cookies / nichefinder._cookiefile: a long session keeps ONE copy (per thread) until it ends")
seen7.clear()


def long_session():
    a, b = shorts._ydl_cookies(), nichefinder._cookiefile()
    with SiteYDL({"cookiefile": a}):
        pass
    seen7.update(a=a, b=b, kind=(CC._COPIES.get(a) or {}).get("kind"), there=os.path.isfile(a or ""))


with site_run("shorts._ydl_cookies", (shorts, "ROOT", HOME)) as st:
    th = threading.Thread(target=long_session)
    th.start(); th.join()
    main_a, main_b = shorts._ydl_cookies(), shorts._ydl_cookies()
    with SiteYDL({"cookiefile": main_a}):
        pass
    st["main"] = (main_a, main_b, os.path.isfile(main_a or ""))
ok(seen7.get("a") and seen7.get("a") == seen7.get("b") and seen7.get("kind") == "thread" and seen7.get("there")
   and not os.path.exists(seen7["a"]), "a worker thread (the studio's): one copy for shorts and the Niche Finder, gone when it ended")
main_ = st.get("main") or (None, None, False)
ok(main_[0] and main_[0] == main_[1] and main_[2] and os.path.exists(main_[0]),
   "the main thread (a run by hand): the same ONE copy on every call while it runs...")
CC.drop_all()                                                    # (what the atexit hook runs when the run ends)
ok(main_[0] and not os.path.exists(main_[0]), "...and the exit's drop removes it")
verdict("shorts._ydl_cookies", st)
sweep_by_hand()
sess0, nichefinder._SESSION[0] = nichefinder._SESSION[0], None  # the shared requests session (page reads): built for real, no request
with site_run("nichefinder._session", (nichefinder, "ROOT", HOME)) as st:
    sess_ = nichefinder._session()
    st["sid"] = [c.value for c in sess_.cookies if c.name == "SID"]
    st["names"] = names()
nichefinder._SESSION[0] = sess0
ok(st.get("err") is None and st.get("sid") == ["fake-home-login"] and st.get("new") == [] and st.get("names") == []
   and all(open(p, "rb").read() == b for p, b in BEFORE.items()),
   f"the Niche Finder's shared requests session only READS the login (it never writes a cookie file back): it loads cookies.txt "
   f"itself - no temp copy made for it (one used to stay until its thread ended), the file never written "
   f"{st.get('err') or ''}{st.get('new') or ''}")

print("7c. hookdoc.clips: a copy per clip, dropped once that clip's YoutubeDL closed - before its transcription; none on a lane "
      "with its own login")
os.makedirs(os.path.join(HOME, "projects", "hdx", "clipwords", "c1"))
open(os.path.join(HOME, "projects", "hdx", "clipwords", "c1", "words.json"), "w", encoding="utf-8").write('{"words": []}')
AT7 = {"ffmpeg": [], "transcribe": []}                          # the login copies in the temp folder while a clip is transcribed


def fake_ffmpeg(cmd, *a, **k):
    """the clip's sound for its transcript: a stand-in wav (no ffmpeg run)"""
    AT7["ffmpeg"].append(names())
    with open(cmd[-1], "wb") as fh_:
        fh_.write(b"RIFF")
    return subprocess.CompletedProcess(cmd, 0)


FAKE_TR = types.ModuleType("studio.transcribe")                  # (the real one loads WhisperX: a stand-in that only looks)
FAKE_TR.transcribe = lambda wav, out: AT7["transcribe"].append(names())
REAL_TR = sys.modules.get("studio.transcribe")
sys.modules["studio.transcribe"] = FAKE_TR
try:
    with site_run("hookdoc.clips", (hookdoc, "ROOT", HOME), (ytlock, "downloading", nullctx), NOSLEEP,
                  (hookdoc, "subprocess", types.SimpleNamespace(run=fake_ffmpeg))) as st:
        hookdoc.clips("hdx", [f"{VID}:c1", "AAAAAAAAAA3:c2"])
finally:
    if REAL_TR is not None:
        sys.modules["studio.transcribe"] = REAL_TR
    else:
        sys.modules.pop("studio.transcribe", None)
verdict("hookdoc.clips", st, n_min=2)
ok(all(os.path.exists(os.path.join(HOME, "projects", "hdx", "src", n)) for n in ("c1.mp4", "c2.mp4"))
   and len({r["ck"] for r in st["ydls"]}) == 2 and all(r["ck"] for r in st["ydls"]),
   "...both clips really came (src/c1.mp4, src/c2.mp4), each on a copy of its own")
ok(AT7["ffmpeg"] == [[]] and AT7["transcribe"] == [[]],
   f"...and no login copy is in the temp folder while a clip is transcribed: its copy went when its download's YoutubeDL "
   f"closed (it used to stay through every clip's transcription) {AT7}")
sweep_by_hand()
open(ENV, "w", encoding="utf-8").write("YTA_PROXY=http://alice:fakeSitesPassw0rd@127.0.0.1:9311   # login:Lspare\n")
os.makedirs(os.path.join(HOME, "projects", "hdl", "clipwords", "c1"))
open(os.path.join(HOME, "projects", "hdl", "clipwords", "c1", "words.json"), "w", encoding="utf-8").write('{"words": []}')
with site_run("hookdoc.clips (a lane's own login)", (hookdoc, "ROOT", HOME), (ytlock, "downloading", nullctx), NOSLEEP,
              (netproxy, "run_lane", lambda what="", **k: netproxy.using(netproxy.lanes()[0]))) as st:
    hookdoc.clips("hdl", [f"{VID}:c1"])
    CC.drop_all()                                                # (this thread's lane copy: at exit)
verdict("hookdoc.clips (a lane's own login)", st)
ok(all(t == "lane" for _p, t, _s in st["new"]) and [r["src"] for r in st["ydls"]] == [os.path.abspath(LANE_CK)],
   f"...on a download lane with its own login: only this thread's copy of THAT login - no copy of cookies.txt made for nothing "
   f"({[t for _p, t, _s in st['new']]})")
open(ENV, "w", encoding="utf-8").write("")
sweep_by_hand()

print("7d. voices: the session's copy, dropped by _yt_close once the session is closed")
with site_run("voices session", (voices, "ROOT", HOME)) as st:
    y = voices._yt_session()
    st["mid"] = (voices._YT_S.get("ck"), os.path.isfile(voices._YT_S.get("ck") or ""), y.rec["closed"])
    voices._yt_close()
ok(st.get("mid") and st["mid"][1] and not st["mid"][2] and voices._YT_S.get("ck") is None,
   "...the session holds its copy while it is open")
verdict("voices session", st)
sweep_by_hand()

print("7e. headcast.ref: no login first, then a copy of cookies.txt - dropped after that YoutubeDL (it fails here: no file)")
YCFG["fail"] = lambda params, url: "ERROR: [youtube] x: Sign in to confirm you're not a bot"
with site_run("headcast.ref", (headcast, "ROOT", HOME), (headcast, "P", lambda slug, *a: os.path.join(HOME, "projects", slug, *a)),
              (ytlock, "downloading", nullctx)) as st:
    try:
        headcast.ref("hcx", f"https://www.youtube.com/watch?v={VID}")
    except SystemExit:
        st["exit"] = True
YCFG["fail"] = None
verdict("headcast.ref", st, n_min=2)
ok(st.get("exit") and len(st["ydls"]) == 2 and not st["ydls"][0]["ck"] and st["ydls"][1]["copy"],
   "...the first try without a login, the second with the copy (both refused: 'could not download', no file)")
sweep_by_hand()

print("7f. rushes: the copy of every lane dropped in its finally (one lane; two lanes at once, one with its own login)")


def rushes_run(label, lanes, lane_login=None, at_exit=False):
    ls = [{"id": f"l{i}", "n": i, "label": f"lane {i}", "proxy": "", "locked": len(lanes) > 1, "source": "env", "mark": "",
           "cookies": LANE_CK if lane_login == i else ""} for i in lanes]
    given = []

    def take(n=1, what="", timeout=None, tell=None, pick=None):
        given.append(n)
        return ls[:max(n, 1)] if len(given) == 1 else []
    slug = f"rz{label}"
    os.makedirs(os.path.join(HOME, "projects", slug, "pool"), exist_ok=True)
    pats = [(rushes, "ROOT", HOME), (rushes, "GAP_S", 0), (rushes, "_film_takes", lambda *a, **k: []), (progress, "ROOT", HOME),
            (netproxy, "lanes", lambda every=False: ls), (netproxy, "take", take), (netproxy, "release", lambda l: None),
            (netproxy, "login_warnings", lambda: []), (netproxy, "hint_once", lambda *a, **k: ""),
            (netproxy, "others_waiting", lambda: 0), (netproxy, "_down", lambda p: False), (netproxy, "_get", lambda k: "")]
    with site_run(f"rushes ({label})", *pats) as st_:
        rushes._download(slug, [f"AAAAAAAAAA{k}:film{k}" for k in range(1, 5)], 1080, False, wait=True)
        t_end = time.time() + 60                                 # (a lane worker hands its lane back, then ends: wait for that end)
        while time.time() < t_end and any(t.name.startswith("lane-") and t.is_alive() for t in threading.enumerate()):
            time.sleep(0.05)
        if at_exit:
            CC.drop_all()                                        # (one lane = this thread: its lane copy goes at exit)
    st_["pool"] = sorted(f for f in os.listdir(os.path.join(HOME, "projects", slug, "pool")) if f.endswith(".mp4"))
    return st_


st = rushes_run("one", [1])
verdict("rushes, one lane", st, n_min=4)
ok(len(st["pool"]) == 4, f"...the films really came ({st['pool']})")
sweep_by_hand()
st = rushes_run("two", [1, 2], lane_login=1)
verdict("rushes, two lanes", st, n_min=4)
by_thread = {}
for r in st["ydls"]:
    if r["ck"]:
        by_thread.setdefault(r["thread"], set()).add(r["ck"])
two = list(by_thread.values())
ok(len(st["pool"]) == 4 and len(two) == 2 and not (two[0] & two[1]),
   f"...both lanes downloaded (films {st['pool']}), each with copies of its own - two lanes never share one ({len(two)} lanes)")
ok(sorted((t, os.path.basename(src_)) for _p, t, src_ in st["new"]) == [("lane", os.path.basename(LANE_CK)), ("rushes", "cookies.txt")],
   f"...ONE copy per lane: the lane with its own login gets its thread's copy of that login, the other lane the run's copy of "
   f"cookies.txt - never a second copy of the lane's login made for the run ({[(t, os.path.basename(x)) for _p, t, x in st['new']]})")
sweep_by_hand()
st = rushes_run("own", [1], lane_login=1, at_exit=True)          # ONE lane, with its own login: no copy of the run's own at all
verdict("rushes, one lane with its own login", st, n_min=4)
ok(len(st["pool"]) == 4 and all(t == "lane" for _p, t, _s in st["new"]) and all(r["ck"] for r in st["ydls"])
   and all(r["src"] == os.path.abspath(LANE_CK) for r in st["ydls"]),
   f"...the films came ({st['pool']}) with this thread's ONE copy of the lane's own login - cookies.txt is not copied for a lane "
   f"that never carries it ({[(t, os.path.basename(x)) for _p, t, x in st['new']]})")
sweep_by_hand()
YCFG["fail"] = lambda params, url: "ERROR: [youtube] x: Video unavailable"
st = rushes_run("refused", [1])                                  # every film refused: the lane's finally drops its copy all the same
YCFG["fail"] = None
verdict("rushes, one lane, every film refused", st, n_min=4)
ok(not st["pool"], f"...no film came (all refused: {st['pool']})")
sweep_by_hand()

print("7g. linkdl: _yt_opts' copy (cookies.txt, or a lane's own login) dropped by _drop after the download")
with site_run("linkdl cookies.txt", (linkdl, "ROOT", HOME)) as st:
    o = linkdl._yt_opts({"quiet": True})
    with SiteYDL(o):
        pass
    linkdl._drop(o.get("cookiefile"))
    linkdl._drop(HOME_CK)                                        # (never a file cookiecopy did not make)
verdict("linkdl cookies.txt", st)
open(ENV, "w", encoding="utf-8").write("YTA_PROXY=http://alice:fakeSitesPassw0rd@127.0.0.1:9311   # login:Lspare\n")
with site_run("linkdl lane login", (linkdl, "ROOT", HOME)) as st:
    with netproxy.using(netproxy.lanes()[0]):
        o = linkdl._yt_opts({"quiet": True})
        with SiteYDL(o):
            pass
        linkdl._drop(o.get("cookiefile"))
    st["src"] = LOG["made"][-1]["src"]
verdict("linkdl lane login", st)
ok(st.get("src") == os.path.abspath(LANE_CK), "...on a lane with its own login: a copy of THAT login (this thread's), dropped")
open(ENV, "w", encoding="utf-8").write("")
sweep_by_hand()

print("7h. reapchannel: the fetch session's copy goes when the session closes (also before the Safari retry)")
REFS = os.path.join(TMP, "refs")
os.makedirs(REFS)
with site_run("reapchannel fetch session", (reapchannel, "ROOT", HOME)) as st:
    S = {"y": None, "lk": None}
    y1 = reapchannel._session(S, REFS)
    c1 = S.get("ck")
    S["safari"] = True
    reapchannel._close(S)                                        # (a 403 on the default player: the Safari retry)
    st["mid"] = (c1, os.path.exists(c1 or ""), y1.rec["closed"])
    y2 = reapchannel._session(S, REFS)
    c2 = S.get("ck")
    reapchannel._close(S)                                        # (the run's finally)
    st["end"] = (c2, c2 != c1, y2.rec["closed"], S.get("ck"), S.get("y"))
end_ = st.get("end") or (None, False, False, "?", "?")
ok(st.get("mid") and st["mid"][0] and not st["mid"][1] and st["mid"][2] and end_[1] and end_[2] and end_[3] is None and end_[4] is None,
   "...the Safari retry's new session gets a new copy; each goes once its session is closed")
verdict("reapchannel fetch session", st, n_min=2)
sweep_by_hand()


def _unreadable(src, tag="copy"):
    raise PermissionError(13, "cookies.txt is held by another program right now (test)")


S_ = {"y": None, "lk": None}
with site_run("reapchannel, cookies.txt unreadable", (reapchannel, "ROOT", HOME), (CC, "copy", _unreadable)) as st:
    st["o"] = reapchannel._ydl_opts(os.path.join(REFS, "v0_tmp.%(ext)s"), S_)
ok(st.get("err") is None and "cookiefile" not in (st.get("o") or {"cookiefile": 1}) and S_.get("ck") is None and not names(),
   "reapchannel: a cookies.txt that cannot be read right now - the session goes on without the login, no error (as the Niche "
   f"Finder's helper did before){' -- ' + repr(st.get('err')) if st.get('err') else ''}")

print("7i. gta6 pack: the member's cookies.txt reaches yt-dlp as a copy (it wrote its jar back into the member's file before)")
MEDIA = os.path.join(TMP, "media")
os.makedirs(MEDIA)
PO = {"name": "trailer1", "id": "QdBZY2fkU-0"}
with site_run("gta6 pack (cookies.txt)", (gta6, "MEDIA_D", MEDIA), (gta6, "_height", lambda p: 1080)) as st:
    opts = gta6._pack_opts(PO, 1080, HOME_CK)
    gta6._pack_get(FAKE_YTDLP, opts, PO, lambda *a, **k: None)   # (no argument says whose file the options name)
    st["marker"] = opts.get("cookiefile")
verdict("gta6 pack (cookies.txt)", st)
ok(st.get("marker") == HOME_CK and os.path.exists(os.path.join(MEDIA, "trailer1.mp4")),
   "...the options still name the member's file (its age-wall logic reads them), only yt-dlp gets the copy; the video came")
sweep_by_hand()
open(ENV, "w", encoding="utf-8").write("YTA_PROXY=http://alice:fakeSitesPassw0rd@127.0.0.1:9311   # login:Lspare\n")
with site_run("gta6 pack (a lane's own login)", (gta6, "MEDIA_D", MEDIA), (gta6, "_height", lambda p: 1080)) as st:
    opts = gta6._pack_opts(dict(PO, name="trailer2"), 1080, HOME_CK)     # netproxy.apply: the lane's own login in its place
    gta6._pack_get(FAKE_YTDLP, opts, dict(PO, name="trailer2"), lambda *a, **k: None)
    st["src"] = LOG["made"][-1]["src"]
    CC.drop_all()                                                # (this thread's lane copy: at exit)
verdict("gta6 pack (a lane's own login)", st)
ok(st.get("src") == os.path.abspath(LANE_CK), "...the lane's own login (with_lane_login's copy) - not swapped again")
open(ENV, "w", encoding="utf-8").write("")
sweep_by_hand()
os.rename(HOME_CK, HOME_CK + ".off")
try:
    with site_run("gta6 pack (no cookies.txt)", (gta6, "MEDIA_D", MEDIA), (gta6, "_height", lambda p: 1080)) as st:
        opts = gta6._pack_opts(dict(PO, name="trailer3"), 1080, HOME_CK)
        gta6._pack_get(FAKE_YTDLP, opts, dict(PO, name="trailer3"), lambda *a, **k: None)
finally:
    os.rename(HOME_CK + ".off", HOME_CK)
verdict("gta6 pack (no cookies.txt)", st, want_login=False)
ok(not any(r["ck"] for r in st["ydls"]), "...no cookies.txt: no cookie file at all")
sweep_by_hand()

print("7j. netproxy._yt_check: the lane login's copy of its own, dropped once the YoutubeDL is closed")
with site_run("netproxy._yt_check") as st:
    st["h"] = netproxy._yt_check("", LANE_CK)
verdict("netproxy._yt_check", st)
ok(st.get("h") == 1080, "...the check really ran (the best height it was offered)")
sweep_by_hand()

print("7k. tools/fetch_sections.py (a tool run by path): its copy of cookies.txt goes at the end of the run")
FSROOT = os.path.join(TMP, "fsroot")                             # the tool's own folder for this run: its ROOT holds a FAKE cookies.txt
os.makedirs(os.path.join(FSROOT, "tools"))
FS_TOOL = os.path.join(FSROOT, "tools", "fetch_sections.py")
with open(os.path.join(ROOT, "tools", "fetch_sections.py"), encoding="utf-8") as fi, open(FS_TOOL, "w", encoding="utf-8") as fo:
    fo.write(fi.read())
FS_CK = os.path.join(FSROOT, "cookies.txt")
open(FS_CK, "w", encoding="utf-8").write(FAKE.format("fake-sections-login"))
FS0 = open(FS_CK, "rb").read()
FS_OUT = os.path.join(TMP, "sections")
argv0, path0 = sys.argv[:], sys.path[:]
with site_run("tools/fetch_sections.py", NOSLEEP, (ytrange, "section_opts", lambda o_: o_)) as st:
    sys.argv = [FS_TOOL, FS_OUT, f"{VID}:sec1:1:4", "AAAAAAAAAA2:sec2:5:9"]
    try:
        runpy.run_path(FS_TOOL, run_name="__main__")
    finally:
        sys.argv, sys.path[:] = argv0, path0
verdict("tools/fetch_sections.py", st, n_min=2, srcs=(os.path.abspath(FS_CK),))
ok(sorted(f for f in os.listdir(FS_OUT) if f.endswith(".mp4")) == ["sec1.mp4", "sec2.mp4"] and open(FS_CK, "rb").read() == FS0
   and len({r["ck"] for r in st["ydls"]}) == 1,
   "...the sections really came, both on ONE copy; the tool's own cookies.txt never written")
sweep_by_hand()

print("7l. studio.fetch's own YouTube call (a search with the real options): the run's shared copy, gone at the run's end")
fetch._RUNS["n"] = 1                                             # inside a fetch run (fetch.fetch counts itself in)
with site_run("fetch._yt_search") as st:
    st["hits"] = fetch._yt_search("a made-up search", limit=3)
    st["mid"] = [r["ck"] for r in LOG["made"][st["m0"]:]]
    st["there"] = bool(st["mid"]) and all(p and os.path.isfile(p) for p in st["mid"])
    fetch._copies_done()                                         # (the run's end)
runs_left = fetch._RUNS["n"]
fetch._RUNS["n"] = 0
verdict("fetch._yt_search", st, srcs=(os.path.abspath(CK),))
ok(len(st.get("hits") or []) == 3 and st.get("there") and runs_left == 0 and open(CK, "rb").read() == HOME0
   and all(re.fullmatch(rf"yta_cookies_fetch_{ME}_0_[0-9a-f]{{8}}\.txt", os.path.basename(p or "")) for p in st.get("mid") or [""]),
   f"...the search really ran ({len(st.get('hits') or [])} hits) on the run's copy of cookies.txt (yta_cookies_fetch_<pid>_0_<hex>.txt), "
   f"still there after its YoutubeDL closed - the run's end dropped it; fetch's cookies.txt never written")
sweep_by_hand()

print("7m. the other long-session readers: shorts.search, Shorts reverse's read, the GTA 6 official-uploads check")
from studio import shorts_reverse                                # noqa: E402
seen7.clear()
os.makedirs(os.path.join(TMP, "rev"))


def other_readers():
    try:
        shorts.search("a made-up search", 3)                     # (studio.shorts' helper, in the YoutubeDL's own options)
        info_, _f = shorts_reverse._ydl(f"https://www.youtube.com/watch?v={VID}", os.path.join(TMP, "rev", "ref"), info_only=True)
        ups_ = gta6._watch_read("UCfakefakefakefakefakefa")      # (the Script Reaper's _ydl_base)
        seen7.update(info=bool(info_), ups=len(ups_))
    except BaseException as e:                                   # noqa: BLE001 - reported by the check below
        seen7["err"] = repr(e)


with site_run("shorts.search / shorts_reverse / gta6 watch", (shorts, "ROOT", HOME), (scripter, "ROOT", HOME)) as st:
    th = threading.Thread(target=other_readers)
    th.start(); th.join()
verdict("shorts.search / shorts_reverse / gta6 watch", st, n_min=3)
ok(not seen7.get("err") and seen7.get("info") and seen7.get("ups") == 3 and len(st["ydls"]) == 3
   and len({r["ck"] for r in st["ydls"]}) == 2 and all(r["src"] == os.path.abspath(HOME_CK) for r in st["ydls"]),
   f"...each one really ran, on this thread's two copies (studio.shorts' helper, the Script Reaper's) - both gone when the thread "
   f"ended {seen7.get('err') or ''}")
sweep_by_hand()

print("7n. studio.ytdeps' signed-out test lookup: the lane login's copy made for its options goes at once")
from studio import ytdeps                                        # noqa: E402
open(ENV, "w", encoding="utf-8").write("YTA_PROXY=http://alice:fakeSitesPassw0rd@127.0.0.1:9311   # login:Lspare\n")
seen7.clear()
real_wll = netproxy.with_lane_login


def noting_wll(o_):
    r_ = real_wll(o_)
    seen7.setdefault("wll", []).append((r_.get("cookiefile"), os.path.isfile(r_.get("cookiefile") or "")))
    return r_


with site_run("ytdeps.canary_opts", (netproxy, "with_lane_login", noting_wll)) as st:
    st["o"] = ytdeps.canary_opts()
    st["names"] = names()
open(ENV, "w", encoding="utf-8").write("")
wll_ = seen7.get("wll") or [(None, False)]
ok(st.get("err") is None and isinstance(st.get("o"), dict) and not ({"cookiefile", "proxy", "logger"} & set(st["o"]))
   and st["o"].get("format") == fetch._FAST_FMT and len(wll_) == 1 and bool(wll_[0][0]) and wll_[0][1]
   and CC.source(wll_[0][0]) is None and st.get("names") == [],
   f"a PC whose first proxy has its own login: the options of the signed-out test lookup carry no login, and the temp copy of "
   f"that login netproxy.apply made for them is gone at once - it used to stay for the whole check ({st.get('names')}) "
   f"{st.get('err') or ''}")
sweep_by_hand()

print("7o. a PC whose FIRST saved proxy has its own YouTube login (an AdsPower download account): the same readers - outside "
      "every lane and on one - hand yt-dlp THAT login's copy and make no copy of cookies.txt for nothing; on a lane without a "
      "login of its own the copy of cookies.txt is made ON that lane and carried")
from studio import clipper, nichecomments, user_styles           # noqa: E402
open(ENV, "w", encoding="utf-8").write("YTA_PROXY=http://alice:fakeSitesPassw0rd@127.0.0.1:9311   # login:Lspare\n"
                                        "YTA_PROXIES=http://bob:fakeSitesPassw0rd@127.0.0.1:9312\n")


def ride(i):
    """the readers' lane blocks (netproxy.light / run_lane, the Niche Finder's _route) ride lane i: 0 = the first proxy, WITH its
    own login (where light() lands when no other lane is free; a call outside every lane goes through it too), 1 = the second
    one, WITHOUT a login of its own - while the first proxy has one (the copy must be asked for on the lane, not before it)"""
    on = lambda *a, **k: netproxy.using(netproxy.lanes()[i])     # noqa: E731
    return [(netproxy, "light", on), (netproxy, "run_lane", on), (nichefinder, "_route", on if i else nullctx)]


def in_thread(fn):
    """fn in a worker thread of its own (the studio's job threads): its long-session copies go when it ends; its error is raised"""
    box_ = {}

    def run_():
        try:
            box_["r"] = fn()
        except BaseException as e:                               # noqa: BLE001 - raised again below (site_run notes it)
            box_["e"] = e
    th_ = threading.Thread(target=run_)
    th_.start(); th_.join()
    if "e" in box_:
        raise box_["e"]
    return box_.get("r")


def lane_only(label, st_, n_min=1):
    """on the lane with its own login: every YoutubeDL got a copy of THAT login, and no copy of cookies.txt was made at all"""
    made_ = [(t, os.path.basename(s_)) for _p, t, s_ in st_.get("new") or []]
    srcs_ = {r["src"] for r in st_.get("ydls") or [] if r["ck"]}
    ok(st_.get("err") is None and len(st_.get("ydls") or []) >= n_min and bool(made_) and all(t == "lane" for t, _s in made_)
       and srcs_ == {os.path.abspath(LANE_CK)},
       f"...{label}: every YoutubeDL carried the lane's own login, and no copy of cookies.txt was made for it ({made_})")


def home_on_lane(label, st_, src=None):
    """on the lane WITHOUT a login of its own (the first proxy has one): the copy of cookies.txt is made there and carried"""
    src = os.path.abspath(src or HOME_CK)
    made_ = [(t, s_ == src) for _p, t, s_ in st_.get("new") or []]
    ok(st_.get("err") is None and bool(made_) and all(s_ for _t, s_ in made_) and {r["src"] for r in st_.get("ydls") or []} == {src},
       f"...{label}: the copy of cookies.txt is made ON that lane and carried - never a call without the login it had ({made_})")


NFQ = [(nichefinder, "_check_block", lambda *a, **k: None), (nichefinder, "_wait", lambda: None), (shorts, "ROOT", HOME)]


def scripter_lane(k):
    scripter.fetch(f"https://www.youtube.com/watch?v=BBBBBBBBBB{1 + k}", with_channel=True)     # (its sources: inside light())
    with netproxy.light("Script Reaper lengths", wait=0):        # (the length / channel-list lookups ask inside light() too)
        SiteYDL(scripter._ydl_base()).close()


for i_ in (0, 1):
    tag_ = ("lane login", "a lane without one")[i_]
    with site_run(f"scripter (7a, {tag_})", (scripter, "ROOT", HOME), *ride(i_)) as st:
        in_thread(lambda: scripter_lane(i_))
    verdict(f"scripter (7a, {tag_})", st, n_min=4)
    (home_on_lane if i_ else lane_only)("a video's sources and the length lookups", st)
    sweep_by_hand()


def shorts_lane():
    for o_ in (netproxy.apply({"quiet": True, "cookiefile": shorts._ydl_cookies()}),     # (shorts.search / _find / the sound fetch)
               netproxy.apply({"quiet": True, "cookiefile": nichefinder._cookiefile()})):  # (the Niche Finder's lists)
        with SiteYDL(o_):
            pass


with site_run("shorts._ydl_cookies / nichefinder._cookiefile (7b, lane login)", (shorts, "ROOT", HOME)) as st:
    in_thread(shorts_lane)
verdict("shorts._ydl_cookies / nichefinder._cookiefile (7b, lane login)", st, n_min=2)
lane_only("studio.shorts' helper and the Niche Finder's", st, n_min=2)
sweep_by_hand()
with site_run("nichefinder._flat_on, a search (7b, lane login)", *NFQ) as st:
    st["n"] = len((in_thread(lambda: nichefinder._flat_on("ytsearch5:a made-up niche", 5)) or {}).get("entries") or [])
verdict("nichefinder._flat_on, a search (7b, lane login)", st, want_login=False)
ok(st.get("n") and st.get("new") == [] and not any(r["ck"] for r in st["ydls"]),
   f"...a flat search goes out with no login at all (bug mwo6h70m) - and the lane's own login is not even copied for it "
   f"({[t for _p, t, _s in st.get('new') or []]})")
sweep_by_hand()
with site_run("nichefinder._flat_on, a channel's list (7b, lane login)", *NFQ) as st:
    in_thread(lambda: nichefinder._flat_on("https://www.youtube.com/channel/UCfakefakefakefakefakefa/videos", 5))
verdict("nichefinder._flat_on, a channel's list (7b, lane login)", st)
lane_only("a channel's list", st)
sweep_by_hand()
SRCP = [(shorts, "ROOT", HOME), (clipper, "PROJ", os.path.join(HOME, "projects")), (progress, "ROOT", HOME),
        (shorts, "_norm_clip", lambda p_, out_: out_ if p_ == out_ else (os.replace(p_, out_), out_)[1]),
        (shorts, "_wh", lambda p_: (1080, 1920)), (shorts, "_dur", lambda p_: 30.0), (shorts, "_has_audio", lambda p_: True)]
with site_run("shorts.source, a YouTube link (7b, lane login)", *SRCP) as st:
    st["got"] = in_thread(lambda: shorts.source("srclane", [f"c1=https://www.youtube.com/shorts/{VID}"], post=False))
verdict("shorts.source, a YouTube link (7b, lane login)", st)
lane_only("a commentary short's YouTube clip", st)
ok(st.get("got") == ["c1"], f"...the clip came ({st.get('got')})")
sweep_by_hand()
with site_run("shorts.source, a TikTok link (7b, lane login)", *SRCP) as st:
    st["got"] = in_thread(lambda: shorts.source("srclane", ["c2=https://www.tiktok.com/@someone/video/7300000000000000001"],
                                                post=False))
verdict("shorts.source, a TikTok link (7b, lane login)", st)
ok(st.get("got") == ["c2"] and [t for _p, t, _s in st.get("new") or []] == ["shorts"]
   and [r["src"] for r in st.get("ydls") or []] == [os.path.abspath(HOME_CK)],
   "...a link the proxy never carries (TikTok: sent direct) keeps this thread's copy of cookies.txt - decided per link, as before")
sweep_by_hand()
NCP = [(nichecomments, "CDIR", os.path.join(TMP, "nc")), (nichecomments, "_Hold", contextlib.nullcontext),
       (nichefinder, "CACHE", os.path.join(TMP, "nfcache")), NOSLEEP] + NFQ
US_IDS = iter(f"nfclone{k}" for k in range(1, 9))
CLONE = [(nichefinder, "fetch_channel", lambda ref, cb=None: {"id": "UCfakefakefakefakefakefa", "name": "Fake channel",
                                                             "videos": [{"id": "BBBBBBBBBB4", "title": "Upload"}]}),
         (nichefinder, "metrics", lambda c: {"outliers": [{"id": "BBBBBBBBBB4", "title": "Upload"}], "kind": "long", "short_outliers": []}),
         (nichefinder, "_handoff_niche", lambda *a, **k: "a made-up niche"), (nichefinder, "_lock", nullctx), (ytlock, "downloading", nullctx),
         (user_styles, "new_request", lambda *a, **k: {"id": next(US_IDS)}), (user_styles, "write", lambda r_: None),
         (user_styles, "path", lambda sid, *p_: os.path.join(TMP, "us", sid, *p_))] + NFQ
for i_ in (0, 1):
    tag_ = ("lane login", "a lane without one")[i_]
    with site_run(f"nichecomments.fetch_comments (7b, {tag_})", *NCP, *ride(i_)) as st:
        st["c"] = in_thread(lambda: nichecomments.fetch_comments(f"BBBBBBBBBB{3 + i_ * 2}", max_n=20))
    verdict(f"nichecomments.fetch_comments (7b, {tag_})", st)
    (home_on_lane if i_ else lane_only)("the comment miner's read", st)
    sweep_by_hand()
    with site_run(f"nichefinder.clone (7b, {tag_})", *CLONE, *ride(i_)) as st:
        st["r"] = in_thread(lambda: nichefinder.clone("@fakechannel"))
    verdict(f"nichefinder.clone (7b, {tag_})", st)
    (home_on_lane if i_ else lane_only)("Clone this style's reference download", st)
    ok((st.get("r") or {}).get("status") == "waiting", f"...the reference video came ({(st.get('r') or {}).get('detail')})")
    sweep_by_hand()


def voices_lane():
    y_ = voices._yt_session()
    mid_ = (voices._YT_S.get("ck"), CC.source(y_.rec["ck"] or ""))
    voices._yt_close()
    return mid_


def reaper_lane():
    S2 = {"y": None, "lk": None}
    with netproxy.light("Video Reaper channel fetch", wait=60):  # (the whole fetch runs on ONE lane: reapchannel.fetch)
        y_ = reapchannel._session(S2, REFS)
        mid_ = (S2.get("ck"), CC.source(y_.rec["ck"] or ""))
        reapchannel._close(S2)
    return mid_


for i_ in (0, 1):
    tag_ = ("lane login", "a lane without one")[i_]
    with site_run(f"voices session (7d, {tag_})", (voices, "ROOT", HOME), *ride(i_)) as st:
        st["mid"] = in_thread(voices_lane)
    verdict(f"voices session (7d, {tag_})", st)
    (home_on_lane if i_ else lane_only)("a voice download's session", st)
    ok(bool(st.get("mid")) and (st["mid"][0] is None) == (i_ == 0),
       f"...the session holds a copy of cookies.txt of its own only where it carries it ({st.get('mid')})")
    sweep_by_hand()
    with site_run(f"reapchannel fetch session (7h, {tag_})", (reapchannel, "ROOT", HOME), *ride(i_)) as st:
        st["mid"] = in_thread(reaper_lane)
    verdict(f"reapchannel fetch session (7h, {tag_})", st)
    (home_on_lane if i_ else lane_only)("the Video Reaper's fetch session", st)
    sweep_by_hand()
    with site_run(f"tools/fetch_sections.py (7k, {tag_})", NOSLEEP, (ytrange, "section_opts", lambda o_: o_), *ride(i_)) as st:
        sys.argv = [FS_TOOL, FS_OUT, f"{VID}:sec{3 + 2 * i_}:1:4", f"AAAAAAAAAA2:sec{4 + 2 * i_}:5:9"]
        try:
            runpy.run_path(FS_TOOL, run_name="__main__")
        finally:
            sys.argv, sys.path[:] = argv0, path0
        CC.drop_all()                                            # (the tool's own exit: its thread's copy of a lane login goes)
    verdict(f"tools/fetch_sections.py (7k, {tag_})", st, n_min=2, srcs=(os.path.abspath(FS_CK), os.path.abspath(LANE_CK)))
    if i_:
        home_on_lane("the preview sections", st, src=FS_CK)
    else:
        lane_only("the preview sections", st, n_min=2)
    sweep_by_hand()


def other_lane():
    shorts.search("a made-up search", 3)
    shorts_reverse._ydl(f"https://www.youtube.com/watch?v={VID}", os.path.join(TMP, "rev", "ref_lane"), info_only=True)
    gta6._watch_read("UCfakefakefakefakefakefa")


with site_run("shorts.search / shorts_reverse / gta6 watch (7m, lane login)", (shorts, "ROOT", HOME), (scripter, "ROOT", HOME),
              *ride(0)) as st:
    in_thread(other_lane)
verdict("shorts.search / shorts_reverse / gta6 watch (7m, lane login)", st, n_min=3)
lane_only("the other long-session readers", st, n_min=3)
sweep_by_hand()
with site_run("shorts_reverse (7m, a lane without one)", (shorts, "ROOT", HOME), *ride(1)) as st:
    in_thread(lambda: shorts_reverse._ydl(f"https://www.youtube.com/watch?v={VID}", os.path.join(TMP, "rev", "ref_lane2"),
                                          info_only=True))
verdict("shorts_reverse (7m, a lane without one)", st)
home_on_lane("Shorts reverse's read (light() hands it the lane without a login)", st)
sweep_by_hand()

print("7p. a login taken off while a download still runs on its copy (drop_src): that YoutubeDL writes the copy back when it "
      "closes - the maker's own drop right after the close removes it at once (linkdl._drop, voices._yt_close, reapchannel._close)")
FAKE_YTDLP.YoutubeDL = FakeYDL                                   # (a stand-in that notes nothing: the early drop is the test's own)
CC._retry = no_retry                                             # (no retry, no sweep in between: only the makers' own drops)
p7, roots7 = {}, (linkdl.ROOT, voices.ROOT, reapchannel.ROOT)
linkdl.ROOT = voices.ROOT = reapchannel.ROOT = HOME               # (their cookies.txt: the fake one - never the tool folder's own)
try:
    with netproxy.using(netproxy.lanes()[0]):                    # linkdl on a lane with its own login: this thread's copy of it
        o = linkdl._yt_opts({"quiet": True})
        with FakeYDL(o):
            p7["l_gone"] = o.get("cookiefile") in CC.drop_src(LANE_CK)
        p7["l_back"] = os.path.exists(o.get("cookiefile") or "")
        linkdl._drop(o.get("cookiefile"))
        p7["l_left"] = names()
    open(ENV, "w", encoding="utf-8").write("")                   # (the home internet: the sessions' own copies of cookies.txt)
    with contextlib.redirect_stdout(io.StringIO()):
        voices._yt_session()
        ck_v = voices._YT_S.get("ck")
        p7["v_gone"] = bool(ck_v) and ck_v in CC.drop_src(HOME_CK)   # (that login file replaced while the voice download runs)
        voices._yt_close()
        p7["v_left"] = names()
        S3 = {"y": None, "lk": None}
        reapchannel._session(S3, REFS)
        ck_r = S3.get("ck")
        p7["r_gone"] = bool(ck_r) and ck_r in CC.drop_src(HOME_CK)
        reapchannel._close(S3)
        p7["r_left"] = names()
except Exception as e:                                           # noqa: BLE001 - reported by the checks below
    p7["err"] = repr(e)
finally:
    CC._retry = real_retry
    FAKE_YTDLP.YoutubeDL = SiteYDL
    linkdl.ROOT, voices.ROOT, reapchannel.ROOT = roots7
    open(ENV, "w", encoding="utf-8").write("")
ok(not p7.get("err") and p7.get("l_gone") and p7.get("l_back") and p7.get("l_left") == [],
   f"linkdl: the lane's login taken off mid-download - the copy its YoutubeDL wrote back on closing goes with linkdl's own drop "
   f"after the download, at once ({p7})")
ok(not p7.get("err") and p7.get("v_gone") and p7.get("v_left") == [] and p7.get("r_gone") and p7.get("r_left") == [],
   "...the same for a voice download's session (voices._yt_close) and the Video Reaper's fetch session (reapchannel._close)")
sweep_by_hand()

print("7. the end: nothing left, nothing written")
CC.drop_all()
ok(not names(), f"after every path and the exit's drop: no yta_cookies_* file in the temp folder ({names()})")
ok(all(r["closed"] for r in LOG["made"]) and len(LOG["made"]) >= 25 and not LOG["bad"],
   f"{len(LOG['made'])} YoutubeDLs made, every one closed; no copy removed early, no original handed over {LOG['bad'][:2]}")
ok(all(open(p, "rb").read() == b for p, b in BEFORE.items()), "the member's cookies.txt and the lane's login: never written")
netproxy.check = _check0
if REAL_YTDLP is not None:
    sys.modules["yt_dlp"] = REAL_YTDLP
else:
    sys.modules.pop("yt_dlp", None)
if REAL_YTU is not None:
    sys.modules["yt_dlp.utils"] = REAL_YTU
else:
    sys.modules.pop("yt_dlp.utils", None)


# ---------------------------------------------------------------- 8. What's new
print("8. What's new: the Fix entry, inside the Fix block, in plain words")
with open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8") as fh:
    WN = json.load(fh)
wn_ids = [e.get("id") for e in WN]
is_fix = lambda e: str(e.get("title", "")).startswith(("Fix:", "Fixes:"))     # noqa: E731
k8 = wn_ids.index("2026-11-28-cookie-copies") if "2026-11-28-cookie-copies" in wn_ids else None
f8 = next((i for i, e in enumerate(WN) if is_fix(e)), None)
e8 = WN[k8] if k8 is not None else {}
t8 = json.dumps(e8, ensure_ascii=False)
ok(k8 is not None and wn_ids.count("2026-11-28-cookie-copies") == 1 and len(set(wn_ids)) == len(wn_ids) and is_fix(e8)
   and e8.get("date") == "2026-11-28" and f8 is not None and f8 <= k8 and all(is_fix(x) for x in WN[f8:k8 + 1])
   and k8 + 1 < len(WN) and is_fix(WN[k8 + 1]) and len(e8.get("items") or []) >= 2 and bool(e8.get("try")),
   f"ONE Fix entry (2026-11-28-cookie-copies) inside the Fix block - only Fix entries above it there, never above a release or a "
   f"feature - with its items and a try line (at {k8}, the block starts at {f8})")
ok(all(w in t8 for w in ("temporary cop", "cookies.txt", "after every run", "crash", "temp folder", "never rewritten"))
   and "only the studio's own copies" in t8
   and not any(x in t8 for x in (".py", "studio.", "cookiecopy", "yta_cookies", "atexit", "%TEMP%", "YoutubeDL", "yt-dlp", "yt_dlp",
                                 "M-04", "python -m", "/api/")),
   "plain words: what changes for the member (a temporary copy, removed after every run and after a crash, only the studio's own "
   "copies, their cookies.txt never rewritten) - no file, code or report names")


def _writable_again(fn, path, exc):                              # (a read-only test file: Windows removes it once writable)
    with contextlib.suppress(OSError):
        os.chmod(path, stat.S_IREAD | stat.S_IWRITE)
        fn(path)


for j in list(JUNCTIONS):                                        # (a junction left by a check that failed: the link only, never
    unlink_junction(j)                                           #  what it points to - before the folder goes)
if not any(os.path.lexists(j) for j in JUNCTIONS):
    try:
        shutil.rmtree(TMP, onexc=_writable_again)
    except TypeError:                                            # (Python before 3.12)
        shutil.rmtree(TMP, onerror=_writable_again)
    except OSError:
        pass
print(f"\n{'ALL OK' if not BAD else 'FAILED ' + str(len(BAD)) + ' of'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
