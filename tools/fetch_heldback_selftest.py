"""Selftest: the durable YouTube fix, unit 2 (handoffs/assets/ytdlp_durable_fix.md B1-B5 + C1-C3) - studio.fetch tells 'YouTube
held HD back' from 'a low-res upload' in the same answer, never takes the slower way into it, asks once without the lane's own
login, sets a lane aside after HELD_LIMIT held-back answers in a row (the IP's, not the videos'), and says it plainly; app.status
check's YOUTUBE line. The REAL yt-dlp (its options, its logger, its format choice): only YouTube's answers are made up (a subclass
of yt_dlp.YoutubeDL whose urlopen raises - nothing goes out); temp projects only.
    .venv\\Scripts\\python.exe tools\\fetch_heldback_selftest.py      -> "ALL OK (N checks)" or the failed checks (exit 1)
T2: the ladder (1 format at 360p = HELD BACK; 8 formats, max 480p = a low-res upload; HD = an answer), no second lookup (no slower
    way), a lane's streak (a burst fires at the 5th in a row, never before, never on a lane with 2; its videos leave _NOHD), the
    home internet's pause (waited out, at most HELD_WAIT_MAX_S, then skipped with its own reason), a proxy lane set aside, the
    stand-ins' reason (skipped_ids, the summary line).
T3: the no-cookie retry (a lane's own login first: 'not available' / the solver crash / HELD BACK -> asked once signed out; a bot
    check on that retry is never counted and switches the retries off for the lane); the logger's hints, each once.
T4: app.status check: the YOUTUBE line + its verdict (ytdeps ensure / --retry-skipped), the lanes' text kept for login stand-ins,
    the home internet's HD pause while running.
"""
import contextlib, copy, io, json, os, shutil, sys, tempfile, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES"):
    os.environ.pop(k, None)                                  # the member's own settings never leak into the dry run
os.environ["YTA_NO_AUTOPILOT"] = "1"
with contextlib.suppress(Exception):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from studio import fetch as F, netproxy  # noqa: E402
import yt_dlp  # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what, flush=True)
    else:
        print("  ok ", what, flush=True)


TMP = tempfile.mkdtemp(prefix="fetch_heldback_selftest_")
REAL = yt_dlp.YoutubeDL


def fmt(itag, w, h, v, a="none", ext="mp4", tbr=1000):
    return {"format_id": str(itag), "url": f"https://rr1---sn-test.googlevideo.invalid/videoplayback?itag={itag}", "ext": ext,
            "width": w, "height": h, "vcodec": v, "acodec": a, "protocol": "https", "tbr": tbr, "fps": 30 if h else None}


HD = [fmt(18, 640, 360, "avc1.42001E", "mp4a.40.2"), fmt(136, 1280, 720, "avc1.4d401f"), fmt(137, 1920, 1080, "avc1.640028"),
      fmt(140, None, None, "none", "mp4a.40.2", "m4a", 130)]
HELD = [fmt(18, 640, 360, "avc1.42001E", "mp4a.40.2"), HD[-1]]          # the probe's made-for-kids answer: format 18 only (P6)
LOWRES = [fmt(160 + i, 256 + 64 * i, h, "avc1.4d401f") for i, h in enumerate((144, 144, 240, 240, 360, 360, 480, 480))] + [HD[-1]]
NA_TXT = "ERROR: [youtube] {vid}: This video is not available"
BOT_TXT = "ERROR: [youtube] {vid}: Sign in to confirm you're not a bot. Use --cookies-from-browser or --cookies for the authentication."
SOLVER_TXT = "[youtube] {vid}: n challenge solving failed: TypeError: e.split is not a function"


