"""Offline self-test of GitHub issue #14 (2026-11-12): a YouTube bot check met through ONE download proxy lane rests THAT lane (+ the
lanes on the same YouTube login) for the hour - never every lane - in the Video Reaper / Niche Finder and every other reader of the
Niche Finder's cache/blocked.json; the PC-wide pause stays for the home internet and when no proxy lane is left free.

    python tools/lane_block_selftest.py

No network: fake proxies on 127.0.0.1 that are never dialled (every handshake is marked "works" in netproxy's memory), a fake
YouTube that answers 429 / "not a bot" / a page, a temp .env, .lanes and blocked.json. Every check runs and every failure is listed
(the same file run from a checkout of main shows which behaviour is new: copy it into that checkout's tools/ and run it there)."""
import contextlib, json, os, shutil, sys, tempfile, threading, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "http_proxy", "HTTP_PROXY",
          "https_proxy", "HTTPS_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
TMP = tempfile.mkdtemp(prefix="lane_block_selftest_")
N, BAD = [0], []
PW = "fakeLaneBlockPassW0rd"                                    # a fake proxy password: never in blocked.json, a message or a log


def ok(cond, what):
    N[0] += 1
    print(f"  {'ok  ' if cond else 'FAIL'} {what}", flush=True)
    if not cond:
        BAD.append(what)


@contextlib.contextmanager
def section(title):
    print(title, flush=True)
    try:
        yield
    except BaseException as e:                                  # noqa: BLE001 - (main's modules: a missing name is a failure too)
        N[0] += 1
        BAD.append(f"{title}: {type(e).__name__}: {str(e)[:160]}")
        print(f"  FAIL {title}: {type(e).__name__}: {str(e)[:300]}", flush=True)
        if os.environ.get("YTA_SELFTEST_TRACE"):
            traceback.print_exc()


from studio import netproxy, nichefinder as NF

netproxy.ENV_FILE = os.path.join(TMP, ".env")
netproxy.LANE_DIR = LANES = os.path.join(TMP, ".lanes")
netproxy.HANDOVER_S = 0
os.makedirs(LANES)
HOME = os.path.join(TMP, "cookies.txt")
netproxy.home_cookies = lambda: [HOME]                          # the member's real cookies.txt never counts here
NF.BLOCK_FILE = os.path.join(TMP, "cache", "blocked.json")
NF._wait = lambda: None                                         # (the 4 s gap between two reads: not what is tested)
LOG = []
_log0 = NF._log
NF._log = lambda msg, cb=None: LOG.append(str(msg))
PX = {i: f"http://user{i}:{PW}@127.0.0.1:{9300 + i}" for i in range(1, 5)}


def login(name, sid):
    """a fake spare-account login file in .lanes (LOGIN_INFO + SAPISID: a logged-in Netscape file)"""
    p = os.path.join(LANES, f"cookies_{name}.txt")
    with open(p, "w") as f:
        f.write("# Netscape HTTP Cookie File\n"
                f".youtube.com\tTRUE\t/\tTRUE\t0\tLOGIN_INFO\tfakeLI{sid}\n.youtube.com\tTRUE\t/\tTRUE\t0\tSAPISID\tfakeSAP{sid}\n"
                f".youtube.com\tTRUE\t/\tTRUE\t0\tSID\tfakeSID{sid}\n")
    return p


with open(HOME, "w") as f:
    f.write("# Netscape HTTP Cookie File\n.youtube.com\tTRUE\t/\tTRUE\t0\tSID\tfakeSIDhome000\n"
            ".youtube.com\tTRUE\t/\tTRUE\t0\tLOGIN_INFO\tfakeLIhome000\n")


def env(logins=("a", "b", "c"), n=3, direct=False):
    """the saved proxies (lane n's own login = logins[n-1]: a name; the same name = the same spare account; None = no own login),
    every handshake 'works' (never dialled), blocked.json and every lane lock gone"""
    lines = (["YTA_LANES_DIRECT=1"] if direct else [])
    for i in range(1, n + 1):
        lg = logins[i - 1] if i - 1 < len(logins) else None
        if lg:
            login(f"acct{i}", f"{lg}{lg}{lg}" * 3)              # the same name = the same cookie values = one Google account
        lines.append(f"YTA_PROXIES={PX[i]}" + (f" # login:acct{i}" if lg else ""))
    with open(netproxy.ENV_FILE, "w") as f:
        f.write("\n".join(lines) + "\n")
    netproxy._STATE.clear()
    getattr(netproxy, "_MARKS", {}).clear()                     # (login fingerprints cached by file size + time: files rewritten here)
    for l in netproxy.lanes(every=True):
        if l["proxy"]:
            netproxy._STATE[l["proxy"]] = ("", time.time())     # "works": _check1 never opens a connection
    for lid in list(getattr(netproxy, "_HELD", {})):
        netproxy._free(lid)
    with contextlib.suppress(OSError):
        os.remove(NF.BLOCK_FILE)
    LOG.clear()
    return {l["n"]: l for l in netproxy.lanes()}


