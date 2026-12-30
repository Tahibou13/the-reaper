"""Offline self-test of the download-lane test when a video starts (studio/lanecheck.py - the owner's decision 2026-11-28, yta-admin
handoffs/2026-11-22-video-time.md item 1 + the owner's answer 2: test the lanes before the voice-over, NOTIFY when lanes fail - the
bell + the card line -, nudge every member with no proxy lane with the time it would save, and never hold the video).

    python tools/lanecheck_selftest.py     -> "ALL OK (N checks)" or every failed check (exit 1)

No network and nothing of this PC's: a temp .env with fake proxies on 127.0.0.1 that are never dialled - netproxy's own lane test
runs (its real _yt_check), with the IP-check sites, YouTube's answer (yt-dlp's YoutubeDL) and the PC's YouTube lock as stand-ins -,
a temp .lanes, blocked.json, projects/ and Autopilot folder; the background process is never started (its spawn is faked, and the
real one refuses a test's world); this PC's footage pace and graphics card are stand-ins too. The test is LOCKED by default
(2026-12-02: never run for real yet) - B0 proves the lock; from there on this world's temp .env has its switch on
(YTA_LANE_TEST=1): the suite is green WITH the switch on.
  A. no proxy lane: the time 2 lanes would save (this PC's measured pace / the 1-minute rule without an NVIDIA card / no number on
     an NVIDIA PC with nothing measured or for an unknown length), its console line, its log line, its card - only while the video
     is in the making -, said once a video
  B0. LOCKED: no YTA_LANE_TEST line - no background test at a video's start, `run` refuses and says what unlocks it,
     `status` says the lock; the lines (a box's own failed Test, the no-proxy line) need no switch; the env file's line beats
     the environment (as THE BALANCE's switch)
  B. start(): ONE background test - none while one runs, when every verdict is fresh, when YouTube rests the PC or the only lane
     due, nor when it is off (YTA_NO_LANE_PRETEST, a selftest on the tool's own .lanes); a spawn that fails never stops a video;
     the real spawn refuses a test's own world
  C. run(): a fresh verdict is used again, a resting lane and one another job rides are never asked; the YouTube lock is held
     around the YouTube call only (60 s at most - the IP checks run outside it); a busy queue, the PC-wide pause or that lane's
     rest - before the queue or written while the call waited in it - means no call and nothing noted on the box; the first bot
     check rests that lane in blocked.json and nothing more is asked (a lane with no login of its own asked anonymously: it rests
     alone, though a home cookies.txt exists); the home-login refusal and a stale saved login are no bot check; no password
     anywhere
  C2. the hold's deadline (review fx 2026-12-02): a YouTube call that hangs never keeps the lane and the queue - past
     LANE_HOLD_MAX_S the background run writes its record (stop "hung", the box), removes its login copies and ends itself (its end
     a stand-in here; a real child process proves the end: exit code, the lane free, the run's lock gone, the queue's lock stale,
     the process it started - yt-dlp's JavaScript step - ended with it); by hand only a line; a test that ends in time cancels its
     timer, and none is armed while the test waits in the queue
  D. lanes that fail: the bell (Autopilot's notices / alerts) and the card (GET /api/jobs/<id>) name their boxes; the same lanes
     failing on ring once, a lane that newly fails - or a failure after they all passed - rings again; a passing test clears both
  E. the hooks: Autopilot's new run, the page pipeline (before the voice-over), app.status start in a temp world (its LANES TIP
     said once / LANE TEST line, its last line still "<slug> running ..."), netproxy's yt_gate, the pages, the 7 language files,
     the proxies-youtube skill (the lock said), no What's new entry and no Prompt guide line while the test is locked
  F. the chat's lines: LANE TEST (status_line, app.status check right after REQUEST, studio.autopilot status), `status` and `run`
  G. the checker's points (2026-11-28): (a) a bot check rests THAT lane - with any lane on the login its call carried (main's
     rule, nichefinder._kin; review 2026-12-02) - never the PC-wide pause, never NF._blocked (a 1-proxy PC, 2 proxies on one
     spare account), in the Niche Finder's own lane record; the page's own Test writes neither; (b) every proxy failed: a separate
     true line (the chat, the console, the log, the bell, the card - the footage MAY wait for a fresh proxy login, the fetch's
     login wait, or get photos, library clips and cards; "home" when the home internet is a lane too: the footage MAY go through
     it alone, the fetch never reads the test) - and every log line whole in Autopilot's 300-character run log, 1 to 10 boxes
     named, the longest time; (c) the new keys use the UI's own word for "download lanes" in de / nl / pt-BR / es, and each
     language's "may" in the none and the home words, the cards' colour a token with the classic fallback (My videos' note
     keeping the Night look's tinted edge of a warning note); (d) a lane's
     lock only from its YouTube call on - free while its test waits in the queue (a fetch takes it at once - a 1-proxy PC's too),
     kept through the retry; (e) the tip's 2x only where the NVIDIA card really works (the GPU tool's verdict /
     this process's load check, NVENC in studio.enc.order() and not failed this boot, the picture checks not forced onto the
     processor) - 1.3x for a card without its driver or with the processor PyTorch
  H. the tip never loads the whole style catalog (studio.motion: ~4-30 s in a fresh process - a video's start never waits for
     it), yet counts what the ESTIMATE counts: a fresh child reads every built-in style, every style pack (Archive Desk+ through
     Archive Desk's theme, the hidden packs and the Head Cast / Shorts looks as the catalog leaves them out) and a member's own
     styles (finished, hidden, unfinished, a Head Cast look, one with no request, one on a sibling's STYLE) without the catalog -
     then the REAL ESTIMATE (app.status._shot_s, the whole catalog loaded) in the same child is the oracle; the loaded catalog
     when the process has it
  I. ONE story with the suggestions (studio/suggest.py + library/suggest.json "more_lanes", 2026-12-02 - main's own proxy advice:
     the BEFORE YOU PLAN question of a long video, the NEXT STEP question after a slow one - its words kept as main has them):
     one memory (the member's ledger - a temp one here, never this PC's), the same offer once a video - a video whose BEFORE YOU
     PLAN question offered more lanes gets no LANES TIP console line at its start (its log line and card keep the numbers: a batch
     queue only prints that block), a video whose start said the line is not asked more_lanes at its finish (the map's "told") -
     and a no the member gave ends the line everywhere (console, log, both cards); the once-a-video rule is said by the LANES TIP
     line, the proxies-youtube bullet and the "told" mark - the make-video skill keeps main's sentence, untouched; THE BALANCE
     deciding a video's mix (its switch, in this world's .env): no number - Autopilot's run start too, an older one never kept
"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import contextlib, glob, inspect, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time, traceback, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
for k_ in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_NO_LANE_PRETEST", "YTA_LANE_TEST",
           "YTA_BALANCE", "http_proxy", "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
    os.environ.pop(k_, None)                                    # the member's own settings never leak into the dry run
TMP = tempfile.mkdtemp(prefix="lanecheck_selftest_")
os.environ["YTA_AUTOPILOT_DIR"] = os.path.join(TMP, "autopilot")     # Autopilot's dry-run world: never this PC's runs, bell or state
os.makedirs(os.environ["YTA_AUTOPILOT_DIR"])
N, BAD = [0], []
PW = "fakeLaneCheckPassW0rd"                                    # a fake proxy password: never in a verdict, a record or the output
TAB, NL = chr(9), chr(10)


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
    except BaseException as e:                                  # noqa: BLE001 - a crash (a SystemExit, a Stop that leaked) is a failure
        N[0] += 1
        BAD.append(f"{title}: {type(e).__name__}: {str(e)[:160]}")
        print(f"  FAIL {title}: {type(e).__name__}: {str(e)[:300]}", flush=True)
        if os.environ.get("YTA_SELFTEST_TRACE"):
            traceback.print_exc()


def jw(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(o, f)


def jr(p, d=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return d


def rd(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def raises(fn, exc):
    try:
        fn()
    except exc:
        return True
    except BaseException:                                       # noqa: BLE001 - another error is no pass
        return False
    return False


def cookie_file(p, rows):
    """a Netscape cookies file of .youtube.com cookies [(name, value)] - a fake login (no real account anywhere)"""
    with open(p, "w", encoding="utf-8") as f:
        f.write("# Netscape HTTP Cookie File" + NL + "".join(TAB.join([".youtube.com", "TRUE", "/", "TRUE", "0", k, v]) + NL
                                                            for k, v in rows))
    return p


import yt_dlp                                                   # noqa: E402  (its YoutubeDL is swapped below: never a real call)
from studio import netproxy as NP, nichefinder as NF, ytlock as YL, lanecheck as LC     # noqa: E402

REAL_LANES, REAL_SPAWN = NP.LANE_DIR, LC._spawn                 # (compared with / tried in a test's world only - never this PC's)
NP.ENV_FILE = os.path.join(TMP, ".env")
NP.LANE_DIR = os.path.join(TMP, ".lanes")
NP.HANDOVER_S = 0
os.makedirs(NP.LANE_DIR)
HOME = cookie_file(os.path.join(TMP, "cookies.txt"), [("SID", "fakeSIDhome000"), ("LOGIN_INFO", "fakeLIhome000")])
NP.home_cookies = lambda: [HOME]                                # the member's real cookies.txt never counts here
NP._trust = lambda: None                                        # (the system certificate store: not what is tested)
NP.YT_RETRY_S = 0
NF.BLOCK_FILE = os.path.join(TMP, "cache", "blocked.json")
NFLOG, NFB = [], []
NF._log = lambda msg, cb=None: NFLOG.append(str(msg))
_REAL_BLOCKED = NF._blocked


def _blocked_seen(*a, **k):
    """the Niche Finder's block writer, watched: the lane test must never call it (G a - its PC-wide pause)"""
    NFB.append(a[:1])
    return _REAL_BLOCKED(*a, **k)


NF._blocked = _blocked_seen
TESTS = os.path.join(NP.LANE_DIR, "tests.json")
PX = {i: f"http://user{i}:{PW}@127.0.0.1:{9400 + i}" for i in range(1, 11)}    # (up to 10: YTA_MAX_LANES's top - G b)
CALLS, AT_CALL, IPS, YT, SPAWNS, BUSY, ENTER = [], [], [], {}, [], [False], []
QHELD, AT_HELD = [], []                                         # this process's lane locks while a call waits in the queue / at the call
HANG, SEEN_CK = threading.Event(), []                           # (C2: a call that never answers until HANG is set; its login copy)


def who(p):
    m = re.search(r"//([A-Za-z0-9_]+):", p or "")
    return m.group(1) if m else "home"


class FakeLock:
    """the PC's shared YouTube lock (studio.ytlock.YtLock), stand-in: BUSY[0] = another job holds the queue past the wait; ENTER =
    what happened while this call waited in the queue (a pause / a rest written meanwhile); depth = held right now"""
    depth, held = 0, []

    def __init__(self, what=None, wait=None):
        self.wait = wait

    def __enter__(self):
        QHELD.append(sorted(NP._HELD))                          # (what this process holds while the call waits in the queue)
        if BUSY[0]:
            raise YL.Busy("another YouTube job holds this PC's YouTube queue")
        while ENTER:
            ENTER.pop(0)()
        FakeLock.held.append(self.wait)
        FakeLock.depth += 1
        return self

    def __exit__(self, *a):
        FakeLock.depth -= 1
        return False


def fake_ip(p, alive=None):
    """the IP-check sites (never dialled): each proxy shows its own sticky IP - and whether the YouTube lock was held meanwhile"""
    IPS.append((who(p), FakeLock.depth))
    return ("198.51.100.1" if not p else "203.0.113." + who(p)[4:]), 0.05