class FakeYT(REAL):
    """the real yt_dlp.YoutubeDL: only YouTube's answer is made up - cfg[vid] (signed out) / cfg_login[vid] (with a cookiefile):
    "hd", "held", "lowres", "na", "na_solver", "bot"; every look recorded"""
    cfg, cfg_login, looks = {}, {}, []
    lk = threading.Lock()

    def urlopen(self, *a, **k):
        raise RuntimeError("no network in this selftest")

    def extract_info(self, url, download=True, ie_key=None, extra_info=None, process=True, force_generic_extractor=False):
        vid = url.rsplit("v=", 1)[1]
        login = bool(self.params.get("cookiefile"))
        kind = (FakeYT.cfg_login if login else FakeYT.cfg).get(vid, FakeYT.cfg.get(vid, "hd"))
        with FakeYT.lk:
            FakeYT.looks.append((vid, "login" if login else "plain", netproxy.proxy()))
        if kind in ("na", "na_solver"):
            if kind == "na_solver":
                self.report_warning(SOLVER_TXT.format(vid=vid))
            raise yt_dlp.utils.DownloadError(NA_TXT.format(vid=vid))
        if kind == "bot":
            raise yt_dlp.utils.DownloadError(BOT_TXT.format(vid=vid))
        fm = {"held": HELD, "lowres": LOWRES}.get(kind, HD)
        raw = {"id": vid, "title": f"Film {vid}", "channel": "Someone", "duration": 600, "formats": copy.deepcopy(fm),
               "extractor": "youtube", "extractor_key": "Youtube", "webpage_url": url, "original_url": url,
               "webpage_url_basename": "watch", "webpage_url_domain": "youtube.com"}
        return self.process_ie_result(raw, download=download) if process else raw


def looks(vid):
    return [x for x in FakeYT.looks if x[0] == vid]


SAID = []
_say0 = netproxy.say
netproxy.say = lambda *a, **k: SAID.append(" ".join(str(x) for x in a))
yt_dlp.YoutubeDL = FakeYT
_base0, _lc0, _proxy0, _mark0 = F._yt_base, netproxy.lane_cookies, netproxy.proxy, netproxy.mark_slow
LANE = [""]
netproxy.proxy = lambda: LANE[0]
MARKED = []
netproxy.mark_slow = lambda why: (MARKED.append((LANE[0], why)) or True) if LANE[0] else False
F._yt_base = lambda own_login=None: {"quiet": True, "no_warnings": False, "logger": F._YtLog(), "retries": 0,
                                     "extractor_retries": 0, "socket_timeout": 5}


def fresh():
    F._ytf_reset()
    F._LOOK.clear(); F._NOHD.clear()
    F._YtLog.said.clear()
    F._BOT.pop("slow", None)
    FakeYT.cfg.clear(); FakeYT.cfg_login.clear(); FakeYT.looks.clear()
    SAID.clear(); MARKED.clear()
    LANE[0] = ""