def bf():
    try:
        return json.load(open(NF.BLOCK_FILE, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def raises(fn):
    """fn() -> the YtBlocked it raised, else None"""
    try:
        fn()
    except NF.YtBlocked as e:
        return e
    return None


def in_lane(ln, fn):
    with netproxy.using(ln, what="selftest"):
        return fn()


BOT = "ERROR: [youtube] abcdefghijk: Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies"

# ------------------------------------------------------------------ 1
with section("1. a bot check through ONE proxy lane rests that lane only - the other lanes go on"):
    L = env()
    e = in_lane(L[2], lambda: NF._blocked(BOT))
    b = bf()
    ok(not b.get("at"), f"no PC-wide pause in blocked.json ({sorted(b)})")
    ok(L[2]["id"] in (b.get("lanes") or {}), "lane 2 is recorded as resting")
    ok(L[1]["id"] not in (b.get("lanes") or {}) and L[3]["id"] not in (b.get("lanes") or {}), "lanes 1 and 3 are not")
    ok(isinstance(e, NF.YtBlocked) and getattr(e, "lane", None) == 2 and "lane 2" in str(e) and "blocking this PC" not in str(e),
       f"its words name the lane, not the PC: {str(e)[:150]}")
    ok(raises(lambda: in_lane(L[1], NF._check_block)) is None and raises(lambda: in_lane(L[3], NF._check_block)) is None,
       "a job on lane 1 or lane 3 goes on")
    e2 = raises(lambda: in_lane(L[2], NF._check_block))
    ok(e2 is not None and getattr(e2, "lane", None) == 2 and "only that lane rests" in str(e2),
       f"a job on lane 2 stops with that lane's words: {str(e2)[:150]}")
    ok(raises(NF._check_block) is None, "outside every lane (the Niche Finder's own reads): no pause")
    ok(any("lane 2" in x and "other lanes go on" in x for x in LOG), f"the log says so: {LOG[-1:]}")

# ------------------------------------------------------------------ 2
with section("2. the Niche Finder's own reads (first proxy, outside every lane): around a resting first lane"):
    L = env()
    SEEN, ANS = [], {"bot_on": {1}}

    class Resp:
        def __init__(self, code, text):
            self.status_code, self.text, self.url = code, text, "https://www.youtube.com/x"

        def raise_for_status(self):
            if self.status_code >= 400:
                raise RuntimeError(f"HTTP {self.status_code}")

    class FakeSess:
        def get(self, url, timeout=None, proxies=None, **k):
            ln = netproxy.ridden() or {}
            SEEN.append(ln.get("n"))
            if ln.get("n") in ANS["bot_on"]:
                return Resp(429, "")
            return Resp(200, "<html>a channel page</html>")

    NF._lane_kw = lambda url: (FakeSess(), {})
    e = raises(lambda: NF._page("https://www.youtube.com/@somechannel/videos"))
    ok(e is not None and SEEN == [1], f"the 1st read goes through Proxy 1 and meets a 429 ({SEEN})")
    ok(L[1]["id"] in (bf().get("lanes") or {}) and not bf().get("at"), "lane 1 rests, no PC-wide pause")
    SEEN.clear()
    txt = None
    try:
        txt = NF._page("https://www.youtube.com/@somechannel/videos")
    except Exception as ex:                                     # noqa: BLE001
        txt = f"raised {type(ex).__name__}: {str(ex)[:120]}"
    ok(SEEN == [2] and txt == "<html>a channel page</html>",
       f"the next read goes around it, through lane 2 - never into lane 1 again ({SEEN}, {str(txt)[:80]})")
    ok(netproxy._cur() is None, "...and the thread is back outside every lane after it")
    ANS["bot_on"] = {1, 2, 3}
    SEEN.clear()
    raises(lambda: NF._page("https://www.youtube.com/@b/videos"))
    raises(lambda: NF._page("https://www.youtube.com/@c/videos"))
    ok(SEEN == [2, 3], f"lane 2 then lane 3 meet their own 429s - each read went through a lane that did not rest ({SEEN})")
    b = bf()
    ok(bool(b.get("at")), "no proxy lane is left free: the PC-wide pause, as before")
    SEEN.clear()
    e = raises(lambda: NF._page("https://www.youtube.com/@d/videos"))
    ok(e is not None and "blocking this PC" in str(e) and SEEN == [], f"...and not one request more on any lane ({SEEN})")

# ------------------------------------------------------------------ 3
with section("3. the home internet's block stays PC-wide"):
    env(n=0)
    e = NF._blocked(BOT)
    b = bf()
    ok(bool(b.get("at")) and not b.get("lanes"), "no proxy saved: blocked.json holds the PC-wide pause")
    ok("blocking this PC" in str(e) and getattr(e, "lane", None) is None, f"its words: {str(e)[:100]}")
    ok(raises(NF._check_block) is not None, "every YouTube read on this PC waits")
    L = env(direct=True)
    home = next(l for l in netproxy.lanes() if not l["proxy"])
    e = in_lane(home, lambda: NF._blocked(BOT))
    ok(bool(bf().get("at")), "the home internet as a lane (direct on): its block is PC-wide too")

# ------------------------------------------------------------------ 4
with section("4. the lanes on the same YouTube login rest together (stricter than one lane: one login on several IPs)"):
    L = env(logins=("a", "a", "c"))
    in_lane(L[1], lambda: NF._blocked(BOT))
    ls = bf().get("lanes") or {}
    ok(L[1]["id"] in ls and L[2]["id"] in ls and L[3]["id"] not in ls,
       f"lanes 1 and 2 share one spare account: both rest, lane 3 (its own account) does not ({sorted(v['n'] for v in ls.values())})")
    ok(not bf().get("at"), "lane 3 is free: no PC-wide pause")
    L = env(logins=(None, None, "c"))
    in_lane(L[2], lambda: NF._blocked(BOT))
    ls = bf().get("lanes") or {}
    ok(L[1]["id"] in ls and L[2]["id"] in ls and L[3]["id"] not in ls,
       "lanes without a login of their own carry the home cookies.txt: they rest together, lane 3 does not")
    # review: NO home cookies.txt and no proxy with a login of its own - each lane reads YouTube anonymously, so one lane's bot check
    # is its IP's alone (resting all of them with it left no lane free: the PC-wide pause of before, issue #14 unfixed for them)
    netproxy.home_cookies = lambda: []
    try:
        L = env(logins=(None, None, None))
        e = in_lane(L[2], lambda: NF._blocked(BOT))
        ls, b = bf().get("lanes") or {}, bf()
        ok(sorted(v["n"] for v in ls.values()) == [2] and not b.get("at") and getattr(e, "lane", None) == 2,
           f"no cookies.txt, no own logins: lane 2 rests alone, no PC-wide pause ({sorted(v['n'] for v in ls.values())}, at={b.get('at')})")
        ok(raises(lambda: in_lane(L[1], NF._check_block)) is None and raises(lambda: in_lane(L[3], NF._check_block)) is None,
           "...lanes 1 and 3 go on")
    finally:
        netproxy.home_cookies = lambda: [HOME]
    L = env()
    in_lane(L[3], lambda: NF._blocked("HTTP 429 (too many requests)", lane=L[3], kin=False))
    ls = bf().get("lanes") or {}
    ok(list(v["n"] for v in ls.values()) == [3], "an anonymous call (a niche feed's own viewer, kin=False): its lane alone")

# ------------------------------------------------------------------ 5
with section("5. the Video Reaper's fetch takes a lane that does not rest"):
    from studio import reapchannel as RC
    L = env()
    in_lane(L[1], lambda: NF._blocked(BOT))
    got = []
    _f0 = RC._fetch
    RC._fetch = lambda *a, **k: got.append((netproxy._cur() or {}).get("n"))
    try:
        RC.fetch("selftest-request")
    finally:
        RC._fetch = _f0
    ok(got and got[0] in (2, 3), f"lane 1 rests: the fetch runs on lane {got[0] if got else None}")
    for l in L.values():                                        # every lane but lane 1 busy (another job): ridden unlocked,
        if l["n"] != 1:                                         # never the resting one
            netproxy._take(l, "another video")
    got.clear()
    RC._fetch = lambda *a, **k: got.append((netproxy._cur() or {}).get("n"))
    try:
        with netproxy.light("Video Reaper channel fetch", wait=0, pick=NF.lane_free):
            got.append((netproxy._cur() or {}).get("n"))
    finally:
        RC._fetch = _f0
        for l in L.values():
            netproxy.release(l)
    ok(got == [2], f"lanes 2 and 3 busy: rides lane 2 unlocked, never resting lane 1 ({got})")
    L = env()
    msg = ""
    try:
        in_lane(L[2], lambda: RC._stop_blocked("selftest-request", None, BOT))
    except SystemExit as ex:
        msg = str(ex)
    ok("lane 2" in msg and "run fetch again now" in msg and "Wait ~1 h" not in msg, f"its stop line: {msg[:160]}")
    ok(not bf().get("at") and L[2]["id"] in (bf().get("lanes") or {}), "only lane 2 rests")

# ------------------------------------------------------------------ 6
with section("6. a rest ends after BLOCK_WAIT; the next write drops it"):
    L = env()
    in_lane(L[2], lambda: NF._blocked(BOT))
    d = bf()
    d["lanes"][L[2]["id"]]["at"] = time.time() - NF.BLOCK_WAIT - 5
    json.dump(d, open(NF.BLOCK_FILE, "w"))
    ok(NF.lane_free(L[2]) and raises(lambda: in_lane(L[2], NF._check_block)) is None, "an hour later lane 2 works again")
    in_lane(L[3], lambda: NF._blocked(BOT))
    ok(L[2]["id"] not in (bf().get("lanes") or {}) and L[3]["id"] in bf()["lanes"], "the old rest is gone from the file")

# ------------------------------------------------------------------ 7
with section("7. every other reader of blocked.json"):
    from studio import aptrack, gta6, linkdl, nichefeed, voices
    L = env()
    in_lane(L[2], lambda: NF._blocked(BOT))
    lf = aptrack.lane_for({"lane": 1})
    ok(lf is not None and lf["n"] != 2, f"Autopilot's 2nd channel (its lane = lane 2): read on lane {lf and lf['n']} this hour")
    ok(gta6._yt_blocked() == "", "the GTA 6 page's note: no PC-wide block while only a lane rests")
    taken = []
    with linkdl._lane("a podcast link (test)", heavy=True):
        taken.append((netproxy._cur() or {}).get("n"))
    ok(taken and taken[0] != 2, f"a Podcast / Stream link download never takes resting lane 2 ({taken})")
    s, _ = nichefeed._session({"id": "selftest", "lane": 1})     # its own lane = lanes()[1] = lane 2 (resting)
    ok(getattr(s, "yta_lane", {}).get("n") == 3, f"a niche feed whose lane rests reads through the next one ({getattr(s, 'yta_lane', {}).get('n')})")
    voices._YT_S["lane"] = L[3]
    ve = voices._yt_error(RuntimeError(BOT))
    ok("lane 3" in str(ve) and "blocking this PC" not in str(ve) and L[3]["id"] in bf().get("lanes", {}),
       f"a voice download on lane 3: its block is lane 3's ({str(ve)[:120]})")
    voices._YT_S["lane"] = None
    L = env()
    e = NF._blocked(BOT, lane=L[1])
    ok(bool(getattr(e, "until", 0)) and abs(e.until - (time.time() + NF.BLOCK_WAIT)) < 60,
       "YtBlocked.until = when that lane's rest ends (Autopilot's dot: that channel waits until then, not longer)")
    for l in (L[1], L[2], L[3]):
        if l["id"] not in (bf().get("lanes") or {}):
            NF._blocked(BOT, lane=l)
    ok(bool(bf().get("at")) and gta6._yt_blocked() != "", "every lane rests: the PC-wide pause and the GTA 6 note, as before")

# ------------------------------------------------------------------ 8
with section("8. no proxy password in blocked.json, a message or the log"):
    L = env()
    e = in_lane(L[1], lambda: NF._blocked(f"Unable to connect to proxy {PX[1]}: {BOT}"))
    raw = open(NF.BLOCK_FILE, encoding="utf-8").read()
    ok(PW not in raw and PW not in str(e) and not any(PW in x for x in LOG), "the password is scrubbed everywhere")

# ------------------------------------------------------------------ 9
with section("9. two writers at once never lose a rest"):
    L = env(logins=("a", "b", "c", "d"), n=4)
    errs = []

    def w(l):
        try:
            for _ in range(5):
                NF._blocked(BOT, lane=l, kin=False)
        except Exception as ex:                                 # noqa: BLE001
            errs.append(ex)
    ts = [threading.Thread(target=w, args=(L[i],)) for i in (1, 2, 3)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    ls = bf().get("lanes") or {}
    ok(not errs and all(L[i]["id"] in ls for i in (1, 2, 3)) and not bf().get("at"),
       f"3 lanes written by 3 threads: all 3 rest, lane 4 free ({sorted(v['n'] for v in ls.values())}, {errs[:1]})")

NF._log = _log0
shutil.rmtree(TMP, ignore_errors=True)
if BAD:
    print(f"FAILED {len(BAD)} of {N[0]} checks:", *BAD, sep="\n  ")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
