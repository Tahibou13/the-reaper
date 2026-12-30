"""studio.fetch with a YouTube login SOURCE that fails (handoff 2026-11-12, the builder's GTA 5 training video, 2026-11-11): with no
cookies.txt the search uses Chrome's cookies, and while Chrome is open yt-dlp cannot copy its cookie database - every search failed
"Could not copy Chrome cookie database" and every shot became a card. Now the search runs once more WITHOUT the login, says so once,
and the rest of the run leaves that source out; a lookup whose login try breaks keeps the plain try's own answer.
No network: yt_dlp.YoutubeDL is faked.

  .venv\\Scripts\\python.exe tools\\fetch_login_fallback_selftest.py   -> "ALL OK (N checks)" or the failed checks
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, io, os, shutil, sys, tempfile  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import yt_dlp  # noqa: E402
from studio import fetch as F  # noqa: E402

N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(("  ok   " if cond else "  FAIL ") + what)


CALLS = []


class FakeYDL:
    def __init__(self, opts):
        self.o = dict(opts)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def extract_info(self, url, download=False, process=True):
        CALLS.append({"browser": "cookiesfrombrowser" in self.o, "file": "cookiefile" in self.o, "url": url})
        if "cookiesfrombrowser" in self.o:
            raise yt_dlp.utils.DownloadError("ERROR: Could not copy Chrome cookie database. See https://github.com/yt-dlp/yt-dlp/issues/7271")
        if "watch?v=" in url:
            if MODE["lookup"] == "bot":
                raise yt_dlp.utils.DownloadError("ERROR: [youtube] abc: Sign in to confirm you're not a bot")
            return {"url": "https://example.invalid/v.mp4", "id": "abc"}
        return {"entries": [{"id": "abcdefghijk", "title": "a hit", "duration": 120}]}


MODE = {"lookup": "ok"}
real = yt_dlp.YoutubeDL
saved = (F.COOKIES_BROWSER, F.COOKIES_TXT, dict(F._LOGIN_BAD))
cwd0, real_lc0 = os.getcwd(), F.netproxy.lane_cookies
TMPD = None
try:
    TMPD = tempfile.mkdtemp(prefix="yta_loginfb_")
    os.chdir(TMPD)                                      # no cookies.txt in the cwd (_yt_base's fallback) - whatever this PC has
    F.netproxy.lane_cookies = lambda: ""                # no saved proxy with its own login (this PC's .env)
    yt_dlp.YoutubeDL = FakeYDL
    F.COOKIES_BROWSER = "chrome"
    F.COOKIES_TXT = os.path.join(ROOT, "no_such_cookies_for_the_test.txt")      # no cookies.txt: Chrome's login is the source
    F._LOGIN_BAD.clear()
    print("1. a search while Chrome keeps its cookie database locked:")
    base = F._yt_base()
    ok("cookiesfrombrowser" in base, "with no cookies.txt the search would use Chrome's login (as before)")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        hits = F._yt_search("GTA 5 Mount Gordo", limit=4)
    said = out.getvalue()
    ok(hits and hits[0]["id"] == "abcdefghijk", f"the search still answers: once more WITHOUT the login ({len(hits)} hit)")
    ok([c["browser"] for c in CALLS] == [True, False], f"one try with Chrome's login, one without ({CALLS})")
    ok("Chrome's YouTube login could not be read" in said and "close Chrome" in said, "...said once, in plain words")
    CALLS.clear(); out = io.StringIO()
    with contextlib.redirect_stdout(out):
        F._yt_search("GTA 5 peyote", limit=4)
    ok([c["browser"] for c in CALLS] == [False] and "could not be read" not in out.getvalue(),
       "the next search leaves the broken login out at once - no failed try, nothing said again")
    ok("cookiesfrombrowser" not in F._yt_base(), "...for the rest of the run (_yt_base)")

    print("2. a lookup whose login try breaks keeps the plain try's own answer:")
    F._LOGIN_BAD.clear(); CALLS.clear(); F._LOOK.clear(); F._NOHD.clear()
    MODE["lookup"] = "bot"
    err = None
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            F._lookup("abc")
        except Exception as e:                       # noqa: BLE001
            err = e
    ok(err is not None and ("bot" in str(err).lower() or type(err).__name__ == "BotCheck") and "cookie database" not in str(err),
       f"the bot check the plain try met is reported - never 'Could not copy Chrome cookie database' ({type(err).__name__}: {str(err)[:80]})")
    ok("browser" in F._LOGIN_BAD, "...and the broken login is left out from then on")

    print("3. a failure that is not the login is not swallowed:")
    class Boom(FakeYDL):
        def extract_info(self, url, download=False, process=True):
            raise yt_dlp.utils.DownloadError("ERROR: HTTP Error 429: Too Many Requests")
    yt_dlp.YoutubeDL = Boom
    F._LOGIN_BAD.clear()
    try:
        F._yt_search("x", limit=2); raised = False
    except Exception as e:                           # noqa: BLE001
        raised = "429" in str(e)
    ok(raised and not F._LOGIN_BAD, "a 429 still raises as before, and no login source is blamed")

    print("4. the search's own words never read as a broken login (review):")
    class Slow(FakeYDL):
        def extract_info(self, url, download=False, process=True):
            raise yt_dlp.utils.DownloadError('ERROR: query "enigma machine decrypt cookie jar" page 1: Unable to download API page: timed out')
    yt_dlp.YoutubeDL = Slow
    F._LOGIN_BAD.clear()
    try:
        F._yt_search("enigma machine decrypt cookie jar", limit=2); raised = False
    except Exception:                                # noqa: BLE001
        raised = True
    ok(raised and not F._LOGIN_BAD, "a timeout on a query with 'decrypt' / 'cookie jar' in it: raised as before, the login kept")
    ok(not F._login_failed("This video contains content from Edge Music, who has blocked it")
       and F._login_failed("ERROR: Failed to decrypt with DPAPI") and F._login_failed("Unable to get key for cookie decryption")
       and F._login_failed("ERROR: ERROR: could not find local state file") and F._login_failed("ERROR: invalid key"),
       "only yt-dlp's own login-source messages count (Chrome's key on Windows too; 'Edge Music ... blocked' is no login failure)")
    ok(not F._login_failed('ERROR: [youtube:search_url] query ""failed to decrypt" ransomware" page 1: Unable to download API page: timed out')
       and not F._login_failed('ERROR: [youtube:search_url] query "chrome "could not copy chrome cookie database" fix" page 1: HTTP Error 429'),
       "a query WITH quotes in it never reads as a broken login either")
    ok(F._login_failed("\x1b[0;31mERROR:\x1b[0m \x1b[0;31mERROR:\x1b[0m invalid key")
       and not F._login_failed('ERROR: [youtube:search_url] query "invalid key" page 1: x'),
       "yt-dlp's coloured 'ERROR:' (a run by hand in a console) is read too - a query 'invalid key' is not")

    print("5. a proxy lane's own broken login file never switches the HOME login off (review):")
    yt_dlp.YoutubeDL = FakeYDL
    F._LOGIN_BAD.clear()
    real_lc = F.netproxy.lane_cookies
    lane_file = os.path.join(os.getcwd(), "lane2_cookies.txt")
    open(lane_file, "w").write("# Netscape HTTP Cookie File\n")
    real_wll = F.netproxy.with_lane_login
    try:
        F.netproxy.lane_cookies = lambda: lane_file
        F.netproxy.with_lane_login = lambda o: {"cookiefile": os.path.join(os.getcwd(), "yta_cookies_lane_copy.txt")}
        ok("cookiefile" in F._yt_base(), "a lane with its own login file: used (as before)")
        with contextlib.redirect_stdout(io.StringIO()) as o5:
            F._login_bad({"cookiefile": "C:/tmp/yta_cookies_fetch_1_lane2_cookies.txt"},
                         Exception("does not look like a Netscape format cookies file"))
        ok("cookiefile" not in F._yt_base(), "...once it failed: left out for that lane (after netproxy.apply put it back)")
    finally:
        F.netproxy.lane_cookies = real_lc
        F.netproxy.with_lane_login = real_wll
    ok([k for k in F._LOGIN_BAD] == [f"lane:{F._lid()}"] and "proxy's own YouTube login file" in o5.getvalue(),
       f"recorded for that lane only ({list(F._LOGIN_BAD)}) - the home cookies.txt stays in use")
finally:
    os.chdir(cwd0); F.netproxy.lane_cookies = real_lc0
    if TMPD:
        shutil.rmtree(TMPD, ignore_errors=True)
    for f in glob.glob(os.path.join(tempfile.gettempdir(), f"yta_cookies_fetch_{os.getpid()}_*")):   # _yt_base's copies of this run
        os.remove(f)
    yt_dlp.YoutubeDL = real
    F.COOKIES_BROWSER, F.COOKIES_TXT = saved[0], saved[1]
    F._LOGIN_BAD.clear(); F._LOGIN_BAD.update(saved[2])

print(f"\n{'ALL OK' if not N['bad'] else 'FAILED ' + str(N['bad']) + ' of'} ({N['ok'] + N['bad']} checks)")
sys.exit(1 if N["bad"] else 0)