try:
    # ================================================================== T2: the ladder, no slower way, the streak, the pause
    print("T2. the ladder: HELD BACK vs a low-res upload vs HD, from the same answer (no extra request)")
    fresh()
    FakeYT.cfg.update(vHELD="held", vLOW="lowres", vHD="hd")
    try:
        F._lookup("vHELD"); e1 = None
    except Exception as e:                                    # noqa: BLE001
        e1 = e
    ok(isinstance(e1, F.HeldBack) and "YouTube offered 1 video format, max 360p" in str(e1) and len(looks("vHELD")) == 1,
       f"1 format at 360p: HeldBack, its ladder named, ONE request ({type(e1).__name__}: {e1})")
    ok("vHELD" in F._NOHD and F._YTF["held"] == 1, "  ...an isolated one stays the video's (_NOHD, as before) - counted on its lane")
    try:
        F._lookup("vLOW"); e2 = None
    except Exception as e:                                    # noqa: BLE001
        e2 = e
    ok(e2 is not None and not isinstance(e2, F.HeldBack) and "a low-res upload: 8 video formats, max 480p" in str(e2)
       and "vLOW" in F._NOHD and F._YTF["lowres"] == 1 and F._YTF["held"] == 1,
       f"8 formats, max 480p: a low-res upload - the upload's own answer, never a HELD BACK verdict ({e2})")
    info = F._lookup("vHD")
    ok(info.get("url") and info.get("height") in (720, 1080) and F._HELD.get("") == [],
       f"an HD ladder: the answer with its stream ({info.get('format_id')}, {info.get('height')}p) - the lane's streak starts again")
    ok(F._doomed("Requested format is not available (YouTube offered 1 video format, max 360p)") and not F._passing(str(e1)),
       "a HeldBack keeps the words _doomed knows (no slower way, no new search of it)")

    class _NoProc:
        def extract_info(self, url, download=False):
            return {"url": "x"}
    try:
        F._extract(_NoProc(), "https://www.youtube.com/watch?v=x"); e0 = None
    except TypeError as e:
        e0 = e
    ok(isinstance(e0, TypeError), "(round 2) _extract has no fallback for a stand-in without process= - the selftests' fakes take it")
    print("   no slower way into a held-back answer (B2)")
    FakeYT.looks.clear()
    try:
        F.yt_download("vHELD2" if FakeYT.cfg.update(vHELD2="held") is None else "", os.path.join(TMP, "x.mp4"), 0, 5)
        e3 = None
    except Exception as e:                                    # noqa: BLE001
        e3 = e
    ok(isinstance(e3, F.HeldBack) and len(looks("vHELD2")) == 1 and not os.path.exists(os.path.join(TMP, "x.mp4")),
       f"yt_download: HeldBack re-raised after ONE lookup - the slower way never asks the same players again ({looks('vHELD2')})")

    print("   a lane's streak: HELD_LIMIT in a row = the connection's answer")
    fresh()
    LANE[0] = "http://lane1.invalid:8080"                     # (a proxy lane: set aside through netproxy.mark_slow)
    seq = ["h1", "h2", "h3", "ok1", "h4", "h5", "h6"]          # 3 in a row, an HD answer, 3 more: never a burst
    for v in seq:
        FakeYT.cfg[v] = "hd" if v.startswith("ok") else "held"
        with contextlib.suppress(Exception):
            F._lookup(v)
    ok(not MARKED and not F._YTF["bursts"] and all(v in F._NOHD for v in ("h1", "h2", "h3", "h4", "h5", "h6")),
       "3 in a row, an HD answer, 3 in a row: no burst - each verdict the video's own")
    bursts = []
    for v in ("h7", "h8"):                                    # the 4th and 5th in a row (h4-h6 before them)
        FakeYT.cfg[v] = "held"
        try:
            F._lookup(v)
        except F.HeldBack as e:
            bursts.append(e.burst)
    ok(bursts == [False, True] and MARKED and MARKED[0][0] == "http://lane1.invalid:8080",
       f"the 5th in a row tips it: this lane is set aside (netproxy.mark_slow), said once ({bursts}, {len(MARKED)})")
    ok(not any(v in F._NOHD for v in ("h4", "h5", "h6", "h7", "h8")) and all(v in F._NOHD for v in ("h1", "h2", "h3"))
       and all(F._HELD_LANE.get((v, LANE[0])) for v in ("h4", "h5", "h6", "h7", "h8")),
       "  ...the burst's 5 videos leave _NOHD (another lane asks them), this lane keeps their verdict until its pause ends")
    FakeYT.looks.clear()
    try:
        F._lookup("h5"); e4 = None
    except Exception as e:                                    # noqa: BLE001
        e4 = e
    ok(isinstance(e4, F.HeldBack) and e4.cached and not looks("h5"), "  ...on its own lane: no request, its kept verdict (cached)")
    LANE[0] = "http://lane2.invalid:8080"
    FakeYT.cfg["h5"] = "hd"
    ok((F._lookup("h5") or {}).get("url") and looks("h5"), "  ...another lane asks that video itself - and gets it in HD")
    FakeYT.cfg.update(l2a="held", l2b="held", l2c="hd")
    for v in ("l2a", "l2b", "l2c"):
        with contextlib.suppress(Exception):
            F._lookup(v)
    ok(len(MARKED) == 1 and len(F._YTF["bursts"]) == 1, "a lane with 2 in a row (then HD): never set aside")
    ok(F._passing(f"Requested format is not available - {F.FMT_SKIP} earlier this run"),
       "a burst's verdict counts as passing (a later search asks again)")

    print("   the home internet alone: its pause is waited out (bounded), then skipped with its own reason")
    fresh()
    for i in range(5):
        FakeYT.cfg[f"m{i}"] = "held"
        with contextlib.suppress(Exception):
            F._lookup(f"m{i}")
    fm = F._BOT.get("fmt")
    ok(fm and fm[1] - time.time() > 500 and F._YTF["bursts"] and F._YTF["bursts"][0]["lane"] == "your own internet",
       f"5 in a row on the home internet: a {round((fm[1] - time.time()) / 60) if fm else '?'}-min pause (no other lane)")
    F._BOT["fmt"] = (fm[0], time.time() + 0.4)                # (the pause, shortened: the run waits it out)
    FakeYT.cfg["after"] = "hd"
    t0 = time.time()
    F._RUNS["n"] += 1                                         # (round 2: only a footage run waits - fetch() counts itself here)
    try:
        got = F._lookup("after")
    finally:
        F._RUNS["n"] -= 1
    ok(got.get("url") and 0.3 < time.time() - t0 < 5 and "fmt" not in F._BOT and "fmt_wait" not in F._NOW
       and any("waiting" in s and "not stuck" in s for s in SAID),
       f"  ...the next lookup WAITS the pause out (said: not stuck), then asks again ({time.time() - t0:.1f} s)")
    F._BOT["fmt"] = (fm[0], time.time() + 600)
    F._HELD_W["s"] = F.HELD_WAIT_MAX_S                       # (this run's wait budget spent)
    FakeYT.cfg["later"] = "hd"
    try:
        F._lookup("later"); e5 = None
    except Exception as e:                                    # noqa: BLE001
        e5 = e
    ok(isinstance(e5, F.HeldPause) and isinstance(e5, F.YouTubeBlocked) and e5.skip_why == F.FMT_SKIP and not looks("later"),
       f"  ...past HELD_WAIT_MAX_S a run: skipped (HeldPause - its stand-ins say why), no request ({e5})")
    F._BOT.pop("fmt", None)
    print("   (round 2) the last lane alive waits its pause out - never set aside (M3); only a footage run waits")
    fresh()
    keep_alone = F._lane_alone
    F._lane_alone = lambda: True
    LANE[0] = "http://lone.invalid:8080"
    try:
        for i in range(5):
            FakeYT.cfg[f"z{i}"] = "held"
            with contextlib.suppress(Exception):
                F._lookup(f"z{i}")
        fz = F._BOT.get("fmt")
        ok(not MARKED and fz and len(fz) > 2 and fz[2] == LANE[0] and F._YTF["bursts"],
           f"M3: 5 in a row on the run's last lane alive: never set aside (the run would have no lane) - its own pause ({fz and fz[2]})")
        F._BOT["fmt"] = (fz[0], time.time() + 0.4, fz[2])
        FakeYT.cfg["za"] = "hd"
        F._RUNS["n"] += 1
        try:
            t0 = time.time()
            got = F._lookup("za")
            dt = time.time() - t0
        finally:
            F._RUNS["n"] -= 1
        ok(got.get("url") and 0.3 < dt < 5 and any("waiting" in s and "not stuck" in s for s in SAID),
           f"  ...its lookups WAIT the pause out, then ask again ({dt:.1f} s)")
        F._BOT["fmt"] = (fz[0], time.time() + 600, fz[2])
        LANE[0] = "http://other.invalid:8080"
        FakeYT.cfg["zb"] = "hd"
        t0 = time.time()
        ok((F._lookup("zb") or {}).get("url") and time.time() - t0 < 3, "  ...another lane never waits for that lane's pause")
        LANE[0] = fz[2]
        FakeYT.cfg["zc"] = "hd"
        t0 = time.time()
        try:
            F._lookup("zc"); e6 = None
        except Exception as e:                                # noqa: BLE001
            e6 = e
        ok(isinstance(e6, F.HeldPause) and time.time() - t0 < 3 and not looks("zc"),
           "  ...a lookup outside a footage run never waits (another tool goes on at once, without YouTube)")
    finally:
        F._lane_alone = keep_alone
        F._BOT.pop("fmt", None)
        LANE[0] = ""
    keep_l = (netproxy.lanes, netproxy._cur, netproxy._ldown)
    try:
        netproxy.lanes = lambda every=False: [{"id": "la", "proxy": "http://la.invalid:1", "n": 1},
                                              {"id": "lb", "proxy": "http://lb.invalid:1", "n": 2}]
        netproxy._cur = lambda: {"id": "la", "proxy": "http://la.invalid:1", "n": 1}
        netproxy._ldown = lambda ln: False
        F._BOT_N.pop("lb", None)
        alive_b = not F._lane_alone()
        F._BOT_N["lb"] = F.SPARE_BOT_LIMIT
        ok(alive_b and F._lane_alone(), "(round 3) a lane the run retired for bot checks is no live lane: the other one is the last")
    finally:
        netproxy.lanes, netproxy._cur, netproxy._ldown = keep_l
        F._BOT_N.pop("lb", None)
    print("   the stand-ins' reason")
    reg = {"1": {"platform": "photo", "yt_skipped": F.FMT_SKIP}, "2": {"platform": "card", "kind": "card", "yt_skipped": F.FMT_SKIP},
           "3": {"platform": "youtube"}, "4": {"platform": "photo", "yt_skipped": "bot checks / a throttled IP"}}
    plan = {"shots": [{"id": i} for i in (1, 2, 3, 4)]}
    ids = F.skipped_ids("x", reg, plan)
    why = F._skip_reason(reg, ids)
    line = F.skipped_line("myslug", len(ids), None, why)
    ok(ids == [1, 2, 4] and why == "YouTube held back HD on this connection" and "Refresh the proxies' logins" not in line
       and "--retry-skipped" in line, f"stand-ins with the burst's reason: listed for --retry-skipped, worded by it ({line[:110]})")
    reg2 = {"4": {"platform": "photo", "yt_skipped": "bot checks / a throttled IP"}}
    ok(F._skip_reason(reg2, [4]) == "no download lane left" and "Refresh the proxies' logins" in F.skipped_line("s", 1, [],
                                                                                                           "no download lane left"),
       "login / lane stand-ins keep their words (refresh the logins)")

    # ================================================================== T3: the no-cookie retry, the logger's hints
    print("T3. a lane's own login first: asked once signed out when it fails in a way signed out may not")
    fresh()
    LANE[0] = "http://lane3.invalid:8080"
    CK = os.path.join(TMP, "lane3.cookies.txt")
    open(CK, "w").write("# Netscape HTTP Cookie File\n")
    F._yt_base = lambda own_login=None: {"quiet": True, "no_warnings": False, "logger": F._YtLog(), "retries": 0,
                                         "extractor_retries": 0, "socket_timeout": 5, "cookiefile": CK}
    netproxy.lane_cookies = lambda: CK
    FakeYT.cfg_login["p7"] = "na_solver"; FakeYT.cfg["p7"] = "hd"   # (P7 vs P8: signed in 'not available', signed out 1080p)
    got = F._lookup("p7")
    ok(got.get("url") and [x[1] for x in looks("p7")] == ["login", "plain"] and F._YTF["nock_ok"] == 1,
       f"'not available' + the solver crash with the lane's login: once signed out - its HD answer kept ({[x[1] for x in looks('p7')]})")
    ok(sum("crashed yt-dlp's puzzle solver" in s for s in SAID) == 1 and not any("Usual causes: Node.js missing" in s for s in SAID),
       "  ...the logger said the true hint once (YouTube's new player crashed the solver - not Node / GitHub / antivirus)")
    FakeYT.cfg_login["hb"] = "held"; FakeYT.cfg["hb"] = "hd"
    ok(F._lookup("hb").get("url") and [x[1] for x in looks("hb")] == ["login", "plain"], "HELD BACK with the login: signed out too")
    bot0 = F._bot_n()
    FakeYT.cfg_login["b1"] = "na"; FakeYT.cfg["b1"] = "bot"
    try:
        F._lookup("b1"); e6 = None
    except Exception as e:                                    # noqa: BLE001
        e6 = e
    ok(e6 is not None and "not available" in str(e6) and F._bot_n() == bot0 and F._NOCK.get(LANE[0]) == "off",
       f"a bot check on that retry: never counted toward the lane's limit, retries off for this lane ({e6}, bots {F._bot_n()})")
    FakeYT.cfg_login["b2"] = "na"; FakeYT.cfg["b2"] = "hd"
    with contextlib.suppress(Exception):
        F._lookup("b2")
    ok([x[1] for x in looks("b2")] == ["login"], "  ...the next one on that lane is asked with its login only")
    F._NOCK.clear()
    for i in range(F.NOCK_MAX + 1):
        FakeYT.cfg_login[f"r{i}"] = "na"; FakeYT.cfg[f"r{i}"] = "na"
        with contextlib.suppress(Exception):
            F._lookup(f"r{i}")
    ok([len(looks(f"r{i}")) for i in range(F.NOCK_MAX + 1)] == [2] * F.NOCK_MAX + [1], f"at most {F.NOCK_MAX} such retries a lane a run")
    netproxy.lane_cookies = _lc0
    F._yt_base = lambda own_login=None: {"quiet": True, "no_warnings": False, "logger": F._YtLog(), "retries": 0,
                                         "extractor_retries": 0, "socket_timeout": 5}
    print("   the logger's hints - each said once")
    fresh()
    lg = F._YtLog()
    for _ in range(3):
        lg.warning("[youtube] abc: No supported JavaScript runtime could be found. YouTube extraction without a JS runtime ...")
        lg.warning("[youtube] abc: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript "
                   "runtime and challenge solver script distribution installed.")
    ok(sum("JavaScript runtime it can use" in s and "22" in s for s in SAID) == 1 and F._YTF["nojs"] == 3,
       "'No supported JavaScript runtime' (Node below 22): the Node 22 hint, once - silent before")
    ok(sum("Usual causes: Node.js missing" in s for s in SAID) == 1,
       "the old n-challenge hint stays for its own causes (GitHub, antivirus), once")
    fresh()
    lg = F._YtLog()
    F._WARN.l = []                                            # (round 3: inside one lookup - its own warnings decide)
    try:
        lg.warning(SOLVER_TXT.format(vid="abc"))
        lg.warning("[youtube] abc: n challenge solving failed: Some formats may be missing. Ensure you have a supported JavaScript "
                   "runtime and challenge solver script distribution installed.")
    finally:
        F._WARN.l = None
    ok(sum("crashed yt-dlp's puzzle solver" in s for s in SAID) == 1 and not any("Usual causes: Node.js missing" in s for s in SAID),
       "(round 2, C1) the solver crash + yt-dlp's generic warning after it (a real yt-dlp warns twice): the solver hint only")

    # ================================================================== T4: app.status check
    print("T4. app.status check: the YOUTUBE line and its verdict")
    from app import status as STA  # noqa: E402
    PJ = os.path.join(TMP, "projects")
    keep_proj = STA.PROJ
    STA.PROJ = PJ
    now = time.time()

    def proj(slug, fr, reg):
        d = os.path.join(PJ, slug)
        os.makedirs(d, exist_ok=True)
        json.dump(fr, open(os.path.join(d, "fetch_run.json"), "w", encoding="utf-8"))
        json.dump(reg, open(os.path.join(d, "sources.json"), "w", encoding="utf-8"))
        json.dump({"shots": [{"id": int(k)} for k in reg]}, open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
        json.dump({"slug": slug, "status": "running", "options": {}}, open(os.path.join(d, "job.json"), "w", encoding="utf-8"))

    base_fr = {"how": "done", "started": now - 3600, "ended": now - 120, "beat": now - 120, "n": 3, "done": 3, "pid": 4242424}
    proj("burst", dict(base_fr, yt_fmt={"held": 9, "lowres": 1, "bursts": [{"lane": "your own internet", "from": "20:19", "to": "20:29",
                                                                          "n": 5}], "yt_dlp": "2026.10.26", "node": "v26.10.0"}),
         {"1": {"platform": "photo", "yt_skipped": F.FMT_SKIP}, "2": {"platform": "youtube"}, "3": {"platform": "card", "kind": "card"}})
    out = "\n".join(STA.check("burst"))
    ok("YOUTUBE: 9 held back, 1 low-res uploads, bursts your own internet 20:19-20:29" in out
       and "because YouTube downloads failed on this PC" in out and "--retry-skipped" in out and "cookie" not in out.lower(),
       "a burst's stand-ins: the YOUTUBE line + a verdict naming the burst and --retry-skipped - never a cookies hint")
    proj("old", dict(base_fr, yt_fmt={"held": 4, "old": "yt-dlp 2026.8.19 is older than the studio's tested 2026.10.26",
                                      "yt_dlp": "2026.8.19"}),
         {"1": {"platform": "photo", "yt_skipped": F.OLD_SKIP}, "2": {"platform": "youtube"}})
    out = "\n".join(STA.check("old"))
    ok("python -m studio.ytdeps ensure" in out and "--retry-skipped" in out and "YOUTUBE:" in out and "cookie" not in out.lower(),
       "an old yt-dlp's stand-ins: the verdict names python -m studio.ytdeps ensure, then --retry-skipped")
    proj("lanes", dict(base_fr, lanes_out=[{"n": 2, "why": "stale"}]),
         {"1": {"platform": "photo", "yt_skipped": "bot checks / a throttled IP"}, "2": {"platform": "youtube"}})
    out = "\n".join(STA.check("lanes"))
    ok("YOUTUBE:" not in out and "no download lane was left" in out, "login / lane stand-ins: the lanes' text as before")
    proj("mixed", dict(base_fr, yt_fmt={"held": 6, "bursts": [{"lane": "your own internet", "from": "20:19", "to": "20:29", "n": 5}]}),
         {"1": {"platform": "photo", "yt_skipped": F.FMT_SKIP}, "2": {"platform": "photo", "yt_skipped": "bot checks / a throttled IP"},
          "3": {"platform": "youtube"}, "4": {"platform": "photo", "yt_skipped": "some other reason (a fake)"}})
    out = "\n".join(STA.check("mixed"))
    ok("YouTube held back HD on your own internet" in out and "1 more got one because of the download lanes" in out
       and "refresh the lanes' YouTube logins" in out and "--retry-skipped" in out,
       "(round 2, C3) mixed stand-ins: the burst's verdict keeps the lanes' login words for theirs")
    STA.PROJ = keep_proj
finally:
    yt_dlp.YoutubeDL = REAL
    netproxy.say, netproxy.lane_cookies, netproxy.proxy, netproxy.mark_slow = _say0, _lc0, _proxy0, _mark0
    F._yt_base = _base0
    F._ytf_reset()
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not BAD else 'FAILED'} ({N[0]} checks)" + ("".join(f"\n  - {b}" for b in BAD) if BAD else ""))
sys.exit(1 if BAD else 0)