class FakeYDL:
    """yt-dlp's YoutubeDL inside netproxy's REAL _yt_check (never dialled): YT[user] "bot" = a bot check, "stale" = its saved login
    retired (yt-dlp's warning), "thin" = 360p once (the test asks again), else a 1080p answer; each call notes whether the PC's
    YouTube lock was held, and which lane locks this process held"""

    def __init__(self, o=None):
        self.o = o or {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def extract_info(self, url, download=False, process=False):
        u = who(self.o.get("proxy"))
        CALLS.append(u)
        AT_CALL.append(FakeLock.depth)
        AT_HELD.append(sorted(NP._HELD))
        how = YT.get(u, "ok")
        if how == "hang":                                       # (C2: yt-dlp's node step with no time limit / a trickling proxy)
            ck_ = self.o.get("cookiefile") or ""
            SEEN_CK.append((ck_, bool(ck_) and os.path.exists(ck_)))
            HANG.wait(20)
            return {"formats": [{"height": 1080, "vcodec": "avc1"}]}
        if how == "thin":
            YT[u] = "ok"
            return {"formats": [{"height": 360, "vcodec": "avc1"}]}
        if how == "bot":
            raise RuntimeError("ERROR: [youtube] aqz-KE-bpKQ: Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies")
        if how == "stale":
            self.o["logger"].warning("WARNING: [youtube] The provided YouTube account cookies are no longer valid. They have likely "
                                     "been rotated")
        return {"formats": [{"height": 1080, "vcodec": "avc1"}]}


yt_dlp.YoutubeDL = FakeYDL
NP._ip, NP._yt_alive = fake_ip, (lambda p: True)
YL.YtLock = FakeLock


class FakeProc:
    pid = 424242


def fake_spawn(args, log, env=None, cwd=None):
    """the background run's process: recorded, never started"""
    SPAWNS.append({"args": list(args), "log": log, "env": dict(env or {}), "cwd": cwd})
    return FakeProc()


LC._spawn = fake_spawn


def env(n=4, logins=None, direct=False, lock=False, more=()):
    """n fake proxies on 127.0.0.1 (logins: {lane n: "home" = a copy of the home cookies.txt | a spare account's name}; direct = the
    home internet is a lane too - `direct on`; the lane test's switch ON - YTA_LANE_TEST=1 - unless lock: no line, as on every PC
    today; more = other .env lines), and every lane lock, ride mark, verdict, run record, bell record and blocked.json of the check
    before gone"""
    logins = logins or {}
    lines = (["YTA_LANES_DIRECT=1"] if direct else []) + ([] if lock else ["YTA_LANE_TEST=1"]) + list(more)
    for i in range(1, n + 1):
        lg = logins.get(i)
        if lg == "home":
            shutil.copy(HOME, os.path.join(NP.LANE_DIR, f"cookies_acct{i}.txt"))
        elif lg:
            cookie_file(os.path.join(NP.LANE_DIR, f"cookies_acct{i}.txt"),
                        [("LOGIN_INFO", "fakeLI" + lg * 4), ("SAPISID", "fakeSAP" + lg * 4), ("SID", "fakeSID" + lg * 4)])
        lines.append(f"YTA_PROXIES={PX[i]}" + (f" # login:acct{i}" if lg else ""))
    with open(NP.ENV_FILE, "w", encoding="utf-8") as f:
        f.write(NL.join(lines) + NL)
    NP._STATE.clear()
    getattr(NP, "_MARKS", {}).clear()                           # (login fingerprints are cached by file size + time)
    for lid in list(NP._HELD):
        NP._free(lid)
    for f in os.listdir(NP.LANE_DIR):
        if f.endswith((".lock", ".last")) or f.startswith(("ride_", "pretest")) or f in ("tests.json", "logins.json"):
            with contextlib.suppress(OSError):
                os.remove(os.path.join(NP.LANE_DIR, f))
    with contextlib.suppress(OSError):
        os.remove(NF.BLOCK_FILE)
    del CALLS[:], AT_CALL[:], IPS[:], NFLOG[:], SPAWNS[:], ENTER[:], NFB[:], QHELD[:], AT_HELD[:], SEEN_CK[:]
    YT.clear()
    BUSY[0] = False
    FakeLock.held.clear()
    FakeLock.depth = 0
    return {l["n"]: l for l in NP.lanes()}


from app import status as ST                                     # noqa: E402
from app import jobs as J                                        # noqa: E402
from studio import autopilot as AP                               # noqa: E402

ST.PROJ = J.PROJ = os.path.join(TMP, "projects")
os.makedirs(ST.PROJ)
PACE, NV, GPU = [(1.5, 3)], [False], [True]
ST._pace = lambda skip=(): PACE[0]                              # this PC's minutes a shot (its last finished footage runs): a stand-in
ST._nvidia = lambda: NV[0]                                      # (never nvidia-smi here)
REAL_SHOT = LC._shot_s                                          # (the real one: H)
ST._shot_s = lambda style: (6.0, True)                          # (never the style catalog)
SHOT = [(6.0, True)]
LC._shot_s = lambda style: SHOT[0]                              # (the tip's own lookup: H checks the real one)
REAL_GPU = LC._gpu
LC._gpu = lambda: GPU[0]                                        # the card really works (the real check: G e, on stand-ins - never this PC's)


# ------------------------------------------------------------------ A
with section("A. no download proxy: ONE line with the time 2 download lanes would save on this video"):
    env(n=0)
    ok(not LC._proxy_lanes() and LC._off() == "", "a temp world with no proxy: nothing to test - the feature is on (a test's own .lanes)")
    PACE[0], NV[0] = (1.5, 3), False
    tp = LC.tip(600, "documentary")
    ok(tp.get("shots") == 100 and tp.get("pace") == 1.5 and tp.get("runs") == 3 and tp.get("footage") == 150.0
       and tp.get("gain") == 1.3 and tp.get("saves") == 34.6 and tp.get("lanes") == 2,
       f"no NVIDIA card, 3 videos measured at 1.5 min a shot: a 10-min video = 100 shots, 2.5 h of footage; 2 lanes save ~35 min "
       f"(1.3x: the low end of the measured 1.3-1.6x) ({tp})")
    ln = LC.tip_line(tp)
    ok(ln.startswith("LANES TIP: no download proxy on this PC") and "about 35 min" in ln and "100 shots x 1.5 min a shot" in ln
       and "this PC's last 3 videos" in ln and '"set up my proxy lanes" (the proxies-youtube skill).' in ln
       and "python -m studio.suggest said more_lanes yes | no" in ln and ln.endswith("(their no ends this line for good)."),
       f"its console line: the time, where the number comes from, the words to tell Claude, the skill - and where their answer is "
       f"recorded (the suggestions' more_lanes: one memory) ({ln[:150]}...)")
    ok("This line IS the speed offer of this video" in ln and "never make it a second time for it (a blocked home IP is still said "
       "when it happens)" in ln and "typical" not in ln and tp.get("typical") is False and tp.get("shot_s") == 6.0,
       "...it IS this video's speed offer - never made twice for it; a blocked home IP is still said (the make-video skill's case a)")
    SHOT[0] = (6.0, False)
    tpt = LC.tip(600, "zz-unreadable")
    lnt = LC.tip_line(tpt)
    SHOT[0] = (6.0, True)
    ok(tpt.get("typical") is True and tpt.get("shots") == 100 and tpt.get("saves") == 34.6
       and "; a typical 6 s shot - the style's own length is not known here);" in lnt,
       f"a style whose own shot length cannot be read here: a typical 6 s - and the line says so, as the ESTIMATE does ({lnt[60:230]})")
    PACE[0], NV[0], GPU[0] = (1.0, 5), True, True
    tp = LC.tip(600, None)
    ok(tp.get("gain") == 2.0 and tp.get("saves") == 50.0 and tp.get("nvidia") is True and tp.get("gpu") is True,
       f"an NVIDIA PC whose card really works, measured at 1 min a shot: 2 lanes save half (about 2x, measured) ({tp})")
    GPU[0] = False
    tp = LC.tip(600, None)
    ok(tp.get("gain") == 1.3 and tp.get("saves") == 23.1 and tp.get("nvidia") is True and tp.get("gpu") is False,
       f"(e) the same card without its driver, or with the processor PyTorch: 1.3x - the CPU is the limit there ({tp})")
    GPU[0] = True
    PACE[0], NV[0] = (None, 0), False
    tp = LC.tip(600, None)
    ok(tp.get("pace") == ST.NO_GPU_MIN and tp.get("runs") == 0 and tp.get("saves") == 23.1
       and "about 1 minute a shot without an NVIDIA card" in LC.tip_line(tp),
       "nothing measured, no NVIDIA card: the studio's own 1 minute a shot (app.status NO_GPU_MIN) - and the line says so")
    PACE[0], NV[0] = (None, 0), True
    tp = LC.tip(600, None)
    ln = LC.tip_line(tp)
    ok(tp.get("saves") is None and "nothing measured on this PC yet" in ln and "would save" not in ln,
       "an NVIDIA PC with nothing measured: no number - never a made-up one")
    ok(LC.tip(None, None).get("saves") is None and LC.tip(0, None).get("saves") is None
       and "length is not known yet" in LC.tip_line(LC.tip(None, None)), "an unknown length: no number either")
    keep_pace = ST._pace
    ST._pace = lambda skip=(): 1 / 0                            # (a read that fails: the pace, the card or the style lookup)
    try:
        tpe = LC.tip(600, None)
    finally:
        ST._pace = keep_pace
    lne = LC.tip_line(tpe)
    ok(tpe == {"lanes": 2, "saves": None, "why": "error"} and "length" not in lne and "would save" not in lne
       and "(how much is not known here)" in lne and lne == LC.tip_line({"lanes": 2, "saves": None, "why": "error"})
       and "(how much is not known here)" in LC.tip_line({"lanes": 2, "saves": None}),
       f"a read that failed while the length is known (tip's 'error'): no number and no untrue reason - never 'this video's "
       f"length is not known' (review 2026-12-02) ({lne[:110]})")
    PACE[0], NV[0] = (1.5, 3), False
    j = {"id": "lca1", "slug": "zz-lc-a", "status": "running", "stages": {"fetch": {"status": "pending"}}}
    r = LC.at_start("selftest A", job=j, secs=600, style=None)
    ok((r.get("tip") or {}).get("saves") == 34.6 and r.get("lines") == [LC.tip_line(r["tip"])] and len(r.get("log") or []) == 1
       and "tell Claude: set up my proxy lanes" in r["log"][0] and not r.get("started") and not SPAWNS and not CALLS,
       f"a video starts with no proxy: the tip (the console's line + the log's), nothing tested, nothing started ({r.get('log')})")
    j["lanes_tip"] = r.get("tip")
    ok(LC.card(j) == {"tip": r.get("tip")} and LC.card(dict(j, status="queued")) == {"tip": r.get("tip")},
       "its card carries the tip while it is in the making (My videos: app.jobs view -> index.html lanesNote)")
    ok(all(LC.card(dict(j, status=s_)) is None for s_ in ("error", "interrupted", "cancelled", "waiting", "done", "sent", "returned")),
       "...never on a stopped, interrupted, waiting, finished or sent card ('the video goes on' would not be true there)")
    ok(LC.card(dict(j, stages={"fetch": {"status": "done"}})) is None and LC.card(dict(j, kind="shorts")) is None
       and LC.at_start("x", job=dict(j, stages={"fetch": {"status": "done"}}), secs=600)["lines"] == [],
       "nothing once its footage step is done (a Resume past it), nor for another desk's request")
    r2 = LC.at_start("selftest A again", job=j, secs=600, style=None)
    ok(r2["lines"] == [] and r2["log"] == [] and (r2.get("tip") or {}).get("saves") == 34.6 and not SPAWNS,
       "said once a video: the same video started again (a resume) says nothing new - its card keeps the line")

# ------------------------------------------------------------------ B0
with section("B0. LOCKED: the background test runs only with its one switch on (YTA_LANE_TEST) - the lines need none"):
    L = env(n=2, lock=True)
    T3 = int(time.time()) - 600
    jw(TESTS, {L[1]["id"]: {"ok": False, "verdict": "can't reach the proxy - check the host and the port", "at": T3}})
    r = LC.at_start("B0 locked", job={"status": "running", "stages": {}}, secs=600)
    OUT0 = []
    rec0 = LC.run("B0 by hand", say=OUT0.append)
    sl0 = LC.status_lines()
    ok(LC.locked() and LC.SWITCH == "YTA_LANE_TEST" and not LC.start("locked") and not SPAWNS and rec0 is None and not CALLS
       and not IPS and LC.running() is None and not LC.last_run()
       and any("locked until its real run" in x and "YTA_LANE_TEST=1" in x for x in OUT0),
       f"no YTA_LANE_TEST line (every PC today): LOCKED - a video's start starts no test, `run` refuses and says what unlocks it; "
       f"no call, no IP check, no record ({OUT0[-1:]})")
    ok(not r["started"] and len(r["lines"]) == 1 and r["lines"][0].startswith("LANE TEST: Proxy 1 failed its last lane test")
       and "runs in the background now" not in r["lines"][0] and len(r["log"]) == 2
       and (LC.card({"status": "running"}) or {}).get("bad") == [1] and (LC.bell() or {}).get("proxies") == [1],
       "...a box whose own Test failed is said all the same - the start's LANE TEST line (no 'a new test runs'), the log, the card, "
       "the bell: files only, no network - not part of the lock")
    ok(sl0[0].startswith("LOCKED: the background lane test at a video's start is locked until its real run on the owner's PC")
       and "YTA_LANE_TEST=1" in sl0[0] and any(x.startswith("Proxy 1: FAILED") for x in sl0),
       f"python -m studio.lanecheck status: the lock first, and what unlocks it ({sl0[0][:120]}...)")
    env(n=0, lock=True)
    r = LC.at_start("B0 no proxy", job={"status": "running", "stages": {}}, secs=600)
    ok(len(r["lines"]) == 1 and r["lines"][0].startswith("LANES TIP:") and (r.get("tip") or {}).get("saves") == 34.6,
       "a PC with no proxy gets its LANES TIP line while the test is locked (no network: not part of the lock)")
    env(n=2, lock=True)
    os.environ["YTA_LANE_TEST"] = "1"
    try:
        on_env = not LC.locked()
        with open(NP.ENV_FILE, "a", encoding="utf-8") as f_:
            f_.write("YTA_LANE_TEST=0" + NL)
        off_file = LC.locked()
    finally:
        os.environ.pop("YTA_LANE_TEST", None)
    vals = []
    for v_ in ("on", "yes", "true", "1", "2", "off", ""):
        env(n=2, lock=True, more=[f"YTA_LANE_TEST={v_}"])
        vals.append(LC.locked())
    ok(on_env and off_file and vals == [False, False, False, False, True, True, True],
       f"the environment's YTA_LANE_TEST=1 with no line in the env file: on; the env file's =0 beats it (netproxy._get, as THE "
       f"BALANCE's switch); 1 / true / yes / on unlock it, anything else keeps it locked ({vals})")
    env(n=2)
    ok(not LC.locked() and LC.start("switch on") and len(SPAWNS) == 1,
       "YTA_LANE_TEST=1 in the env file (this suite's world from here on): a video's start starts the test")

# ------------------------------------------------------------------ B
with section("B. start(): the lanes are tested in the background - once, and only when it makes sense"):
    L = env(n=3)
    r = LC.at_start("selftest B", job={"status": "running", "stages": {}}, secs=600)
    sp = SPAWNS[-1] if SPAWNS else {"args": [], "env": {}, "log": "", "cwd": None}
    ok(r["started"] and len(SPAWNS) == 1 and sp["args"][1:6] == ["-u", "-m", "studio.lanecheck", "run", "--why"]
       and sp["env"].get("YTA_DETACHED") == "studio.lanecheck" and os.path.dirname(sp["log"]) == NP.LANE_DIR
       and sp["cwd"] == NP.ROOT and r["lines"] == [] and r["tip"] is None and not CALLS and not IPS,
       "3 proxies, none tested yet: ONE background test started (its own detached process, its log in .lanes) - nothing asked "
       "here, nothing said (nothing failed)")
    ok(LC._lock_take("selftest B") and LC.running() is not None and not LC.start("again") and len(SPAWNS) == 1,
       "a 2nd video start while a test runs: no 2nd test")
    LC._lock_drop()
    ok(LC.running() is None and LC.start("free again") and len(SPAWNS) == 2, "once it has ended, the next video start may test again")
    now = int(time.time())
    jw(TESTS, {l["id"]: {"ok": True, "verdict": "works", "at": now} for l in L.values()})
    ok(not LC.start("fresh") and len(SPAWNS) == 2, "every lane tested in the last hour (any test - the page's Test too): nothing new")
    d = jr(TESTS, {})
    d[L[2]["id"]]["at"] = now - LC.REUSE_S - 60
    jw(TESTS, d)
    ok(LC.start("one old") and len(SPAWNS) == 3, "one verdict over an hour old: tested again")
    jw(NF.BLOCK_FILE, {"at": time.time(), "why": "selftest", "pid": 1})
    ok(not LC.start("pc rests") and len(SPAWNS) == 3, "YouTube rests this PC (blocked.json's PC-wide pause): nothing")
    jw(NF.BLOCK_FILE, {"lanes": {L[2]["id"]: {"at": time.time(), "why": "selftest", "pid": 1, "n": 2}}})
    ok(not LC.start("lane rests") and len(SPAWNS) == 3, "the only lane due rests after a bot check: nothing")
    os.remove(NF.BLOCK_FILE)

    def boom(*a, **k):
        raise OSError("no new process here")
    LC._spawn = boom
    try:
        ok(LC.start("boom") is False, "a spawn that fails: False - never an error, the video goes on")
    finally:
        LC._spawn = fake_spawn
    never = os.path.join(TMP, "never.log")
    ok(LC._own_world() is False and raises(lambda: REAL_SPAWN([sys.executable, "-c", "pass"], never), RuntimeError)
       and not os.path.exists(never),
       "the real spawn refuses a test's own lane folder / proxy list / blocked.json: nothing started, no log - only the tool's own "
       "world starts a background run (a suite that points the lanes elsewhere never tests this PC's proxies)")
    os.environ["YTA_NO_LANE_PRETEST"] = "1"
    try:
        off = (LC._off(), LC.start("off"), LC.at_start("off", job={"status": "running"}, secs=600), LC.card({"status": "running"}),
               LC.bell(), LC.status_line())
    finally:
        os.environ.pop("YTA_NO_LANE_PRETEST", None)
    ok(off == ("env", False, {"lines": [], "log": [], "tip": None, "started": False}, None, None, "") and len(SPAWNS) == 3,
       "YTA_NO_LANE_PRETEST=1: no test, no line, no card, no bell")
    NP.LANE_DIR, own = REAL_LANES, NP.LANE_DIR
    try:
        off = LC._off()                                         # (it reads nothing: the tool's own .lanes is never touched here)
    finally:
        NP.LANE_DIR = own
    ok(off in ("selftest", "worktree"), f"a selftest - or a builder's worktree - on the tool's own .lanes: off, never a real test "
                                        f"from a suite ({off!r})")

# ------------------------------------------------------------------ C
with section("C. run(): every lane the polite way - the queue and blocked.json read again once it is ours; the first bot check stops it"):
    L = env(n=4)
    NP._tests_note([{"key": L[1]["id"], "ok": True, "verdict": "works - YouTube sees 203.0.113.***"}])     # Proxy 1: tested just now
    jw(NF.BLOCK_FILE, {"lanes": {L[2]["id"]: {"at": time.time(), "why": "selftest", "pid": 1, "n": 2}}})  # Proxy 2: rests
    ride = os.path.join(NP.LANE_DIR, f"ride_{os.getpid()}_1.json")                                     # Proxy 3: another job rides it
    jw(ride, {"pid": os.getpid(), "lane": L[3]["id"], "what": "a podcast link download", "since": time.time()})
    OUT = []
    rec = LC.run("selftest C", say=OUT.append) or {}
    ok(CALLS == ["user4"], f"only Proxy 4 was asked - ONE YouTube call, through netproxy's own lane test ({CALLS})")
    ok(rec.get("fresh") == [1] and rec.get("rest") == [2] and rec.get("busy") == [3]
       and [(t["box"], t["ok"]) for t in rec.get("tested") or []] == [(4, True)] and rec.get("stop") == "",
       f"the record: Proxy 1 fresh, 2 resting, 3 another job's, 4 tested ({rec})")
    ok(FakeLock.held == [60] and LC.LOCK_WAIT_S == 60 and AT_CALL == [1],
       f"its YouTube call held the PC's YouTube lock, waited for at most 60 s ({FakeLock.held}, {AT_CALL})")
    ok(("user4", 0) in IPS and ("home", 0) in IPS and all(d_ == 0 for _, d_ in IPS) and FakeLock.depth == 0,
       f"...and only that call: the IP checks ran outside the lock, as the page's Test runs them ({IPS})")
    ok(not NP._HELD and not os.path.exists(os.path.join(NP.LANE_DIR, L[4]["id"] + ".lock")) and os.path.exists(ride),
       "Proxy 4's own lane lock was held for its test and given back; the other job's mark untouched")
    ok(LC.running() is None and LC.last_run().get("tested") == rec.get("tested"),
       "the run's lock is gone, its record kept (.lanes/pretest.json)")
    t_ = NP._tests_read()
    ok((t_.get(L[4]["id"]) or {}).get("ok") is True and PW not in json.dumps(t_) and PW not in NL.join(OUT)
       and PW not in json.dumps(LC.last_run()), "Proxy 4's verdict is on its box (.lanes/tests.json) - no proxy password in it, in the "
                                                "record or in the output")
    L = env(n=2)
    BUSY[0] = True
    try:
        rec = LC.run("selftest busy", say=OUT.append) or {}
    finally:
        BUSY[0] = False
    ok(rec.get("stop") == "queue" and not CALLS and not rec.get("tested") and not NP._HELD and L[1]["id"] not in NP._tests_read()
       and any(u_ == "user1" for u_, _ in IPS),
       "another YouTube job holds this PC's queue past the wait: Proxy 1's IP checks ran, but no YouTube call and nothing noted on "
       "its box - the run ends there (the next video start tries again)")
    L = env(n=2)
    ENTER.append(lambda: jw(NF.BLOCK_FILE, {"at": time.time(), "why": "selftest: written while the call waited", "pid": 1}))
    rec = LC.run("pause while queued", say=OUT.append) or {}
    ok(rec.get("stop") == "pc_rest" and not CALLS and not rec.get("tested") and L[1]["id"] not in NP._tests_read() and not NP._HELD,
       "the PC-wide pause written while the call waited in the queue: blocked.json read again once the queue is ours - not one "
       "request into it, nothing noted, the run ends")
    L = env(n=2)
    ENTER.append(lambda: jw(NF.BLOCK_FILE, {"lanes": {L[1]["id"]: {"at": time.time(), "why": "selftest", "pid": 1, "n": 1}}}))
    rec = LC.run("rest while queued", say=OUT.append) or {}
    ok(rec.get("rest") == [1] and CALLS == ["user2"] and [(t["box"], t["ok"]) for t in rec.get("tested") or []] == [(2, True)]
       and L[1]["id"] not in NP._tests_read() and rec.get("stop") == "",
       f"Proxy 1 began to rest while its call waited: not asked, nothing noted on its box - Proxy 2 is tested as usual ({CALLS})")
    L = env(n=2)
    jw(NF.BLOCK_FILE, {"at": time.time(), "why": "selftest", "pid": 1})
    rec = LC.run("pc rests", say=OUT.append) or {}
    ok(rec.get("stop") == "pc_rest" and not CALLS and not IPS and not rec.get("tested"),
       "YouTube rests this PC before the run: nothing asked, not even an IP check")
    L = env(n=3)
    YT["user1"] = "bot"
    rec = LC.run("bot", say=OUT.append) or {}
    b = jr(NF.BLOCK_FILE, {}) or {}
    ok(CALLS == ["user1"] and rec.get("stop") == "bot" and [(t["box"], t["ok"]) for t in rec.get("tested") or []] == [(1, False)],
       f"Proxy 1 met a bot check: nothing more is asked ({CALLS})")
    ok(L[1]["id"] in (b.get("lanes") or {}) and L[2]["id"] not in (b.get("lanes") or {}) and not b.get("at")
       and not NF.lane_free(L[1]) and NF.lane_free(L[2]) and not NFB and PW not in json.dumps(b),
       "...it rests in blocked.json, its lane alone: the other lanes and the PC go on - the Niche Finder sees it (its lane_free), "
       "never through NF._blocked; no password in the file")
    ok(NP.home_cookies() and len(NF._kin(L[1])) == 3 and list(b.get("lanes") or {}) == [L[1]["id"]] and "kin" not in rec,
       "...its test call carried no login (Proxy 1 has none of its own: netproxy._yt_check asks anonymously) - so it rests alone, "
       "though a home cookies.txt exists and main's rule for a call that carried it (NF._kin) would rest all 3")
    L = env(n=3, logins={1: "home", 2: "spare"})
    YT["user2"] = "stale"
    rec = LC.run("logins", say=OUT.append) or {}
    v = {x: (NP._tests_read().get(L[x]["id"]) or {}).get("verdict", "") for x in (1, 2, 3)}
    ok(CALLS == ["user2", "user3"] and rec.get("stop") == "" and [t["ok"] for t in rec.get("tested") or []] == [False, False, True]
       and not os.path.exists(NF.BLOCK_FILE),
       f"the home account on Proxy 1 (refused, no YouTube call) and a stale saved login on Proxy 2 are no bot check: the run goes "
       f"on, nothing rests ({CALLS})")
    ok("bot check" in v[1] and "robot check" in v[2] and bool(NP._BOT_WORDS.search(v[2])),
       "(their verdicts say 'bot checks' / 'robot check' - a plain word match would have taken them for one)")

# ------------------------------------------------------------------ C2
ENDED = []


def fake_end(code=3):
    """C2: the hung run's end (lanecheck._end_now), a stand-in: what is left at that moment is noted, then the hung call is let go"""
    ENDED.append({"code": code, "rec": jr(os.path.join(NP.LANE_DIR, "pretest.json"), {}) or {},
                  "copies": glob.glob(os.path.join(tempfile.gettempdir(), f"yta_cookies_test_{os.getpid()}_*")),
                  "held": sorted(NP._HELD), "noted": sorted(NP._tests_read()), "depth": FakeLock.depth})
    HANG.set()


CHILD = r'''
import json, os, subprocess, sys, time
sys.path.insert(0, sys.argv[1])
os.chdir(sys.argv[1])
from studio import netproxy as NP, ytlock as YL, lanecheck as LC, procprio
T = sys.argv[2]
NP.ENV_FILE, NP.LANE_DIR = os.path.join(T, ".env"), os.path.join(T, ".lanes")
YL.LOCK, YL.QUEUE = os.path.join(T, "yt.lock"), os.path.join(T, "ytq")
os.makedirs(NP.LANE_DIR, exist_ok=True)
with open(NP.ENV_FILE, "w", encoding="utf-8") as f:
    f.write("YTA_PROXIES=http://childuser:fakechildpw@127.0.0.1:9498\n")
l = [x for x in NP.lanes() if x.get("proxy")][0]
YL.YtLock(wait=10).__enter__()
got = bool(NP._take(l, "selftest child")) and bool(LC._lock_take("selftest child"))
kid = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(90)"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)          # (stands for yt-dlp's hung JavaScript step: node / deno)
end = time.time() + 10
while time.time() < end and len(procprio.tree(os.getpid())) < 2:
    time.sleep(0.1)
time.sleep(1.0)                                            # (a venv's python.exe starts the real one as its own child)
kids = procprio.tree(os.getpid())[1:]
print("HELD " + json.dumps({"lane": l["id"], "pid": os.getpid(), "got": got, "q": open(YL.LOCK).read().strip(), "kid": kid.pid,
                            "kids": kids}), flush=True)
LC._end_now(3)
print("NOT ENDED", flush=True)
'''

with section("C2. the hold's deadline: a hung YouTube call never keeps the lane and the queue - the background run ends itself"):
    keep_h = (LC.LANE_HOLD_MAX_S, LC._detached, LC._end_now)
    other = os.path.join(tempfile.gettempdir(), "yta_cookies_test_999999999_lanecheck_selftest.txt")   # another process's login copy
    try:
        LC.LANE_HOLD_MAX_S, LC._detached, LC._end_now = 0.5, (lambda: True), fake_end
        L = env(n=2, logins={1: "spare"})
        with open(other, "w", encoding="utf-8") as f_:
            f_.write("# not this process's" + NL)
        YT["user1"] = "hang"
        HANG.clear()
        del ENDED[:]
        OUT = []
        t0 = time.time()
        LC.run("C2 hung", say=OUT.append)
        dt = time.time() - t0
        e_ = ENDED[0] if ENDED else {}
        er = e_.get("rec") or {}
        ok(len(ENDED) == 1 and e_.get("code") == 3 and er.get("stop") == "hung" and er.get("hung") == 1 and not er.get("tested")
           and e_.get("held") == [L[1]["id"]] and e_.get("depth") == 1 and dt < 15 and keep_h[0] == 180,
           f"Proxy 1's YouTube call still runs past the hold's deadline ({keep_h[0]} s for real, 0.5 s here) while it holds its lane and "
           f"the PC's YouTube queue: the background run writes its record first (stop 'hung', Proxy 1) and ends itself, code 3 "
           f"({dt:.1f} s; {er.get('stop')!r})")
        ok(bool(SEEN_CK) and SEEN_CK[0][1] and not e_.get("copies") and os.path.exists(other) and L[1]["id"] not in (e_.get("noted") or [])
           and "cookiecopy.drop_all()" in inspect.getsource(LC._cookie_copies_gone),
           "...the lane's login copy netproxy made for that call (studio.cookiecopy.held - M-04's one mechanism) is removed before the "
           "end by cookiecopy's own exit hook (drop_all: its with-block never ends then, and os._exit runs no exit hook), another "
           "process's copy is left alone; nothing is noted on the box - the call never answered")
        ok(any("Proxy 1: not answered - its YouTube call still ran after 3 min" in x for x in OUT)
           and "stopped: Proxy 1 - its YouTube call still ran after 3 min" in LC._run_words(er),
           "...the run's own line and its record say which box and why (`python -m studio.lanecheck status`: LAST RUN)")
        LC._detached = lambda: False
        L = env(n=1)
        YT["user1"] = "hang"
        HANG.clear()
        del ENDED[:]
        said = []

        def say_(s):
            said.append(s)
            if "held the lane for" in s:
                HANG.set()                                      # (the person at the console: here the call answers then)
        rec = LC.run("C2 by hand", say=say_) or {}
        ok(not ENDED and any("Ctrl+C" in s for s in said) and [(t["box"], t["ok"]) for t in rec.get("tested") or []] == [(1, True)]
           and rec.get("stop") == "" and not NP._HELD and FakeLock.depth == 0,
           "by hand (a console run - not the background one): only a line, the person who started it stops it; a call that answers "
           "later is noted as usual and everything is given back")
        LC.LANE_HOLD_MAX_S, LC._detached = 5, (lambda: True)
        TIMERS = []

        class Tm(threading.Timer):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                TIMERS.append(self)
        LC.threading = types.SimpleNamespace(Timer=Tm, Lock=threading.Lock)
        try:
            L = env(n=2)
            t0 = time.time()
            rec = LC.run("C2 in time", say=OUT.append) or {}
            dt = time.time() - t0
            done_ = [t.finished.is_set() for t in TIMERS]
            L = env(n=2)
            BUSY[0] = True
            try:
                LC.run("C2 queue busy", say=OUT.append)
            finally:
                BUSY[0] = False
        finally:
            LC.threading = threading
        ok(len(TIMERS) == 2 and done_ == [True, True] and dt < 5 and not ENDED
           and [(t["box"], t["ok"]) for t in rec.get("tested") or []] == [(1, True), (2, True)],
           f"two lanes tested in time: one timer each, armed once its lane was ours and cancelled as its test ended (never fired); a "
           f"test that never got the queue armed none ({len(TIMERS)} timers, {dt:.2f} s)")
    finally:
        LC.LANE_HOLD_MAX_S, LC._detached, LC._end_now = keep_h
        LC.threading = threading
        HANG.set()
        with contextlib.suppress(OSError):
            os.remove(other)
    CT = os.path.join(TMP, "child")
    os.makedirs(CT)
    p_ = subprocess.run([sys.executable, "-c", CHILD, ROOT, CT], capture_output=True, text=True, encoding="utf-8", errors="replace",
                        cwd=ROOT, timeout=180, env={k: v for k, v in os.environ.items() if k != "YTA_NO_YT_LOCK"})
    hd = next((json.loads(l_[5:]) for l_ in (p_.stdout or "").splitlines() if l_.startswith("HELD ")), {})
    lid_ = hd.get("lane") or "?"
    keep_c = (NP.LANE_DIR, YL.LOCK)
    try:
        NP.LANE_DIR, YL.LOCK = os.path.join(CT, ".lanes"), os.path.join(CT, "yt.lock")
        lane_free = NP.holder(lid_) is None and not os.path.exists(os.path.join(CT, ".lanes", lid_ + ".lock"))
        run_free = LC.running() is None and not os.path.exists(os.path.join(CT, ".lanes", "pretest.lock"))
        q_free = os.path.exists(YL.LOCK) and str(hd.get("q")) == str(hd.get("pid")) and YL._lock_stale()
        last_ = os.path.exists(os.path.join(CT, ".lanes", lid_ + ".last"))
    finally:
        NP.LANE_DIR, YL.LOCK = keep_c
    ok(p_.returncode == 3 and hd.get("got") is True and "NOT ENDED" not in (p_.stdout or "") and lane_free and run_free and q_free
       and last_ and "fakechildpw" not in (p_.stdout or "") + (p_.stderr or ""),
       f"the real end, in a child process that held a lane, the run's lock and the PC's YouTube queue: it ends at once (code 3, "
       f"nothing after it runs) - its lane is free (its .last kept: the handover spacing), the run's lock gone, and the queue's lock "
       f"names a dead process: the next YouTube job takes it (rc={p_.returncode}, {(p_.stderr or '')[-200:]})")
    kids_ = [int(k_) for k_ in (hd.get("kids") or []) if str(k_).isdigit()]
    t_k = time.time()
    while any(LC._alive(k_) for k_ in kids_) and time.time() - t_k < 10:
        time.sleep(0.2)
    left_ = [k_ for k_ in kids_ if LC._alive(k_)]
    for k_ in left_:                                            # (never left behind by this test)
        with contextlib.suppress(OSError):
            os.kill(k_, 15 if os.name == "nt" else 9)
    ok(bool(kids_) and int(hd.get("kid") or 0) in kids_ and not left_,
       f"...and the processes it started (yt-dlp's JavaScript step - a hung node / deno is what hangs the call) are ended with it: "
       f"nothing runs on with nobody waiting for it ({len(kids_)} started, still alive: {left_})")

# ------------------------------------------------------------------ D
with section("D. lanes that fail: the bell and the card name their boxes - one ring a run of failures - and clear by themselves"):
    L = env(n=3)
    T1 = int(time.time()) - 600
    jw(TESTS, {L[1]["id"]: {"ok": True, "verdict": "works", "at": T1},
               L[2]["id"]: {"ok": False, "verdict": "YouTube blocks this proxy too: either use a residential proxy, or ...", "at": T1},
               L[3]["id"]: {"ok": True, "verdict": "works", "at": T1}})
    bad = LC.failing()
    ok([(b_["line"], b_["at"]) for b_ in bad] == [(2, T1)] and "blocks this proxy" in bad[0]["verdict"], f"Proxy 2's last test failed ({bad})")
    it = LC.bell() or {}
    id1 = str(it.get("id") or "")
    ok(id1.startswith("notice-lanes-failed-") and it.get("kind") == "notice" and it.get("why") == "failed"
       and it.get("proxies") == [2] and it.get("at") == T1 and it.get("url") == "/#proxies", f"the bell's item names its box ({it})")
    nts = [x for x in AP.notices() if x.get("why") == "failed"]
    ok(len(nts) == 1 and nts[0]["id"] == id1, "Autopilot's bell (GET /api/alerts) carries it - once")
    al = AP.alerts()
    ok(any(i["id"] == id1 and not i["seen"] for i in al["items"]) and al["unseen"] >= 1, "it rings: unseen until the bell is opened")
    AP.alerts_seen()
    ok(all(i["seen"] for i in AP.alerts()["items"] if i["id"] == id1), "opening the bell marks it read")
    d = jr(TESTS, {})
    d[L[2]["id"]]["at"] = T1 + 120                              # Proxy 2 fails its next test too (a later video's start)
    jw(TESTS, d)
    it_ = LC.bell() or {}
    ok(it_.get("id") == id1 and it_.get("at") == T1 + 120 and all(i["seen"] for i in AP.alerts()["items"] if i["id"] == id1),
       "the same proxy failing its next test: the same item, still read - it never rings again for the same failure")
    d[L[3]["id"]] = {"ok": False, "verdict": "can't reach the proxy - check the host and the port", "at": T1 + 300}
    jw(TESTS, d)
    it2 = LC.bell() or {}
    id2 = str(it2.get("id") or "")
    ok(it2.get("proxies") == [2, 3] and id2 != id1 and id2.startswith("notice-lanes-failed-")
       and any(i["id"] == id2 and not i["seen"] for i in AP.alerts()["items"]), "Proxy 3 newly fails: a new item - it rings again")
    j = {"id": "lcd1", "slug": "zz-lc-d", "title": "t", "created": 1, "status": "running", "stage": "plan", "options": {},
         "stages": {k: {"label": l_, "status": "pending", "pct": 0, "detail": ""} for k, l_ in J.STAGES}}
    os.makedirs(J.pdir(j), exist_ok=True)
    ok(J.view(j, True).get("lanes") == {"bad": [2, 3], "at": T1 + 300} and "lanes" not in J.view(j, False)
       and "lanes" not in J.view(dict(j, status="error"), True),
       "the card of the video in the making (GET /api/jobs/<id>) names the failing boxes; the list view is left as it was, and a "
       "stopped card says nothing")
    NP.test(say=None, key=L[3]["id"])
    it3 = LC.bell() or {}
    ok(LC.failing() and it3.get("id") == id2 and it3.get("proxies") == [2], "Proxy 3 passes its next test: Proxy 2 alone is left on the "
                                                                          "same item - no new ring")
    NP.test(say=None, key=L[2]["id"])
    ok(not LC.failing() and LC.bell() is None and not [x for x in AP.notices() if x.get("why") == "failed"]
       and "lanes" not in J.view(j, True),
       "both pass their next test (the page's Test, or the next video's): the bell item and the card line are gone by themselves")
    d = jr(TESTS, {})
    d[L[2]["id"]] = {"ok": False, "verdict": "too slow - the proxy did not answer in time", "at": int(time.time())}
    jw(TESTS, d)
    id3 = str((LC.bell() or {}).get("id") or "")
    ok(id3.startswith("notice-lanes-failed-") and id3 not in (id1, id2) and any(i["id"] == id3 and not i["seen"] for i in AP.alerts()["items"]),
       "Proxy 2 fails again later: a new run of failures - it rings again")

# ------------------------------------------------------------------ E
with section("E. the hooks: every flow that makes a long video starts the test before its voice-over"):
    asrc, jsrc, ssrc = rd("studio", "autopilot.py"), rd("app", "jobs.py"), rd("app", "status.py")
    nr = asrc.split("def _new_run(", 1)[1].split(NL + "def ", 1)[0]
    ok("_lanes_start_check(r)" in nr and nr.index("_renderer_start_check(r)") < nr.index("_lanes_start_check(r)") < nr.index("return run_put(r)"),
       "Autopilot: a new run starts the test (after the renderer's check, before the run is saved and its script requested)")
    lsc = asrc.split("def _lanes_start_check(r):", 1)[-1].split(NL + "def ", 1)[0]
    ok('r.get("kind") == "shorts"' in lsc and 'startswith("stickman:")' in lsc and "_may_start_studio()" in lsc and "LC.at_start(" in lsc,
       "...never for a Short, a Stickman look or Autopilot's dry-run world")
    ok('j["lanes_tip"] = r["lanes_tip"]' in asrc and "_update_notice() + _lanes_notice()" in asrc and '"lanes": _lanes_card()' in asrc,
       "...the run's tip goes with its request; the bell and Autopilot's card read the failing lanes")
    pl = jsrc.split("def pipeline(j):", 1)[1].split(NL + "def ", 1)[0]
    ok(pl.index("_preflight()") < pl.index("lanes_start(j)") < pl.index("s_voice(j)"), "the page pipeline: after preflight, before the voice-over")
    st_ = ssrc.split('if cmd == "start":', 1)[1].split('elif cmd == "set":', 1)[0]
    ok("LC.at_start(" in st_ and st_.index("RR.ensure(") < st_.index("LC.at_start("),
       "app.status start (the chat's make-video step 2, the batch queue, the night shift): the test starts with the video")
    ygs = inspect.getsource(NP._yt_check)
    ok("with (gate or lock)():" in ygs and callable(getattr(NP, "yt_gate", None)) and getattr(NP._YTG, "gate", None) is None,
       "netproxy: a lane test's YouTube call enters the PC's queue through its caller's gate (yt_gate) - with none, YtLock() as before")
    import yta_license as YLM
    from studio import renderer as RR
    keep = (YLM.update_stop, RR.ensure)
    YLM.update_stop, RR.ensure = (lambda *a, **k: None), (lambda *a, **k: {"state": "ok"})   # (the 48-hour rule, the real renderer)
    try:
        env(n=0)
        PACE[0], NV[0] = (1.5, 3), False
        slug = "zz-lc-start"
        jw(os.path.join(ST.PROJ, slug, "job.json"), {"id": "lcs1", "slug": slug, "title": "t", "created": 1, "status": "waiting",
                                                     "stage": "upload", "audio_seconds": 600,
                                                     "options": {"runner": "claude", "style": "documentary"}})

        def start_out():
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                ST.main(["start", slug])
            return buf.getvalue().strip().splitlines()
        out = start_out()
        jj = jr(os.path.join(ST.PROJ, slug, "job.json"), {}) or {}
        lg = rd(ST.PROJ, slug, "job.log")
        ok(any(l.startswith("LANES TIP:") and "about 35 min" in l for l in out) and out[-1].startswith(f"{slug} running"),
           f"no proxy: app.status start prints the LANES TIP line - its last line is still '{slug} running ...' ({out[-1:]})")
        ok((jj.get("lanes_tip") or {}).get("saves") == 34.6 and "[lanes] no download proxy on this PC" in lg,
           "the tip is kept with the request (its card) and said in its log")
        out = start_out()
        ok(not any(l.startswith("LANES TIP:") for l in out) and out[-1].startswith(f"{slug} running")
           and rd(ST.PROJ, slug, "job.log").count("[lanes] no download proxy on this PC") == 1,
           "said once a video: the same video started again (a resume) prints no second LANES TIP - its card keeps the line")
        L = env(n=2)
        jw(TESTS, {L[1]["id"]: {"ok": False, "verdict": "can't reach the proxy - check the host and the port",
                                "at": int(time.time()) - 7200}})
        out = start_out()
        ok(any(l.startswith("LANE TEST: Proxy 1 failed its last lane test") and "not a stop" in l
               and l.endswith("A new test of the lanes runs in the background now.") for l in out)
           and len(SPAWNS) == 1 and out[-1].startswith(f"{slug} running"),
           f"proxies, one failed 2 h ago: the LANE TEST line (not a stop), ONE background test started, the last line unchanged ({out[-1:]})")
    finally:
        YLM.update_stop, RR.ensure = keep
    LG = {lg_: json.loads(rd("app", "static", "i18n", lg_ + ".json")) for lg_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
    KEYS = {"bell.lanes_failed": set(), "bell.lanes_failed_text": set(), "bell.failed_proxies": {"ago", "list"},
            "idx.vids.lanes_bad": {"ago", "list"}, "idx.vids.lanes_tip": {"time"}, "idx.vids.lanes_tip_plain": set()}
    miss = [f"{lg_}:{k}" for lg_, d_ in LG.items() for k, ps in KEYS.items()
            if not str(d_.get(k) or "").strip() or set(re.findall(r"[{]([A-Za-z_][A-Za-z0-9_]*)[}]", d_[k])) != ps]
    ok(not miss, f"the bell's and the cards' words in the 7 language files, each with its own params ({miss[:4]})")
    ok(all("Claude" in LG[lg_]["idx.vids.lanes_tip"] and "Claude" in LG[lg_]["idx.vids.lanes_tip_plain"]
           and "HOME" in LG[lg_]["idx.vids.lanes_bad"] and "HOME" in LG[lg_]["bell.lanes_failed_text"] for lg_ in LG)
       and '"set up my proxy lanes"' in LG["en"]["idx.vids.lanes_tip"],
       "the no-proxy line names what to tell Claude (set up my proxy lanes); the failing lines say where the boxes are (HOME)")
    bell, idx, aph = rd("app", "static", "bell.js"), rd("app", "static", "index.html"), rd("app", "static", "autopilot.html")
    ok('t("bell.failed_proxies"' in bell and 'th("bell.lanes_failed")' in bell and 'th("bell.lanes_failed_text")' in bell
       and 'i.why === "failed"' in bell, "the bell says it in the member's language: its title, what to do, the boxes and when")
    rnd = idx.split("function render(j){", 1)[-1].split(NL + "}" + NL, 1)[0]
    ok("h+=lanesNote(j.lanes);" in rnd and "function lanesNote(L)" in idx and 'th("idx.vids.lanes_tip"' in idx
       and 'th("idx.vids.lanes_bad"' in idx and 'onclick="openProxies()">${lbl}' in idx,
       "My videos: the card's one line + the button to the proxy boxes (index.html render -> lanesNote)")
    lln = aph.split("function lanesLn(r){", 1)[-1].split(NL + "function ", 1)[0]
    ok("${lanesLn(r)}" in aph and "V.lanes" in lln and "r.lanes_tip" in lln and '!["script","voice"].includes(r.stage)' in lln,
       "Autopilot's making card: the same line before its render (from the render on, its My videos card says it)")
    sk = rd(".claude", "skills", "proxies-youtube", "SKILL.md").replace(chr(13) + NL, NL)
    head_, body_ = sk.split(NL + "---", 1)[0], sk[sk.index(NL + "---", 3) + 4:]
    ok("set up my proxy lanes" in head_ and '- **"set up my proxy lanes"**' in body_ and "python -m studio.lanecheck status" in body_
       and len(body_) <= 19000, f"the proxies-youtube skill: the words in its description + its own bullet (body {len(body_):,} of 19,000)")
    blt = body_.split('- **"set up my proxy lanes"**', 1)[-1].split(NL, 1)[0]
    ok("is LOCKED until its real run on the owner's PC (`YTA_LANE_TEST=1`, never for a member)" in blt
       and "says the lock and each box's last verdict" in blt and "Every video start tests the saved lanes" not in body_
       and "a bot check rests that lane (and any lane on its YouTube login) ~1 h - never the whole PC" in blt
       and "rests that lane alone" not in blt,
       "...its bullet says the test at a video's start is LOCKED, what unlocks it and that it is never switched on for a member - "
       "and what a bot check in it rests: that lane and any lane on its YouTube login, never the whole PC")
    sx_ = rd(".claude", "skills", "proxies-youtube", "socks5.md").replace(chr(13) + NL, NL)
    ok("- **SOCKS5 proxies** (since 2026-10-30" in sx_ and '**"this port speaks SOCKS5"**' in sx_ and "RFC 1928" in sx_
       and "read .claude/skills/proxies-youtube/socks5.md first - its rules, whole." in body_
       and "- **SOCKS5 proxies** (since" not in body_ and '"this port speaks SOCKS5"' in body_,
       "...its SOCKS5 part lives whole in socks5.md, the skill names that file (on today's main the lane bullet put the body past "
       "KEEP: a whole part moved, never a rule cut)")
    wn = jr(os.path.join(ROOT, "library", "whatsnew.json"), []) or []
    gd = rd("app", "static", "guide", "index.html")
    ok(bool(wn) and LC.SWITCH == "YTA_LANE_TEST" and not any("proxy-lane" in str(x.get("id")) or "set up my proxy lanes" in json.dumps(x)
                                                           for x in wn)
       and "tests your saved proxies in the background" not in gd,
       "LOCKED = no What's new entry and no Prompt guide line about the lane test until it unlocks (the owner's rule: its entry "
       "lands with the commit that flips the switch's default - its text waits in this lane's commit message)")

# ------------------------------------------------------------------ F
with section("F. the chat's lines: LANE TEST, app.status check, studio.autopilot status, python -m studio.lanecheck"):
    L = env(n=3)
    jw(TESTS, {L[2]["id"]: {"ok": False, "verdict": "too slow - the proxy did not answer in time", "at": int(time.time()) - 120}})
    sl = LC.status_line()
    ok(sl.startswith("LANE TEST: Proxy 2 failed its last test") and "not a stop" in sl and sl.endswith("(the proxies-youtube skill)"),
       f"while Proxy 2 fails: one LANE TEST line ({sl[:120]}...)")
    ok(all(LC.status_line(j_) == "" for j_ in ({"status": "done"}, {"status": "error"}, {"status": "interrupted"},
                                              {"status": "running", "stages": {"fetch": {"status": "done"}}}))
       and LC.status_line({"status": "running"}).startswith("LANE TEST:"),
       "...none for a finished or stopped video, or once its footage is in")
    from studio import joblock as JLK
    JLK.queue, JLK.holder = (lambda: []), (lambda slug: None)  # (this PC's sourcing line and project locks: never read here)
    ST._procs, ST._team_linked = (lambda slug: None), (lambda: False)
    slug = "zz-lc-check"
    jw(os.path.join(ST.PROJ, slug, "job.json"), {"id": "lcc1", "slug": slug, "title": "t", "created": 1, "status": "running",
                                                 "stage": "plan", "options": {"runner": "claude"},
                                                 "stages": {"plan": {"label": "Plan shots", "status": "running", "pct": 10, "detail": ""}}})
    ck = ST.check(slug)
    ri = next((i for i, l in enumerate(ck) if l.startswith("REQUEST:")), -1)
    ok(ri >= 0 and ri + 1 < len(ck) and ck[ri + 1].startswith("LANE TEST: Proxy 2 failed") and ck[-1].startswith("VERDICT:"),
       f"app.status check <slug>: the LANE TEST line right after REQUEST, the VERDICT still last ({ck[ri + 1:ri + 2]})")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = LC.main(["status"])
    o = buf.getvalue()
    ok(code == 0 and "Proxy 1: not tested yet" in o and "Proxy 2: FAILED" in o and "LANE TEST: Proxy 2 failed" in o and PW not in o,
       f"python -m studio.lanecheck status: each box's last verdict + the LANE TEST line ({o.strip().splitlines()[:2]})")
    os.remove(TESTS)
    ok(LC._lock_take("selftest F") and LC.status_line().startswith("LANE TEST: the saved download proxies are being tested in the background"),
       "while a test runs (and nothing failed): said once - nothing waits for it")
    LC._lock_drop()
    ok(LC.status_line() == "", "nothing failing, nothing running: no line")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = LC.main(["run", "--why", "by hand (selftest)"])
    o = buf.getvalue()
    ok(code == 0 and "[lanes] Proxy 1: works" in o and "[lanes] tested: Proxy 1 works, Proxy 2 works, Proxy 3 works" in o
       and sorted(CALLS) == ["user1", "user2", "user3"] and LC.last_run().get("why") == "by hand (selftest)" and PW not in o,
       f"python -m studio.lanecheck run: every lane due tested, one line each and the run's own line ({o.strip().splitlines()[-1:]})")
    sls = rd("studio", "autopilot.py").split("def status_lines(", 1)[1].split(NL + "def ", 1)[0]
    ok("LC.status_line(jr)" in sls and sls.index("LC.status_line(jr)") < sls.index("return L + loop_lines(st)"),
       "studio.autopilot status: the same line while its video's footage is ahead (its request from the render on)")
    ok("_LC.status_line(jr)" in rd("app", "status.py"), "app.status check reads it with the request itself")

# ------------------------------------------------------------------ G
with section("G (a). a bot check in the lane test rests THAT lane (+ its login's) - never the PC-wide pause (the owner question's default)"):
    L = env(n=1)
    YT["user1"] = "bot"
    del OUT[:]
    rec = LC.run("G a: one proxy", say=OUT.append) or {}
    b = jr(NF.BLOCK_FILE, {}) or {}
    ok(rec.get("stop") == "bot" and list(b.get("lanes") or {}) == [L[1]["id"]] and not b.get("at") and not NFB
       and not raises(lambda: NF._check_block(lane=None), NF.YtBlocked) and not NF.lane_free(L[1]),
       "a PC with ONE proxy: its bot check rests that lane (blocked.json 'lanes') - no PC-wide pause, so every other YouTube job "
       "(the home internet's too) goes on; NF._blocked is never called")
    ok(not LC.start("G a: again") and not SPAWNS
       and any(x.endswith("the first bot check - that lane rests ~1 h - never the whole PC - and the test stops here (no more "
                          "YouTube calls now)") for x in OUT) and "kin" not in rec,
       "...the next video start asks it nothing while it rests, and the run's own line says so")
    r1_ = (b.get("lanes") or {}).get(L[1]["id"]) or {}
    ok(set(r1_) == {"at", "pid", "n", "why"} and r1_.get("n") == 1 and r1_.get("pid") == os.getpid()
       and "YouTube blocks this proxy" in str(r1_.get("why")) and PW not in json.dumps(b),
       f"...its rest is the Niche Finder's own lane record (at, pid, n, why - the verdict, scrubbed): every YouTube job's lane_free "
       f"reads it ({sorted(r1_)})")
    L = env(n=1)
    YT["user1"] = "bot"
    r_ = NP.test(say=None, key=L[1]["id"])
    ok(CALLS == ["user1"] and r_.get("ok") is False and LC._bot(L[1], r_.get("verdict")) and not os.path.exists(NF.BLOCK_FILE)
       and not NFB and (NP._tests_read().get(L[1]["id"]) or {}).get("ok") is False,
       "the page's own Test on that box (netproxy.test(key=)) meets the same bot check: its box says so - and it writes no rest and "
       "no pause either (blocked.json untouched, NF._blocked never called)")
    L = env(n=1)
    NF._blocked("selftest: what the draft did", lane=L[1], kin=False)
    ok(bool((jr(NF.BLOCK_FILE, {}) or {}).get("at")),
       "(why: NF._blocked itself, on that 1-proxy PC, writes the PC-wide 1-hour pause every YouTube job obeys)")
    L = env(n=3, logins={1: "spare", 2: "spare"})
    YT["user1"] = "bot"
    del OUT[:]
    rec = LC.run("G a: shared login", say=OUT.append) or {}
    b = jr(NF.BLOCK_FILE, {}) or {}
    r2_ = (b.get("lanes") or {}).get(L[2]["id"]) or {}
    ok(CALLS == ["user1"] and rec.get("stop") == "bot" and sorted(b.get("lanes") or {}) == sorted([L[1]["id"], L[2]["id"]])
       and set(b.get("lanes") or {}) == {x["id"] for x in NF._kin(L[1])} and not b.get("at") and not NFB
       and not NF.lane_free(L[1]) and not NF.lane_free(L[2]) and NF.lane_free(L[3])
       and not raises(lambda: NF._check_block(lane=None), NF.YtBlocked),
       "Proxy 1 (its own login, the same spare account as Proxy 2) meets a bot check: Proxies 1 and 2 rest - main's own rule for a "
       "bot check met through a lane (NF._kin: one login seen on several IPs is what YouTube flags) - Proxy 3 and the PC go on; no "
       "PC-wide pause, NF._blocked never called (review 2026-12-02)")
    ok(r2_.get("n") == 2 and r2_.get("why") == f"rests with {NF._box(L[1])} (the same YouTube login)" and rec.get("kin") == [2]
       and any("that lane rests ~1 h, and Proxy 2 with it (the same YouTube login) - never the whole PC" in x for x in OUT)
       and "(Proxy 2 with it)" in LC._run_words(rec),
       f"...Proxy 2's rest says why in the Niche Finder's own words, and the run's line and record name it ({r2_.get('why')})")
    raised_ = []
    try:
        NF._check_block(lane=L[2])
    except NF.YtBlocked as e:
        raised_.append(getattr(e, "lane", None))
    ok(raised_ == [L[2]["n"]], "...so the Niche Finder's next read never rides Proxy 2 with the flagged login (its lane rest, "
                               "NF._check_block) - no 2nd bot check spent on that account")
    L = env(n=2, logins={1: "spare", 2: "spare"})
    YT["user1"] = "bot"
    rec = LC.run("G a: 2 proxies, one login", say=OUT.append) or {}
    b = jr(NF.BLOCK_FILE, {}) or {}
    ok(sorted(b.get("lanes") or {}) == sorted([L[1]["id"], L[2]["id"]]) and not b.get("at") and not NFB
       and not raises(lambda: NF._check_block(lane=None), NF.YtBlocked),
       "a 2-proxy PC whose proxies share that login: both rest - and still no PC-wide pause (NF._blocked would write one here: no "
       "proxy lane left free) - the home internet's YouTube jobs go on")
    src_ = inspect.getsource(LC)
    ok("OWNER QUESTION" in inspect.getsource(LC._rest) and "NF._blocked(" not in src_ and "_block_write(" in inspect.getsource(LC._rest),
       "its one-line comment names the owner question; lanecheck never calls NF._blocked (lane rests only)")

with section("G (b). every proxy failed: a separate true line - never 'the download lanes that still work'"):
    L = env(n=2)
    T2 = int(time.time()) - 300
    jw(TESTS, {L[1]["id"]: {"ok": False, "verdict": "can't reach the proxy - check the host and the port", "at": T2},
               L[2]["id"]: {"ok": False, "verdict": "too slow - the proxy did not answer in time", "at": T2 + 60}})
    bad = LC.failing()
    cd, it, sl = LC.card({"status": "running"}), LC.bell() or {}, LC.status_line()
    fl, fg = LC.failed_line(bad), LC.failed_log(bad)
    ok(LC._none(bad) == "none" and cd == {"bad": [1, 2], "at": T2 + 60, "none": True, "home": False}
       and it.get("none") is True and it.get("home") is False and it.get("why") == "failed" and it.get("proxies") == [1, 2]
       and it.get("title") == "None of your download proxies passed their test",
       f"both proxies failed: the card and the bell say none passed ({cd})")
    ok(sl.startswith("LANE TEST: none of your download proxies passed their last test (Proxies 1 and 2, ")
       and fl.startswith("LANE TEST: none of your download proxies passed their last lane test (Proxies 1 and 2, ")
       and len(fg) == 2 and fg[0].startswith("none of your download proxies passed their last test (Proxies 1 and 2, ")
       and fg[1] == "each failed box under Download proxies (at the top of HOME) says what fixes it - then press Test all"
       and all("still work" not in x and "photos, library clips and cards" in x for x in (sl, fl, fg[0], it.get("text") or ""))
       and all("until one passes again" in x and "may wait for a fresh proxy login, or get photos, library clips and cards instead "
               "of YouTube clips" in x for x in (sl, fl, fg[0], it.get("text") or ""))
       and PW not in sl + fl + NL.join(fg) + json.dumps(it),
       f"...the chat's, the console's, the log's and the bell's lines: none passed, and what that means for the footage - it MAY "
       f"wait for a fresh proxy login, or get photos, library clips and cards (review 2026-12-02) ({fl[:150]}...)")
    fsrc_ = rd("studio", "fetch.py")
    ok("YTA_LOGIN_WAIT_MIN" in fsrc_ and "LOGIN_WAIT_DEFAULT = 20" in fsrc_ and "class NoLane(" in fsrc_
       and "nothing spent on stand-ins" in fsrc_ and "WAITING FOR A FRESH PROXY LOGIN" in rd("app", "status.py"),
       "(why 'wait for a fresh proxy login' first: lanes out on their stale logins - the setup the skills ask for, the owner's "
       "11-22 case - make studio.fetch WAIT up to 20 min for a fresh one, YTA_LOGIN_WAIT_MIN, and stop before its first shot when "
       "none came - NoLane, nothing spent on stand-ins; the stand-ins only after that)")
    r = LC.at_start("G b", job={"status": "running", "stages": {}}, secs=600)
    ok(any(l_.startswith("LANE TEST: none of your download proxies passed") for l_ in r["lines"])
       and r["log"] == fg, "a video start says it the same way (app.status start's LANE TEST line, job.log's two lines)")
    ok(LC._words([2]) == "Proxy 2" and LC._words([2, 3]) == "Proxies 2 and 3" and LC._words([1, 2, 5]) == "Proxies 1, 2 and 5"
       and LC._words([]) == "a proxy", "the boxes in plain words: Proxy 2 / Proxies 2 and 3 / Proxies 1, 2 and 5")
    j = {"id": "lcg1", "slug": "zz-lc-g", "title": "t", "created": 1, "status": "running", "stage": "plan", "options": {},
         "stages": {k: {"label": l_, "status": "pending", "pct": 0, "detail": ""} for k, l_ in J.STAGES}}
    os.makedirs(J.pdir(j), exist_ok=True)
    ok(J.view(j, True).get("lanes") == cd and (AP._lanes_card() or {}).get("none") is True,
       "My videos' card (GET /api/jobs/<id>) and Autopilot's making card carry it")
    L = env(n=2, direct=True)                                   # (lane 1 = the home internet; Proxy 1 = lane 2, Proxy 2 = lane 3)
    jw(TESTS, {L[2]["id"]: {"ok": False, "verdict": "can't reach the proxy", "at": T2},
               L[3]["id"]: {"ok": False, "verdict": "can't reach the proxy", "at": T2}})
    bad = LC.failing()
    cd, it, fl = LC.card({"status": "running"}), LC.bell() or {}, LC.failed_line(bad)
    hl_ = [fl, LC.status_line(), LC.failed_log(bad)[0], it.get("text") or ""]
    ok(LC._none(bad) == "home" and cd == {"bad": [1, 2], "at": T2, "none": True, "home": True} and it.get("home") is True
       and all("may go through your own internet alone" in x and "until one works again" in x and "passes again" not in x
               and "still work" not in x for x in hl_),
       f"the home internet is a lane too (direct on): the footage MAY go through it alone until one works again - the chat, the "
       f"console, the log and the bell say so, hedged: the fetch never reads the test and still tries a failed proxy (review "
       f"2026-12-02) ({fl[:160]}...)")
    fsrc_ = rd("studio", "fetch.py")
    ok("tests.json" not in fsrc_ and "_tests_read" not in fsrc_ and "lanecheck" not in fsrc_,
       "(why 'may': studio/fetch.py never reads a lane's last test - .lanes/tests.json - so no line may promise the home lane "
       "carries the footage alone)")
    L = env(n=2)
    jw(TESTS, {L[1]["id"]: {"ok": False, "verdict": "can't reach the proxy", "at": T2}})
    bad = LC.failing()
    ok(LC._none(bad) == "" and "none" not in (LC.card({"status": "running"}) or {}) and "still work" in LC.failed_line(bad)
       and not (LC.bell() or {}).get("none"), "Proxy 1 failed, Proxy 2 not tested yet: not 'none passed' - the lanes that still work")
    jw(TESTS, {L[1]["id"]: {"ok": False, "verdict": "can't reach the proxy", "at": T2},
               L[2]["id"]: {"ok": True, "verdict": "works", "at": T2}})
    bad = LC.failing()
    ok(LC._none(bad) == "" and "still work" in LC.failed_line(bad) and "still work" in LC.status_line(),
       "one of two failed: the lines as before (the download lanes that still work)")
    OLD = int(time.time()) - 2 * 86400                          # (a time from another day: the longest one, "2026-11-30 16:54")
    long_, seen_ = [], 0
    for nb in range(1, 11):
        for kind in ("none", "home", "some"):
            n_ = nb + (kind == "some")
            if n_ > 10:
                continue
            L = env(n=n_, direct=kind == "home", more=["YTA_MAX_LANES=10"])
            px_ = [l_ for l_ in L.values() if l_.get("proxy")]
            jw(TESTS, {l_["id"]: {"ok": False, "verdict": "can't reach the proxy - check the host and the port", "at": OLD}
                       for l_ in px_[:nb]})
            got_ = LC.at_start("G b: the run log", job={"status": "running", "stages": {}}, secs=600)["log"]
            r_ = {}
            for ln_ in got_:
                AP._log(r_, "[lanes] " + ln_)                   # (Autopilot's own run log: it cuts a line at 300 characters)
            seen_ += 1
            if ([x_[1] for x_ in r_.get("log") or []] != ["[lanes] " + x_ for x_ in got_] or len(got_) != 2
                    or LC._none(LC.failing()) != ("" if kind == "some" else kind)):
                long_.append((nb, kind, [len("[lanes] " + x_) for x_ in got_]))
    ok(not long_ and seen_ == 29, f"Autopilot's run log keeps every line whole (it cuts at 300 characters): 1 to 10 boxes named - "
                                  f"every proxy failed, with and without the home lane, or some - at the longest time, two lines each "
                                  f"({long_[:3]})")

with section("G (c). the new keys use the UI's own word for 'download lanes' (de / nl / pt-BR / es), and none passed in 7 languages"):
    LG = {lg_: json.loads(rd("app", "static", "i18n", lg_ + ".json")) for lg_ in ("en", "de", "es", "pt-BR", "fr", "nl", "ar")}
    OWN = {"de": (r"Download-Leitung", r"Download-Lane"), "nl": (r"downloadba(?:a|ne)n", r"downloadlane"),
           "pt-BR": (r"vias? de download", r"linhas? de download"), "es": (r"carril(?:es)? de descarga", r"l[ií]neas? de descarga")}
    NAMING = ("bell.lanes_failed_text", "idx.vids.lanes_bad", "idx.vids.lanes_tip", "idx.vids.lanes_tip_plain")
    NEWK = NAMING + ("bell.lanes_failed", "bell.failed_proxies", "bell.lanes_none", "bell.lanes_none_text", "bell.lanes_none_home_text",
                     "idx.vids.lanes_none", "idx.vids.lanes_none_home")
    off_ = [f"{lg_}:{k}" for lg_, (own, draft) in OWN.items() for k in NAMING if not re.search(own, LG[lg_][k])]
    old_ = [f"{lg_}:{k}" for lg_, (own, draft) in OWN.items() for k in NEWK if re.search(draft, LG[lg_].get(k) or "", re.I)]
    ui_ = [lg_ for lg_, (own, draft) in OWN.items() if not re.search(own, LG[lg_]["idx.pxy.ads_tick"] + LG[lg_]["autopilot.setup.proxy_box"])]
    ok(not off_ and not old_ and not ui_,
       f"de Download-Leitung / nl downloadbaan / pt-BR via de download / es carril de descarga - the word the proxy boxes and "
       f"Autopilot already use - in every new line that names the lanes; the draft's word in none (off: {off_[:3]}, old: {old_[:3]})")
    KEYS = {"bell.lanes_none": set(), "bell.lanes_none_text": set(), "bell.lanes_none_home_text": set(),
            "idx.vids.lanes_none": {"ago", "list"}, "idx.vids.lanes_none_home": {"ago", "list"}}
    miss = [f"{lg_}:{k}" for lg_, d_ in LG.items() for k, ps in KEYS.items()
            if not str(d_.get(k) or "").strip() or set(re.findall(r"[{]([A-Za-z_][A-Za-z0-9_]*)[}]", d_[k])) != ps]
    ok(not miss and all("HOME" in LG[lg_][k] for lg_ in LG for k in KEYS if k != "bell.lanes_none")
       and all("still work" not in LG["en"][k] for k in KEYS) and "YouTube" in LG["en"]["idx.vids.lanes_none"],
       f"the none-passed words in the 7 language files, each with its own params, saying where the boxes are ({miss[:4]})")
    MAY = {"en": "may go through your own internet alone", "fr": "peuvent passer par ta propre connexion seule",
           "es": "puede pasar solo por tu propia conexión", "de": "kann nur über dein eigenes Internet laufen",
           "nl": "kunnen alleen via je eigen internet gaan", "pt-BR": "podem passar só pela sua própria internet",
           "ar": "قد تمر"}
    HOMEK = ("bell.lanes_none_home_text", "idx.vids.lanes_none_home")
    nomay_ = [f"{lg_}:{k}" for lg_, w_ in MAY.items() for k in HOMEK if w_ not in LG[lg_][k]]
    ok(not nomay_ and all("until one works again" in LG["en"][k] and "passes again" not in LG["en"][k] for k in HOMEK),
       f"the home words in the 7 languages: the footage MAY go through the home internet alone (each language's 'may'), until one "
       f"works again - the fetch never reads the test (review 2026-12-02) ({nomay_[:4]})")
    NONE_W = {"en": r"may wait for a fresh proxy login, or get photos, library clips and cards instead of YouTube clips",
              "fr": r"risquent d'attendre une connexion YouTube neuve sur un proxy, ou d'être des photos, des clips de la bibliothèque "
                    r"et des fiches",
              "es": r"puede esperar un nuevo inicio de sesión de YouTube en un proxy, o llevar fotos, clips de la biblioteca y tarjetas",
              "de": r"kann (?:das|sein) Filmmaterial auf ein frisches YouTube-Login für einen Proxy warten oder Fotos, Clips aus der "
                    r"Bibliothek und Infokarten",
              "nl": r"kunnen de beelden wachten op een verse YouTube-login voor een proxy, of foto's, clips uit de bibliotheek en "
                    r"kaartjes",
              "pt-BR": r"podem esperar um novo login do YouTube em um proxy, ou receber fotos, clipes da biblioteca e cartões",
              "ar": r"قد تنتظر (?:اللقطات|لقطاته) تسجيل دخول جديدًا إلى YouTube على أحد البروكسيات، أو تحصل على صور ومقاطع من المكتبة "
                    r"وبطاقات"}
    NONEK = ("bell.lanes_none_text", "idx.vids.lanes_none")
    nonew_ = [f"{lg_}:{k}" for lg_, w_ in NONE_W.items() for k in NONEK if not re.search(w_, LG[lg_][k])]
    ok(not nonew_ and set(NONE_W) == set(LG) and all("until one passes again" in LG["en"][k] for k in NONEK),
       f"the none words in the 7 languages: until one passes again the footage MAY wait for a fresh proxy login (the fetch's login "
       f"wait), or get photos, library clips and cards - each language's 'may' (review 2026-12-02) ({nonew_[:4]})")
    bell, idx, aph = rd("app", "static", "bell.js"), rd("app", "static", "index.html"), rd("app", "static", "autopilot.html")
    ok('th("bell.lanes_none")' in bell and 'th("bell.lanes_none_text")' in bell and 'th("bell.lanes_none_home_text")' in bell
       and "i.none" in bell and "i.home" in bell, "the bell picks them by the item's none / home")
    lln = aph.split("function lanesLn(r){", 1)[-1].split(NL + "function ", 1)[0]
    lnn = idx.split("function lanesNote(L){", 1)[-1].split(NL + "const ", 1)[0]
    ok(all('th("idx.vids.lanes_none",P)' in s_ and 'th("idx.vids.lanes_none_home",P)' in s_ and 'th("idx.vids.lanes_bad",P)' in s_
           and "L.none" in s_ and "L.home" in s_ for s_ in (lln, lnn)),
       "My videos' card (index.html lanesNote) and Autopilot's making card (autopilot.html lanesLn) too")
    th_ = rd("app", "static", "theme.css")
    EDGE = "{border-color:rgba(255,210,63,.4);background:rgba(255,210,63,.07)}"
    ok(all("color:var(--acc,#ffd23f)" in s_ and not re.search(r"#[0-9a-fA-F]{3,8}\b(?!\))", s_) for s_ in (lln, lnn))
       and all(re.search(r"--acc:#ffd23f", rd("app", "static", p_)) for p_ in ("index.html", "autopilot.html"))
       and ':root[data-look="night"] #pVids .note[style*="color:var(--acc,#ffd23f)"]' + EDGE in th_
       and ':root[data-look="night"] #pVids .note[style*="#ffd27a"]' + EDGE in th_,
       "their failed-lane line's colour is the page's token with the classic fallback - var(--acc,#ffd23f), the Night look's "
       "accent - never a hard-coded colour (the studio-page-dev skill's rule; review 2026-12-02) - and My videos' note keeps the "
       "Night look's tinted edge of a warning note (theme.css: main's rule keys on the old literal colour, a night-only rule "
       "beside it on the token)")

with section("G (d). a lane's lock only while THAT lane is tested: free while its test waits in the queue, kept through the retry"):
    L = env(n=2)
    GOT = []

    def a_fetch_starts():
        t0 = time.time()
        g_ = NP.take(1, "a footage fetch (selftest)", timeout=0, pick=lambda l: l["id"] == L[1]["id"])
        GOT.append(([x["id"] for x in g_], time.time() - t0))
    ENTER.append(a_fetch_starts)                                # (runs while Proxy 1's call waits in the PC's YouTube queue)
    rec = LC.run("G d: a fetch starts", say=OUT.append) or {}
    ok(GOT and GOT[0][0] == [L[1]["id"]] and GOT[0][1] < 2 and QHELD[:1] == [[]],
       f"a fetch starting while Proxy 1's test waits in the queue (1 proxy for it) takes that lane at once - the test holds no lane "
       f"while it waits ({GOT})")
    ok(rec.get("busy") == [1] and CALLS == ["user2"] and L[1]["id"] not in NP._tests_read()
       and [(t["box"], t["ok"]) for t in rec.get("tested") or []] == [(2, True)] and FakeLock.depth == 0,
       f"...then Proxy 1 is not asked (the fetch has it - never a 2nd YouTube session on its IP), nothing noted on its box; Proxy 2 "
       f"is tested as usual ({rec.get('busy')}, {CALLS})")
    ok(sorted(NP._HELD) == [L[1]["id"]] and not os.path.exists(os.path.join(NP.LANE_DIR, L[2]["id"] + ".lock"))
       and NP.holder(L[1]["id"]) is not None, "...the fetch keeps its lane; Proxy 2's lock was given back after its test")
    NP.release(L[1])
    L = env(n=1)                                                # the checker's case: a PC with ONE proxy
    GOT = []

    def a_fetch_starts1():
        t0 = time.time()
        g_ = NP.take(1, "a footage fetch (selftest, its only proxy)", timeout=0)
        GOT.append(([x["id"] for x in g_], time.time() - t0))
    ENTER.append(a_fetch_starts1)
    rec = LC.run("G d: one proxy", say=OUT.append) or {}
    ok(GOT and GOT[0][0] == [L[1]["id"]] and GOT[0][1] < 2 and QHELD == [[]] and rec.get("busy") == [1] and not CALLS
       and not rec.get("tested") and L[1]["id"] not in NP._tests_read() and FakeLock.depth == 0 and sorted(NP._HELD) == [L[1]["id"]],
       f"a 1-proxy PC: a fetch starting while the lane's test waits in the queue gets its only lane at once (never ~60 s behind the "
       f"test) - the test then leaves it alone: no YouTube call, nothing noted on its box ({GOT})")
    NP.release(L[1])
    L = env(n=1)
    YT["user1"] = "thin"
    rec = LC.run("G d: the retry", say=OUT.append) or {}
    ok(CALLS == ["user1", "user1"] and FakeLock.held == [60] and QHELD == [[]] and AT_HELD == [[L[1]["id"]], [L[1]["id"]]]
       and [(t["box"], t["ok"]) for t in rec.get("tested") or []] == [(1, True)] and not NP._HELD and FakeLock.depth == 0,
       f"a thin first answer: the retry goes straight on - one turn in the queue, the lane held from its first YouTube call through "
       f"the retry, both given back after ({FakeLock.held}, {QHELD}, {AT_HELD})")
    ok(LC._Gate(L[1]).close() is None and not NP._HELD, "(a gate that never opened closes safely)")

with section("G (e). the tip's 2x only where the NVIDIA card really works - the studio's own GPU state"):
    from studio import preflight as PF, enc as ENC
    keep_ = (PF.nvidia_name, PF._TORCH_INFO, PF._gpu_state, LC._torch_ver, ENC._cached, ENC._MAC)
    NAME, STATE, TV, NVC = ["NVIDIA GeForce RTX 3050 Ti Laptop GPU"], [{}], ["2.8.0+cu128"], [None]
    PF.nvidia_name, PF._gpu_state, LC._torch_ver = (lambda: NAME[0]), (lambda: STATE[0]), (lambda: TV[0])
    ENC._cached = lambda name: NVC[0]                           # (this boot's NVENC test: the real one is this PC's %TEMP% cache)
    ENC._MAC = False                                            # (a Windows / Linux PC with that card - also when this runs on a Mac)
    ON = {"verdict": "on", "card": "NVIDIA GeForce RTX 3050 Ti Laptop GPU", "driver": "596.08", "torch": "2.8.0+cu128"}
    try:
        PF._TORCH_INFO = None

        def gpu_(name=None, state=None, tv="2.8.0+cu128", sw="", nvc=None, ti="keep"):
            NAME[0] = "NVIDIA GeForce RTX 3050 Ti Laptop GPU" if name is None else name
            STATE[0], TV[0], NVC[0] = (ON if state is None else state), tv, nvc
            with open(NP.ENV_FILE, "w", encoding="utf-8") as f_:    # the PC switches the REAL studio.enc.order() / gate read (the
                f_.write("YTA_NO_NVENC=" + NL + "YTA_HWENC=" + NL + "YTA_GATE_DEVICE=" + NL + sw + NL)   # temp .env beats this PC's env)
            if ti != "keep":
                PF._TORCH_INFO = ti
            return REAL_GPU()
        ok(gpu_() is True and gpu_(nvc=True) is True,
           "the GPU tool's verdict ON for this card with the PyTorch installed now, NVENC not off: the card really works -> 2x")
        ok(gpu_(name="") is False and gpu_(name="NVIDIA GeForce RTX 3050 Ti Laptop GPU (no driver)") is False,
           "no NVIDIA card, or one without its driver ('(no driver)'): no")
        ok(gpu_(tv="2.8.0+cpu") is False and gpu_(tv="") is False,
           "the processor PyTorch put back since that verdict (another version), or no PyTorch: no")
        ok(all(gpu_(state=dict(ON, verdict=v)) is False for v in ("off", "driver", "no_driver", "broken", "too_old", "none"))
           and gpu_(state={}) is False and gpu_(state=dict(ON, card="NVIDIA GeForce GTX 1060")) is False,
           "a verdict other than ON, no verdict at all, or one about another card: no")
        ok(gpu_(sw="YTA_NO_NVENC=1") is False and gpu_(sw="YTA_HWENC=cpu") is False and gpu_(nvc=False) is False
           and gpu_(sw="YTA_NO_NVENC=0") is True and gpu_(sw="YTA_HWENC=nvenc") is True,
           "YTA_NO_NVENC, YTA_HWENC=cpu (studio.enc.order() without NVENC: what the clip cuts really use) or NVENC failing this "
           "boot's test - the clip cuts on the processor: no; YTA_NO_NVENC=0 / YTA_HWENC=nvenc: yes")
        ok(gpu_(sw="YTA_GATE_DEVICE=cpu") is False and gpu_(sw="YTA_GATE_DEVICE=CPU") is False
           and gpu_(sw="YTA_GATE_DEVICE=cuda") is True,
           "YTA_GATE_DEVICE=cpu (studio.gate's own switch: the picture checks forced onto the processor - the CPU is the limit "
           "again): no; =cuda: yes")
        ok(gpu_(state={}, ti=("2.8.0+cu128", True, True)) is True and gpu_(ti=("2.8.0+cu128", True, False)) is False
           and gpu_(ti=("2.8.0+cpu", False, False)) is False,
           "this process's own PyTorch load check (the page's preflight before every job) wins over the kept verdict")
        PF._TORCH_INFO = None

        def tip_(**k):
            LC._gpu = lambda: gpu_(**k)
            try:
                return LC.tip(600, None)
            finally:
                LC._gpu = lambda: GPU[0]
        PACE[0], NV[0] = (1.0, 5), True
        t1, t2, t3 = tip_(), tip_(name="NVIDIA GeForce RTX 3050 Ti Laptop GPU (no driver)"), tip_(tv="2.8.0+cpu")
        t4 = tip_(sw="YTA_GATE_DEVICE=cpu")
        ok(t1.get("gain") == 2.0 and t1.get("saves") == 50.0 and t2.get("gain") == 1.3 and t2.get("saves") == 23.1
           and t3.get("gain") == 1.3 and t3.get("saves") == 23.1 and t4.get("gain") == 1.3 and t4.get("gpu") is False,
           f"the tip: 2 lanes save 50 of 100 min with the card working, 23 min with a '(no driver)' card, the processor PyTorch or "
           f"the picture checks on the processor ({t1.get('saves')}, {t2.get('saves')}, {t3.get('saves')}, {t4.get('saves')})")
    finally:
        PF.nvidia_name, PF._TORCH_INFO, PF._gpu_state, LC._torch_ver, ENC._cached, ENC._MAC = keep_
        PACE[0], NV[0] = (1.5, 3), False

# ------------------------------------------------------------------ H
with section("H. the tip counts the ESTIMATE's shot length - without loading the style catalog (studio.motion: ~4-30 s cold)"):
    import ast

    def by_tree(path_):
        """a theme.py's STYLE shot length by its syntax tree (never run) - this test's own reading, not the module's text match"""
        try:
            with open(path_, encoding="utf-8") as fh_:
                tree_ = ast.parse(fh_.read())
        except (OSError, SyntaxError, ValueError):
            return [6.0, False]
        for nd in ast.walk(tree_):
            for k_, v_ in (zip(nd.keys, nd.values) if isinstance(nd, ast.Dict) else ()):
                if isinstance(k_, ast.Constant) and k_.value == "shot_len" and isinstance(v_, ast.Constant):
                    m_ = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*", str(v_.value))
                    if m_ and 0 < float(m_.group(1)) <= float(m_.group(2)):
                        return [(float(m_.group(1)) + float(m_.group(2))) / 2.0, True]
                    return [6.0, False]
        return [6.0, False]
    US_ = os.path.join(TMP, "user_styles")                     # a member's own (reaped) styles - never this PC's user_styles
    THEME_ = 'THEME = {"accent": "#c33", "css": "", "faces": []}' + NL + "TEMPLATES = []" + NL      # (registered: in the catalog)
    SIB_ = ("import importlib.util, os" + NL + "HERE = os.path.dirname(os.path.abspath(__file__))" + NL
            + '_s = importlib.util.spec_from_file_location("zz_lc_mine_theme", os.path.join(os.path.dirname(HERE), "zz-lc-mine", '
              '"theme.py"))' + NL + "MI = importlib.util.module_from_spec(_s); _s.loader.exec_module(MI)" + NL)
    # id: (its request.json beside {"status": "ready"} - None: no request -, its STYLE, what the ESTIMATE counts: the catalog's rule)
    MINE = {"zz-lc-mine": ({}, 'STYLE = {"id": "zz-lc-mine", "name": "Mine", "shot_len": "3-5", "theme": "zz-lc-mine"}', [4.0, True]),
            "zz-lc-slow": ({}, "STYLE = dict(id='zz-lc-slow', **{'shot_len': '8-12', 'name': 'Slow'})", [10.0, True]),
            "zz-lc-none": ({}, 'STYLE = {"id": "zz-lc-none", "name": "No length"}', [6.0, False]),
            "zz-lc-bad": ({}, 'STYLE = {"id": "zz-lc-bad", "shot_len": "5-3"}', [6.0, False]),
            "zz-lc-plus": ({}, SIB_ + 'STYLE = {**MI.STYLE, "name": "Mine+"}', [4.0, True]),      # (Archive Desk+'s way)
            "zz-lc-hidden": ({"hidden": True}, 'STYLE = {"id": "zz-lc-hidden", "name": "Kept", "shot_len": "3-5"}', [6.0, False]),
            "zz-lc-draft": ({"status": "waiting"}, 'STYLE = {"id": "zz-lc-draft", "name": "Draft", "shot_len": "3-5"}', [6.0, False]),
            "zz-lc-head": ({"format": "headcast"}, 'STYLE = {"id": "zz-lc-head", "name": "Head", "shot_len": "3-5"}', [6.0, False]),
            "zz-lc-noreq": (None, 'STYLE = {"id": "zz-lc-noreq", "name": "No request", "shot_len": "3-5"}', [6.0, False])}
    for sid_, (rq_, src_, _w) in MINE.items():
        os.makedirs(os.path.join(US_, sid_))
        with open(os.path.join(US_, sid_, "theme.py"), "w", encoding="utf-8") as fh_:
            fh_.write("import studio.motion  # never run by the tip\n" + THEME_ + src_ + NL)
        if rq_ is not None:
            jw(os.path.join(US_, sid_, "request.json"), dict({"id": sid_, "name": sid_, "status": "ready", "created": 1}, **rq_))
    PACK_ = os.path.join(ROOT, "library", "style_pack")
    packs = sorted(d_ for d_ in os.listdir(PACK_) if os.path.isfile(os.path.join(PACK_, d_, "theme.py")))
    HIDDEN_ = sorted(p_ for p_ in packs if (jr(os.path.join(PACK_, p_, "request.json"), {}) or {}).get("hidden"))
    own_ = {p_: by_tree(os.path.join(PACK_, p_, "theme.py")) for p_ in packs}
    ok(len(packs) > 5 and HIDDEN_ and all(own_[p_][1] for p_ in HIDDEN_) and own_.get("archive_desk_plus") == [6.0, False]
       and own_.get("archive_desk", [0, False])[1] and all(by_tree(os.path.join(US_, s_, "theme.py")) == [4.0, True]
                                                          for s_ in ("zz-lc-hidden", "zz-lc-draft", "zz-lc-head", "zz-lc-noreq")),
       f"(the test's own reading: the hidden packs {HIDDEN_} and 4 member styles have a length of their own, Archive Desk+'s theme "
       f"has none - it takes Archive Desk's STYLE)")
    ids_ = ["zz-no-such-style"] + list(MINE) + packs
    code = ("import json, sys, time; sys.path.insert(0, %r); from studio import lanecheck as LC, styles as S; "
            "ids = [s['id'] for s in S.STYLES] + %r; t0 = time.time(); "
            "got = {i: list(LC._shot_s(i)) for i in ids}; t1 = time.time() - t0; motion = 'studio.motion' in sys.modules; "
            "from app import status as ST; t0 = time.time(); est = {i: list(ST._shot_s(i)) for i in ids}; t2 = time.time() - t0; "
            "cat = sorted(s['id'] for s in S.available()); "
            "print('SHOTS ' + json.dumps({'got': got, 'est': est, 'motion': motion, 'catalog': cat, 't_tip': t1, 't_est': t2, "
            "'loaded': 'studio.motion' in sys.modules}))") % (ROOT, ids_)
    t0 = time.time()
    p_ = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT,
                        env=dict(os.environ, PYTHONIOENCODING="utf-8", YTA_USER_STYLES=US_), timeout=600)
    dt = time.time() - t0
    res = next((json.loads(l_[6:]) for l_ in (p_.stdout or "").splitlines() if l_.startswith("SHOTS ")), {})
    got_, est_, cat_ = res.get("got") or {}, res.get("est") or {}, set(res.get("catalog") or [])
    diff_ = {k_: (got_.get(k_), est_.get(k_)) for k_ in set(got_) | set(est_) if got_.get(k_) != est_.get(k_)}
    ok(p_.returncode == 0 and res.get("motion") is False and res.get("loaded") is True and not diff_ and len(got_) > 30
       and set(ids_) <= set(got_) and {p_ for p_ in packs if p_ in cat_} and cat_ & set(packs) <= set(got_),
       f"a fresh process (a console start, Autopilot's first run): the tip's shot length of every built-in style, every style pack "
       f"and every member style below, read WITHOUT the catalog (studio.motion never loaded - a theme's own 'import studio.motion' "
       f"never ran) = the REAL ESTIMATE's (app.status._shot_s, studio.styles.get unpatched, the whole catalog loaded after it in "
       f"the same process) - {len(got_)} styles, {len(cat_ & set(packs))} catalog packs (tip {res.get('t_tip', 0):.2f} s, ESTIMATE "
       f"{res.get('t_est', 0):.1f} s, {dt:.1f} s in all; "
       f"{diff_ if diff_ else (p_.stdout + p_.stderr)[-300:] if p_.returncode or not res else 'no difference'})")
    ok(got_.get("archive_desk_plus") == est_.get("archive_desk_plus") == got_.get("archive_desk") == [4.5, True]
       and "archive_desk_plus" in cat_,
       "the review's case: Archive Desk+ (a catalog pack whose theme spreads Archive Desk's STYLE) counts Archive Desk's 4.5 s "
       "shots - its sibling's theme read as text, one level - as the ESTIMATE does (never the typical 6 s)")
    ok(HIDDEN_ and all(p_ not in cat_ and got_.get(p_) == est_.get(p_) == [6.0, False] for p_ in HIDDEN_)
       and all(got_.get(p_) == est_.get(p_) for p_ in packs if p_ not in cat_),
       f"the hidden packs, listed: {', '.join(HIDDEN_)} - kept installed for other styles, never in the catalog: the ESTIMATE and "
       f"the planner (studio.styles.get) count a typical 6 s for them, and so does the tip (their request.json - never their own "
       f"theme's length); the Head Cast / Shorts looks the catalog leaves out too")
    ok(all(got_.get(s_) == est_.get(s_) == w_ for s_, (_r, _s, w_) in MINE.items()),
       "a member's own styles: '3-5' = 4 s, '8-12' = 10 s, none / '5-3' a typical 6 s, one on a sibling's STYLE its 4 s - and "
       "hidden, unfinished, a Head Cast look or no request.json: not in the catalog, a typical 6 s - each as the ESTIMATE counts "
       f"it ({ {s_: got_.get(s_) for s_ in MINE} })")
    SEEN = []
    ST._shot_s = lambda style: (SEEN.append(style) or (7.0, True))
    had = sys.modules.get("studio.motion")
    try:
        if had is None:
            sys.modules["studio.motion"] = type(sys)("studio.motion")   # (stands for the catalog loaded in this process)
        v_ = REAL_SHOT("documentary")
    finally:
        if had is None:
            sys.modules.pop("studio.motion", None)
        ST._shot_s = lambda style: (6.0, True)
    ok(v_ == (7.0, True) and SEEN == ["documentary"], "the catalog loaded in this process already (the studio): ST._shot_s itself - "
                                                     "a member's style counts its own shot length there")

# ------------------------------------------------------------------ I
with section("I. ONE story with the suggestions' more_lanes: one memory, the advice once a video, the member's no is kept"):
    from studio import suggest as SG
    import yta_license as YLM
    from studio import renderer as RR
    env(n=0)
    PACE[0], NV[0], GPU[0] = (1.5, 3), False, True
    T0 = time.time()
    keep_sg = (SG.PROJ, dict(SG.CHECKS), YLM.update_stop, RR.ensure, os.environ.pop("YTA_NO_SUGGEST", None))
    LEDGER = os.path.join(ST.PROJ, ".suggest.json")

    def mk(slug, secs=600, made=None, **kw):
        """a chat request in the temp projects (never a scratch name: the suggestions say nothing for zz- ones)"""
        j_ = dict({"id": "i" + slug, "slug": slug, "title": "t", "created": T0 - 5 if made is None else made, "status": "waiting",
                   "stage": "upload", "audio_seconds": secs, "options": {"runner": "claude", "style": "documentary"}}, **kw)
        jw(os.path.join(ST.PROJ, slug, "job.json"), j_)
        SG._CACHE.clear()
        return j_

    def start_(slug):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ST.main(["start", slug])
        return buf.getvalue().strip().splitlines(), jr(os.path.join(ST.PROJ, slug, "job.json"), {}) or {}

    def lanes_log(slug):
        try:
            return rd(ST.PROJ, slug, "job.log").count("[lanes] ")
        except OSError:
            return 0

    def forget():
        with contextlib.suppress(OSError):
            os.remove(LEDGER)
        SG._CACHE.clear()

    def keys_(lines):
        return re.findall(r"on yes \[([a-z0-9_]+)\]", NL.join(lines))
    running = lambda **kw: dict({"id": "x", "slug": "lc-x", "status": "running", "created": T0 - 5,
                                 "stages": {"fetch": {"status": "pending"}}}, **kw)
    try:
        YLM.update_stop, RR.ensure = (lambda *a, **k: None), (lambda *a, **k: {"state": "ok"})
        ok(not ST._own_ledger(SG) and LC._quiet(running()) == "" and LC.tip_off() is False,
           "a test's own projects folder: the member's ledger of suggestions is never read from it (sections A-H ran on that rule)")
        SG.PROJ = ST.PROJ                                       # from here: the suggestions' ledger of THIS temp studio
        SG.CHECKS.update(no_gemini=lambda c: False, match_fast=lambda c: True, image_first_any=lambda c: True,
                         slow_video=lambda c: True)             # (this PC's key / choices / footage times are never read here)
        forget()
        fm = next(f for f in SG.load_map()["features"] if f["key"] == LC.ADVICE)
        ok(LC.ADVICE == "more_lanes" and fm.get("told") == "lanes_tip" and fm.get("once")
           and fm.get("why_long", "").endswith("so several clips download at once - with 2 to 4 of them the footage takes about a third "
                                               "of the time. Proxies are paid by the GB; you buy and paste them yourself.")
           and fm["yes"].startswith("load the proxies-youtube skill, then the make-video skill's 'Offer parallel downloads' steps")
           and SG.check("no_proxy", {}) is True,
           "the map's more_lanes answer IS this advice, its words as main has them (the line before a long video, the yes) - it only "
           "names the request's mark of the line (told: lanes_tip), the one change needed for 'never the same offer twice a video'")

        # (1) a short video: the line at its start - then no more_lanes question at ITS finish
        mk("lc-short")
        out, jj = start_("lc-short")
        tip1 = jj.get("lanes_tip") or {}
        ok(sum(l.startswith("LANES TIP:") for l in out) == 1 and tip1.get("saves") == 34.6 and not tip1.get("asked")
           and lanes_log("lc-short") == 1 and LC._quiet(jj) == "",
           "nothing asked, nothing refused: the video's start says its LANES TIP line once (the console, the log, its card)")
        c_told = {"slug": "lc-short", "job": jj, "event": "video_done"}
        c_free = {"slug": "lc-old", "job": mk("lc-old", status="done"), "event": "video_done"}
        led_, now_ = SG.ledger(), time.time()
        b_told = SG.block("video_done", slug="lc-short", video="lc-short/out/v.mp4", job=jj, record=False)
        b_free = SG.block("video_done", slug="lc-old", video="lc-old/out/v.mp4", job=c_free["job"], record=False)
        ok(SG._quiet_reason(fm, c_told, led_, now_) == "told for this one" and SG._quiet_reason(fm, c_free, led_, now_) is None
           and "more_lanes" not in keys_(b_told) and "more_lanes" in keys_(b_free) and bool(b_told),
           f"at that video's finish the NEXT STEP question leaves more_lanes out (its start said it: told) - a slow video whose "
           f"start said nothing still gets it ({keys_(b_told)} / {keys_(b_free)})")

        # (2) a long video: the BEFORE YOU PLAN question IS its offer (main's own words) - no console line at its start, its log and card
        jl = mk("lc-long", secs=1500)
        tpl = LC.tip(1500, "documentary")
        ll = ST.long_lines("lc-long", jl)
        txt = NL.join(ll)
        src_ll = rd("app", "status.py").split("def long_lines(", 1)[1].split(NL + "def ", 1)[0]
        ok(bool(ll) and ll[0].startswith("BEFORE YOU PLAN") and keys_(ll) == ["more_lanes"]
           and "download at once - with 2 to 4 of them the footage takes about a third of the time. Proxies are paid by the GB" in txt
           and "lanecheck" not in src_ll and not hasattr(LC, "plan_words") and tpl.get("gain") == 1.3,
           "app.status show's BEFORE YOU PLAN question offers more lanes in main's own words (no number of this lane in it - main's "
           "call: the open point)")
        NV[0], PACE[0] = True, (1.0, 5)
        w2 = LC.tip_line(LC.tip(1500, "documentary"))
        GPU[0] = False
        w13 = LC.tip_line(LC.tip(1500, "documentary"))
        NV[0], PACE[0], GPU[0] = False, (1.5, 3), True
        ok("would save about 2.1 h of it" in w2 and "would save about 58 min of it" in w13,
           f"the start's own line: 2x only where the NVIDIA card really works (e) - 250 shots at 1 min = 2.1 h saved with it, 58 min "
           f"with a card that does not")
        ok(SG.put_since(LC.ADVICE, jl["created"]) and LC._quiet(jl) == "asked" and not SG.refused(LC.ADVICE),
           "the ledger knows it: more_lanes was put to the member since this request was made")
        out, jj = start_("lc-long")
        tl = jj.get("lanes_tip") or {}
        vw = J.view(dict(jj, status="running", stage="plan",
                         stages={k: {"label": l_, "status": "pending", "pct": 0, "detail": ""} for k, l_ in J.STAGES}), True)
        ok(not any(l.startswith("LANES TIP:") for l in out) and out[-1].startswith("lc-long running")
           and tl.get("asked") is True and tl.get("saves") == tpl.get("saves") and lanes_log("lc-long") == 1
           and "would save about" in rd(ST.PROJ, "lc-long", "job.log") and LC.card(dict(jj, stages={})) == {"tip": tl}
           and (vw.get("lanes") or {}).get("tip") == tl,
           f"its start prints NO LANES TIP - Claude never makes the offer twice for one video - but its log line and its card keep "
           f"the numbers (a batch queue or the night shift only prints that block: the owner's nudge still reaches the member) "
           f"({tl.get('saves')} min, asked)")
        out2, jj2 = start_("lc-long")
        ok(not any(l.startswith("LANES TIP:") for l in out2) and jj2.get("lanes_tip") == tl and lanes_log("lc-long") == 1,
           "started again (a resume): nothing new - the mark and the numbers stay")
        b_long = SG.block("video_done", slug="lc-long", video="lc-long/out/v.mp4", job=jj2, record=False)
        ok("more_lanes" not in keys_(b_long) and bool(b_long),
           f"and its finish does not ask more_lanes a second time either - also when the question was never answered ({keys_(b_long)})")
        mk("lc-before", made=T0 - 3600)
        mk("lc-after", made=time.time() + 5)
        o_b, j_b = start_("lc-before")
        o_a, j_a = start_("lc-after")
        ok(not any(l.startswith("LANES TIP:") for l in o_b) and (j_b.get("lanes_tip") or {}).get("asked") is True
           and (j_b.get("lanes_tip") or {}).get("saves") == 34.6 and lanes_log("lc-before") == 1
           and sum(l.startswith("LANES TIP:") for l in o_a) == 1 and (j_a.get("lanes_tip") or {}).get("saves") == 34.6
           and not (j_a.get("lanes_tip") or {}).get("asked"),
           "a request that waited while the question was asked gets no second offer in the chat minutes later (its log and card "
           "only); one made after it (still no proxy, the question not answered) gets its own line")

        # (2b) THE BALANCE on (studio/brain.py, behind its switch - a stand-in here): its estimate is its own, no 2-lane number
        keep_bk = ST.balance_kinds
        ST.balance_kinds = lambda slug, j, skip=(): {"shots": 250, "clips": 100, "photos": 150, "graphics": 0, "c": 90.0, "p": 15.0,
                                                     "minutes": 187.5, "planned": False}
        try:
            jb = mk("lc-bal", secs=1500, made=time.time() + 5)
            est_b = ST.footage_est("lc-bal", jb)
            r_b = LC.at_start("G/I: the balance", job=dict(jb, status="running", stages={}), secs=1500, style="documentary")
            ok(est_b == (250, 187.5) and LC._balanced(jb) is True and LC._balanced(None) is False
               and (r_b.get("tip") or {}) == {"lanes": 2, "saves": None, "why": "balance"} and len(r_b["lines"]) == 1
               and "no 2-lane time is measured for that mix yet" in r_b["lines"][0] and "would save" not in r_b["lines"][0]
               and '"set up my proxy lanes"' in r_b["lines"][0],
               "THE BALANCE decides a video's clips and photos (main's switch, off until its A/B): the 2-lane gain was measured on "
               "today's footage runs - so the line at the start says NO number for that mix (never one nobody measured), the advice "
               "itself stays")
            old_b = LC.tip(1500, "documentary")                 # (a number said before THE BALANCE applied to this video)
            jk = dict(jb, status="running", stages={}, lanes_tip=old_b)
            r_k = LC.at_start("G/I: the balance, said before", job=jk, secs=1500, style="documentary")
            r_ka = LC.at_start("G/I: asked, said before", job=dict(jk, lanes_tip=dict(old_b, asked=True)), secs=1500, style="documentary")
            ok(bool(old_b.get("saves")) and r_k.get("tip") == {"lanes": 2, "saves": None, "why": "balance"} and r_k["lines"] == []
               and r_k["log"] == [] and r_ka.get("tip") == {"lanes": 2, "saves": None, "why": "balance", "asked": True}
               and LC.card(dict(jk, lanes_tip=r_k["tip"])) == {"tip": r_k["tip"]},
               f"a video whose line was said before THE BALANCE applied to it (an Autopilot run's request at its render, a chat "
               f"video resumed after the switch went on): its older number is not kept - its card says none either, nothing is said "
               f"twice ({old_b.get('saves')} min before)")
            env(n=0, more=["YTA_BALANCE=1"])                    # (THE BALANCE's own switch on, in this world's .env - read as the brain
            from studio import brain as BRN                     #  reads it: studio.brain.balance_on)
            keep_ms = AP._may_start_studio
            AP._may_start_studio = lambda: True                 # (Autopilot's own hook, in this temp world)
            try:
                run_b = {"id": "lc-bal-run", "kind": "long", "style": "documentary", "minutes": 10}
                AP._lanes_start_check(run_b)
                r_apb = LC.at_start("autopilot lc-bal-run", secs=600, style="documentary")
                r_nst = LC.at_start("autopilot lc-bal-nostyle", secs=600)
                r_own = LC.at_start("autopilot lc-bal-gta", secs=600, style="gta_countdown")
                r_com = LC.at_start("autopilot lc-bal-movie", secs=600, style="movie")
            finally:
                AP._may_start_studio = keep_ms
            log_b = NL.join(str(m_) for _t, m_ in run_b.get("log") or [])
            ok(BRN.balance_on() is True and r_apb.get("tip") == {"lanes": 2, "saves": None, "why": "balance"}
               and r_nst.get("tip") == r_apb["tip"] and run_b.get("lanes_tip") == r_apb["tip"]
               and r_apb.get("log") == [LC.tip_log(r_apb["tip"])] and "would save" not in NL.join(r_apb["log"] + r_apb["lines"])
               and "[lanes] no download proxy on this PC" in log_b and "would save" not in log_b
               and not re.search(r"\d+ min\b|\d+(?:\.\d+)? h\b", log_b),
               f"...and Autopilot's run start (no request yet: THE BALANCE decides its mix at the render - studio.autopilot "
               f"_lanes_start_check, at_start with no job): its switch on, the run's tip and its run log carry no number, and its "
               f"request takes none to its render ({log_b[:120]})")
            ok((r_own.get("tip") or {}).get("saves") == 34.6 and (r_com.get("tip") or {}).get("saves") == 34.6,
               "...a style THE BALANCE never mixes (GTA 6, a commentary style: their footage is the work - the brain's own style test) "
               "keeps its number there")
        finally:
            ST.balance_kinds = keep_bk
            env(n=0)                                            # (the switch off again: this world's .env as the section made it)
        ok(LC._balanced(mk("lc-nobal")) is False and LC._balanced(None) is False
           and LC.at_start("autopilot lc-run-off", secs=600, style="documentary")["tip"].get("saves") == 34.6
           and LC.at_start("a resume, its length not known", job=dict(mk("lc-keep"), status="running", stages={}, lanes_tip=old_b),
                           secs=None, style="documentary")["tip"] == old_b,
           "(the switch off - today: the numbers as above, Autopilot's run start too; a fresh tip that only lacks the video's length "
           "keeps the number said before)")

        # (3) their yes: recorded in the same ledger - a later video still says its line while no proxy is saved
        b_held = SG.block("video_done", slug="lc-short", video="lc-short/out/v.mp4", job=c_told["job"])   # (its NEXT STEP, still open)
        SG.said(LC.ADVICE, "yes")
        led_h, kh = SG.ledger(), keys_(b_held)
        mk("lc-yes", made=time.time() + 5)
        o_y, j_y = start_("lc-yes")
        ok(not SG.refused(LC.ADVICE) and sum(l.startswith("LANES TIP:") for l in o_y) == 1 and LC._quiet(j_y) == "",
           "a yes is no refusal: the next video (still no proxy saved) says its own line - with proxies saved there is none at all")
        ok(bool(kh) and LC.ADVICE not in kh and led_h["last"]["keys"] == kh and not led_h["i"]
           and not any((led_h["f"].get(k) or {}).get(x) for k in kh for x in ("said", "skip"))
           and all(SG._quiet_reason(f_, {"event": "video_done", "slug": "lc-next", "job": {}}, led_h, time.time() + 30 * 86400) is None
                   for f_ in SG.load_map()["features"] if f_["key"] in kh and f_.get("once")),
           f"...and that yes, said at a video's start outside any question, answers nothing of the question still open (the last "
           f"video's NEXT STEP that a batch queue holds): its answers stay as they were - a one-time choice there is not 'asked "
           f"once' ({kh})")

        # (4) their no ends the line everywhere - for good
        SG.said(LC.ADVICE, "no")
        SG._CACHE.clear()
        mk("lc-no", made=time.time() + 5)
        o_n, j_n = start_("lc-no")
        r_ap = LC.at_start("autopilot lc-run", secs=600, style=None)
        runs_ = [{"id": "r1", "stage": "voice", "lanes_tip": tip1}, {"id": "r2", "stage": "script"}]
        st_ln = NL.join(LC.status_lines())
        ok(SG.refused(LC.ADVICE) and LC._quiet() == "no" and LC._quiet(j_n) == "no" and LC.tip_off() is True
           and not any(l.startswith("LANES TIP:") for l in o_n) and "lanes_tip" not in j_n and lanes_log("lc-no") == 0
           and o_n[-1].startswith("lc-no running"),
           "the member said no to more download lanes (python -m studio.suggest said more_lanes no): the next video's start says "
           "nothing - no console line, no log line, nothing kept for a card")
        ok(r_ap == {"lines": [], "log": [], "tip": None, "started": False}
           and LC.card(running(lanes_tip=tip1)) is None and LC.card(running(status="queued", lanes_tip=tip1)) is None
           and AP._lanes_runs(runs_) == [{"id": "r1", "stage": "voice"}, {"id": "r2", "stage": "script"}] and "lanes_tip" in runs_[0]
           and "the member said no to more download lanes" in st_ln,
           "...Autopilot's runs neither; a card that carried the line from before their no loses it (My videos, and Autopilot's "
           "making card - the page gets its runs without the tip, their files untouched); `lanecheck status` says why")
        ok("more_lanes" not in keys_(SG.block("video_done", slug="lc-old", video="lc-old/out/v.mp4", job=c_free["job"], record=False))
           and "more_lanes" not in keys_(SG.block(SG.LONG, slug="lc-long", job=jl, record=False, extra={"estimate": "6.3 h"})),
           "and the suggestions never ask it again either (asked once): one answer, kept by both")
        forget()
        ok(LC._quiet() == "" and LC.tip_off() is False and LC.card(running(lanes_tip=tip1)) == {"tip": tip1}
           and AP._lanes_runs(runs_) is runs_, "(no such answer in the ledger: the line and its card are back - nothing else decides it)")

        # (5) the question not picked is no refusal; later and all suggestions off are
        jq = mk("lc-pick", secs=1500, made=time.time() - 1)
        ST.long_lines("lc-pick", jq)
        SG.said("none")
        nxt = running(created=time.time() + 5)
        ok(not SG.refused(LC.ADVICE) and LC._quiet() == "" and LC._quiet(jq) == "asked" and LC._quiet(nxt) == ""
           and len(LC.at_start("next video", job=nxt, secs=600)["lines"]) == 1
           and keys_(SG.block(SG.LONG, slug="lc-pick", job=jq, record=False, extra={"estimate": "6.3 h"})) == [],
           "the BEFORE YOU PLAN question not picked (\"No, make it as it is\", or the free key taken instead - said none): the "
           "QUESTION is never asked again (asked once) and that video gets no console line - but it is no refusal of proxies: the "
           "next video says its own plain line (the owner: nudge every member with no proxy lane), until a proxy is saved or they "
           "say no")
        forget()
        SG.said(LC.ADVICE, "later")
        ok(SG.refused(LC.ADVICE) and not SG.refused(LC.ADVICE, now=time.time() + (SG.LATER_DAYS + 1) * 86400) and LC._quiet() == "no",
           "\"later\": quiet while it holds (2 days), then the line comes back")
        forget()
        led_ = SG.ledger()
        led_["off"] = True
        SG._save(led_)
        ok(SG.refused(LC.ADVICE) and LC._quiet() == "no" and LC.at_start("off", job=running(), secs=600)["lines"] == [],
           "all suggestions turned off (python -m studio.suggest off): no LANES TIP either")
        forget()
        ok(not SG.put_since(LC.ADVICE, T0) and not SG.put_since(LC.ADVICE, 0) and not SG.put_since(LC.ADVICE, None)
           and LC._quiet(running(created=0.0)) == "" and LC._quiet(running(created=None)) == "",
           "a request with no known making time is never taken for an asked one")

        # (6) a PC WITH proxies: nothing of this story applies - the lanes are tested, no tip, no mark
        L = env(n=1)
        SG.said(LC.ADVICE, "no")
        mk("lc-px", made=time.time() + 5)
        o_p, j_p = start_("lc-px")
        ok(len(SPAWNS) == 1 and "lanes_tip" not in j_p and not any(l.startswith("LANES TIP:") for l in o_p),
           "with a proxy saved the start tests the lanes as before - whatever the ledger says about more lanes")
        src_a, sk_ = rd("studio", "autopilot.py"), rd(".claude", "skills", "proxies-youtube", "SKILL.md")
        mv_ = rd(".claude", "skills", "make-video", "SKILL.md")
        ok('"runs": _lanes_runs(rs[:30])' in src_a and "studio.suggest said more_lanes yes" in sk_,
           "the hooks: Autopilot's page gets its runs through _lanes_runs; the proxies-youtube skill records the answer in the one "
           "ledger")
        ok(("After a slow video on a PC with no proxy the NEXT STEP block makes this offer itself (`more_lanes`, once in all): when "
            "you already made it at the footage step, record their answer - `python -m studio.suggest said more_lanes yes` / `no` - "
            "so it is never asked twice.") in mv_ and not re.search(r"LANES TIP|lanes_tip|lanecheck|LANE TEST", mv_),
           "the make-video skill keeps main's 'Offer parallel downloads' sentence byte for byte - this lane adds nothing to it (the "
           "skill's 'Rushes first for named subjects' needs that room under KEEP 19,000: review 2026-12-02)")
        ok(all("This line IS the speed offer of this video" in w_ and "never make it a second time for it (a blocked home IP is "
               "still said when it happens)" in w_ for w_ in (w2, w13))
           and "a video gets this speed offer once (a blocked home IP is still said)" in sk_
           and fm.get("told") == "lanes_tip" and '"told": "lanes_tip"' in rd("library", "suggest.json"),
           "the once-a-video rule is said in the three other places: the LANES TIP line itself, the proxies-youtube skill's bullet "
           "and the map's 'told' mark (a video whose start said the line is not asked more_lanes at its finish - (1) above)")
    finally:
        SG.PROJ = keep_sg[0]
        SG.CHECKS.clear()
        SG.CHECKS.update(keep_sg[1])
        YLM.update_stop, RR.ensure = keep_sg[2], keep_sg[3]
        if keep_sg[4] is not None:
            os.environ["YTA_NO_SUGGEST"] = keep_sg[4]
        SG._CACHE.clear()

shutil.rmtree(TMP, ignore_errors=True)
if BAD:
    print(f"FAILED: {len(BAD)} of {N[0]} checks")
    for b_ in BAD:
        print(f"  - {b_}")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
