"""The Niche window's data + window plumbing (2026-12-01) - offline: temp files with MADE-UP ids, titles and numbers, never this PC's
library, never a window.

    .venv\\Scripts\\python.exe tools\\nicheapp_selftest.py                  -> "ALL OK (N checks)" or the first failed check
    .venv\\Scripts\\python.exe tools\\nicheapp_selftest.py --write-sample   the same, and tools/fixtures/nicheapp_sample.json written
                                                                           again from these fixtures (the answers the page codes against)

Fixtures for every source the board reads: a My feeds section (feeds.json, its feed, the watch page its refresh read, saved.json), a
Niche Finder run, Where to start's state, Autopilot's Shorts winners + faceless verdicts + its own channel, two cached searches, a
cached watch page, two Script Reaper sources (meta, transcript, captions), and full / thin / light channel caches.
 1. the wiring: app/server.py registers the blueprint right before the Editor's (the Editor stays last), 'nicheapp.open_app' is
    OPEN on a line after the first one, no WORK entry, no request hook of its own, every POST of the studio in exactly one of WORK /
    OPEN; the licence lines of the new files, their line ends (this checkout's: CRLF on Windows, never mixed)
 2. the guards hold for the whole run: a socket connect (and a DNS lookup) to anything but this PC is refused and recorded, yt_dlp
    is a stand-in that refuses, the readers that reach YouTube (Niche Finder, My feeds, Script Reaper) and the ones that hide or
    rewrite (Autopilot's niche_winners / alerts / faceless_data) are refusals - none is ever called; no file under the fixtures
    moves (mtime + size) and nothing is opened for writing there or under this PC's library/ while the window reads
 3. the board: one row per video id with the freshest views (views_at / views_src; a feed item kept from an earlier refresh = up
    to 7 days older, one read on its watch page = that page's time), every source in src, saved / hidden / tx / sim / niches
 4. x its usual, ONE formula: the channel's full cache through NF.metrics on a copy (never the shared dict), 8+ settled uploads,
    inside the median's window or newer (growing), Shorts against Shorts - thin, light, old, Short-against-long, not listed: null
    with the reason;
    no source's own x (a feed's x, a run's x, the Shorts winners' xn) is ever copied
 5. x the niche (same feed, same type, far and kept items left out), views per hour (null without an age: a feed's 30-day guess
    is dropped), ages as ranges (exact only from a watch page / the Script Reaper; a list's date where yt-dlp puts it - rounded
    to the nearest UTC midnight, or hour - always holding the real age: fixtures with their real upload times, and a sweep of
    every label, read hour, late read and run delay), the type (61-180 s with no Shorts evidence = unknown), views /
    subscribers (90 days, a known type), the faceless verdicts
 6. the New outliers strip = the bell's rule without its hide (3x+ the niche, 3 days, not far, no host, not the member's own
    channel, long-form, never an item kept from an earlier refresh); fallback Shorts rows never badged (one its channel's full
    read lists at 2.5x)
 7. the cap (the newest first) and ?type= (each count over that type's rows, plus the totals of every type)
 8. the channel card: full (its numbers, the window's outliers only and the opportunity score from them, the estimate as a
    range + its basis per part, the last upload before the read), thin (no x, no hit rate), light ("age not read", no
    metrics), not read; every upload's age holds the real one
 9. the transcript panel (rolling captions taken out, chapters, replay peaks) and similar videos (a feed's kept up-next list)
10. a bad channel / video id is refused before any path (no disk call at all), the page (its file, or the placeholder), open
    (a fake browser only: exit codes 0 / 1 / 2 / 4, --pane, POST /api/nicheapp/open), the how-to
11. the memo: parsed once per version, a changed file read again, the oldest dropped first (never all), sized for 2,000+ files
12. tools/fixtures/nicheapp_sample.json has exactly the answers' shape
"""
import builtins, calendar, contextlib, datetime, io, json, os, re, shutil, socket, statistics, sys, tempfile, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="nicheapp_selftest_")
WRITE_SAMPLE = "--write-sample" in sys.argv
SAMPLE = os.path.join(ROOT, "tools", "fixtures", "nicheapp_sample.json")
for k in ("YTA_PROXY", "YTA_PROXIES", "http_proxy", "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
LIB = os.path.join(TMP, "library")
LAB = os.path.join(TMP, "script_lab")
for _k, _p in (("YTA_SCRIPT_LAB", LAB), ("YTA_AUTOPILOT_DIR", os.path.join(LIB, "autopilot")), ("YTA_USER_STYLES", os.path.join(TMP, "user_styles")),
               ("YTA_ANIMBUILDER_DIR", os.path.join(TMP, "animbuilder")), ("YTA_VIDEOPOST_DIR", os.path.join(TMP, "videopost")),
               ("YTA_LIVE_MEMORY_DIR", os.path.join(TMP, "live")), ("YTA_SMARTLIB_DIR", os.path.join(TMP, "smart")),
               ("YTA_TEAM_HOME", os.path.join(TMP, "team")), ("YTA_TASTE_DIR", os.path.join(TMP, "taste")),
               ("YTA_SCENEMEM_DIR", os.path.join(TMP, "scenemem"))):
    os.environ[_k] = _p                                         # (before the studio loads: its folders are this test's)
os.environ.update(YTA_NO_AUTOPILOT="1", YTA_CLOUDKEYS_ENV=os.path.join(TMP, "cloud.env"), YTA_NO_COMMUNITYLIB="1")
CHECKS = [0]


def ok(cond, what):
    CHECKS[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as fh:
        return fh.read()


# ---------------------------------------------------------------- the guards: no network, no yt_dlp, no YouTube reader, no write
NET, YT, CALLED, WRITES = [], [], [], []
LOOP = ("127.0.0.1", "::1", "localhost")
_connect, _connect_ex, _gai = socket.socket.connect, socket.socket.connect_ex, socket.getaddrinfo


def _host(addr):
    return addr[0] if isinstance(addr, tuple) and addr else addr


def _guard_connect(self, addr, *a):
    if _host(addr) not in LOOP:
        NET.append(str(addr))
        raise OSError(f"nicheapp_selftest: no network ({addr})")
    return _connect(self, addr, *a)


def _guard_connect_ex(self, addr, *a):
    if _host(addr) not in LOOP:
        NET.append(str(addr))
        raise OSError(f"nicheapp_selftest: no network ({addr})")
    return _connect_ex(self, addr, *a)


def _guard_gai(host, *a, **k):
    h = host.decode() if isinstance(host, bytes) else host
    if h not in LOOP and h is not None:
        NET.append(f"dns {h}")
        raise socket.gaierror(f"nicheapp_selftest: no network ({h})")
    return _gai(host, *a, **k)


socket.socket.connect, socket.socket.connect_ex, socket.getaddrinfo = _guard_connect, _guard_connect_ex, _guard_gai


class _NoYtdl:
    def __init__(self, *a, **k):
        YT.append("YoutubeDL")
        raise RuntimeError("nicheapp_selftest: yt_dlp is off")


_yt = types.ModuleType("yt_dlp")
_yt.YoutubeDL, _yt.__path__ = _NoYtdl, []
sys.modules["yt_dlp"] = _yt


def refuse(name):
    def f(*a, **k):
        CALLED.append(name)
        raise RuntimeError(f"nicheapp_selftest: {name} must never run")
    return f


PROTECT = [os.path.normcase(os.path.abspath(p)) for p in (LIB, LAB, os.path.join(ROOT, "library"), os.path.join(ROOT, "script_lab"))]


def _protected(p):
    try:
        a = os.path.normcase(os.path.abspath(os.fsdecode(p)))
    except (TypeError, ValueError):
        return False
    return any(a == r or a.startswith(r + os.sep) for r in PROTECT)


@contextlib.contextmanager
def no_writes():
    """while the window reads: opening a file for writing, a replace / rename / remove / new folder under the fixtures' library,
    script_lab or this PC's library/ is refused and recorded"""
    real = (builtins.open, os.replace, os.rename, os.remove, os.unlink, os.makedirs)

    def _op(file, mode="r", *a, **k):
        if isinstance(file, (str, bytes, os.PathLike)) and any(c in str(mode) for c in "wax+") and _protected(file):
            WRITES.append(f"open {file} {mode}")
            raise PermissionError(f"nicheapp_selftest: the window never writes ({file})")
        return real[0](file, mode, *a, **k)

    def _two(fn, what):
        def f(src, dst, *a, **k):
            if _protected(src) or _protected(dst):
                WRITES.append(f"{what} {src} {dst}")
                raise PermissionError("nicheapp_selftest: the window never writes")
            return fn(src, dst, *a, **k)
        return f

    def _one(fn, what):
        def f(p, *a, **k):
            if _protected(p):
                WRITES.append(f"{what} {p}")
                raise PermissionError("nicheapp_selftest: the window never writes")
            return fn(p, *a, **k)
        return f

    builtins.open, os.replace, os.rename = _op, _two(real[1], "replace"), _two(real[2], "rename")
    os.remove, os.unlink, os.makedirs = _one(real[3], "remove"), _one(real[4], "unlink"), _one(real[5], "makedirs")
    try:
        yield
    finally:
        builtins.open, os.replace, os.rename, os.remove, os.unlink, os.makedirs = real


def snap(*roots):
    out = {}
    for r in roots:
        for dp, _dn, fn in os.walk(r):
            for f in fn:
                p = os.path.join(dp, f)
                st = os.stat(p)
                out[p] = (st.st_mtime_ns, st.st_size)
    return out


# ---------------------------------------------------------------- the fixtures (every id, title and number is made up)
NOW = float(calendar.timegm((2026, 12, 1, 0, 0, 0)))
D, H = 86400.0, 3600.0


def V(tag, n):
    return f"zz{tag}{n:0{9 - len(tag)}d}"


CH_FULL, CH_THIN, CH_LIGHT = "UCzzNicheAppFullChan0001", "UCzzNicheAppThinChan0002", "UCzzNicheAppLightChn0003"
CH_NONE, CH_OWN, CH_HOST = "UCzzNicheAppNoCacheC0004", "UCzzNicheAppOwnChann0005", "UCzzNicheAppHostChan0006"
V_OUT, V_OLD, S_OUT, T1 = V("Fl", 5), V("Fl", 35), V("Fs", 3), V("Th", 1)
FL = [V("Fn", k) for k in range(1, 7)]
F_HOT, F_FAR, F_HOST, F_OWN, F_OLD = "zzFeedHot01", "zzFeedFar01", "zzFeedHst01", "zzFeedOwn01", "zzFeedOld01"
F_NOAGE, F_CARRY, F_NEW, F_SHORT, F_FACE = "zzFeedNoA01", "zzFeedCar01", "zzFeedNew01", "zzFeedSht01", "zzFeedFac01"
F_CHOT = "zzFeedCHt01"
W1 = "zzWatch0001"
SR_SHORT, SR_NOTS, SR_MID, HID, SR_HCH = "zzSrchSht01", "zzSrchNoT01", "zzSrchMid01", "zzHidden001", "zzSrchHch01"
ST1, SW_FB, SW_OK, VC1, SCR1, SCR2 = "zzStart0001", V("Fs", 7), "zzShWinOk01", "zzVidCach01", "zzScript001", "zzScript002"
SIM1, SIM2, SIM3 = "zzSimilar01", "zzSimilar02", "zzSimilar03"
SID = "sec00001"
F_FULL, F_THIN, F_LIGHT = NOW - 2 * D, NOW - 1 * D, NOW - 10 * D
R_FEED, W_AT = NOW - 1 * H, NOW - 3 * H
F_S1, F_S2, RUN_AT, START_AT, SW_AT, VC_AT = NOW - 5 * H, NOW - 2 * D, NOW - 1 * D, NOW - 6 * H, NOW - 12 * H, NOW - 3 * D


def put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8") if isinstance(data, str) else json.dumps(data, indent=1).encode("utf-8"))


def label(age):
    """the label YouTube gives an upload `age` days old, as this PC's caches show them: hours under a day, 1-13 days, 2-4 weeks,
    then months and years -> (n, unit)"""
    if age < 1:
        return int(age * 24), "hour"
    if age < 14:
        return int(age), "day"
    if age < 30:
        return int(age // 7), "week"
    if age < 365:
        return max(1, int(age // 30.44)), "month"
    return int(age // 365.25), "year"


def flat_ts(R, age, fixed=True):
    """the date yt-dlp writes in a flat list read at R for an upload `age` days old: R minus its label, ROUNDED to the nearest
    whole hour ("N hours ago") or UTC midnight (days and weeks; months and years counted back by the calendar) - yt_dlp.utils'
    datetime_round / datetime_add_months; fixed: then moved as NF._fix_ts moves a channel list's dates"""
    n, u = label(age)
    if u in ("hour", "day", "week"):
        unit = H if u == "hour" else D
        x = R - n * (H if u == "hour" else 7 * D if u == "week" else D)
    else:
        t = datetime.datetime.fromtimestamp(R, datetime.timezone.utc)
        mo = t.month - n * (12 if u == "year" else 1) - 1
        y, mo = t.year + mo // 12, mo % 12 + 1
        x, unit = calendar.timegm(t.replace(year=y, month=mo, day=min(t.day, calendar.monthrange(y, mo)[1])).timetuple()), D
    ts = ((x + unit / 2) // unit) * unit
    if fixed:
        d = (R - ts) / D
        ts -= (182 if d >= 360 else 15 if d >= 28 else 3 if d >= 7 else 0) * D
    return ts


TRUE = {}                                                       # id -> when the made-up upload really went up (every age window holds it)
NFL = os.path.join(LIB, "nichefinder")
NFC = os.path.join(NFL, "cache")
NFDD = os.path.join(LIB, "nichefeed")
APD = os.path.join(LIB, "autopilot")
full_vids = []
for k in range(40):
    views = 50_000 if k == 0 else 30_000 if k == 1 else 60_000 if k == 5 else 100_000 if k == 35 else 10_000
    TRUE[V("Fl", k)] = F_FULL - (k * 3 * D + H)
    full_vids.append({"id": V("Fl", k), "title": f"Made-up long upload number {k}", "views": views, "dur": 600,
                      "ts": flat_ts(F_FULL, k * 3 + 1 / 24), "live": None})
put(os.path.join(NFC, "channels", CH_FULL + ".json"), {
    "id": CH_FULL, "name": "Made-up Full Channel", "handle": "@madeupfull", "description": "", "country": "United States", "subs": 50_000,
    "total_views": 2_000_000, "video_count": 52, "joined": F_FULL - 400 * D, "joined_text": "Joined Oct 27, 2025", "keywords": "",
    "family_safe": True, "related": [], "url": f"https://www.youtube.com/channel/{CH_FULL}", "videos": full_vids,
    "shorts": [{"id": V("Fs", k), "title": f"Made-up short number {k}", "views": 9_000 if k == 3 else 2_500 if k == 7 else 1_000}
               for k in range(12)],
    "fetched": F_FULL, "deep": False, "n_req": {"videos": 60, "shorts": 48}, "ts_fixed": True})
thin_vids = []
for k in range(5):
    TRUE[V("Th", k)] = F_THIN - (10.3 + 5 * k) * D
    thin_vids.append({"id": V("Th", k), "title": f"Made-up thin upload {k}", "views": 5_000 if k == 1 else 1_000, "dur": 700,
                      "ts": flat_ts(F_THIN, 10.3 + 5 * k), "live": None})
put(os.path.join(NFC, "channels", CH_THIN + ".json"), {
    "id": CH_THIN, "name": "Made-up Thin Channel", "subs": 900, "total_views": 30_000, "video_count": 5, "joined": NOW - 100 * D,
    "joined_text": "Joined Aug 23, 2026", "keywords": "", "description": "", "related": [], "url": f"https://www.youtube.com/channel/{CH_THIN}",
    "videos": thin_vids, "shorts": [], "fetched": F_THIN, "deep": False, "ts_fixed": True})
for k in range(30):
    TRUE[V("Li", k)] = F_LIGHT - (5.2 + 2 * k) * D
put(os.path.join(NFC, "light", CH_LIGHT + "-videos.json"), {
    "id": CH_LIGHT, "name": "Made-up Light Channel", "subs": 1_200, "url": f"https://www.youtube.com/channel/{CH_LIGHT}",
    "videos": [{"id": V("Li", k), "title": f"Made-up light upload {k}", "views": 400 + 10 * k, "dur": 500, "ts": flat_ts(F_LIGHT, 5.2 + 2 * k),
                "live": None} for k in range(30)],
    "shorts": [], "joined": None, "video_count": None, "total_views": None, "keywords": "", "description": "", "related": [],
    "fetched": F_LIGHT, "light": "videos", "n_req": 50, "ts_fixed": True})


def secs_of(t):
    p = [int(x) for x in re.findall(r"\d+", t or "")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(p))) if p and ":" in (t or "") else None


def item(vid, title, cid, views, views_t, age_t, len_t, prox="near", new=False):
    """a feed item as nichefeed writes it - with a stored vph / x / xn that must never be copied"""
    s = secs_of(len_t)
    return {"id": vid, "title": title, "channel": "Made-up Feed Channel", "cid": cid, "views_t": views_t, "age_t": age_t, "len_t": len_t,
            "live": False, "views": views, "age_days": None, "short": bool(s is not None and s <= 60 or "#shorts" in title.lower()),
            "secs": s, "vph": 12345.0, "prox": prox, "fit": 0.6, "votes": 1, "x": 7.7, "score": 1.0, "new": new,
            "first_seen": NOW - 2 * D, "xn": 99.0}


ITEMS = [item(v, f"Made-up niche video {i}", CH_FULL, 2_400, "2.4K views", "1 day ago", "10:00") for i, v in enumerate(FL, 1)] + [
    item(F_HOT, "Made-up hot niche video", CH_FULL, 480_000, "480K views", "2 days ago", "15:00", prox="close"),
    item(F_FAR, "Made-up far away video", CH_NONE, 480_000, "480K views", "1 day ago", "15:00", prox="far"),
    item(F_HOST, "I bought a made-up house", CH_NONE, 480_000, "480K views", "1 day ago", "15:00"),
    item(F_OWN, "Made-up video of the member", CH_OWN, 480_000, "480K views", "1 day ago", "15:00"),
    item(F_OLD, "Made-up older hit", CH_FULL, 4_800_000, "4.8M views", "5 days ago", "15:00"),
    item(F_NOAGE, "Made-up video with no age", CH_FULL, 1_200, "1.2K views", "", "10:00"),
    item(F_CARRY, "Made-up video kept from before", CH_FULL, 2_400, "2.4K views", "3 days ago", "10:00"),
    item(F_CHOT, "Made-up big video kept from before", CH_FULL, 480_000, "480K views", "1 day ago", "15:00"),
    item(F_NEW, "Made-up video first seen now", CH_FULL, 2_400, "2.4K views", "2 days ago", "10:00", new=True),
    item(F_SHORT, "Made-up feed short #shorts", CH_FULL, 90_000, "90K views", "1 day ago", "0:45"),
    item(F_FACE, "Made-up narrated video", CH_FULL, 2_400, "2.4K views", "1 day ago", "10:00")]
put(os.path.join(NFDD, "feeds.json"), [{"id": SID, "name": "Made-up Niche", "seed": "@madeupfull", "cid": CH_FULL, "channel": "Made-up Full Channel",
                                        "subs": 50_000, "kind": "both", "words": [], "leads": [], "channels": [CH_FULL, CH_THIN], "lane": 0,
                                        "created": NOW - 30 * D, "refreshed": R_FEED, "hidden": [HID], "hidden_ch": [CH_HOST]}])
put(os.path.join(NFDD, f"feed_{SID}.json"), {"items": ITEMS, "refreshed": R_FEED, "watched": [W1], "calls": 2, "stats": {}, "prev_stats": None,
                                             "trends": []})
REC = ("id", "title", "channel", "cid", "views_t", "age_t", "len_t", "live")
put(os.path.join(NFDD, "watch", W1 + ".json"), {"fetched": W_AT, "recs": [{k: it[k] for k in REC} for it in ITEMS
                                                                          if it["id"] not in (F_CARRY, F_CHOT, F_NEW)]})
put(os.path.join(NFDD, "watch", F_HOT + ".json"), {"fetched": NOW - 5 * H, "recs": [
    {"id": SIM1, "title": "Made-up next video", "channel": "Made-up Other Channel", "cid": CH_NONE, "views_t": "12K views",
     "age_t": "3 weeks ago", "len_t": "12:00", "live": False},
    {"id": SIM2, "title": "Made-up next short #shorts", "channel": "Made-up Other Channel", "cid": CH_NONE, "views_t": "1.1M views",
     "age_t": "4 days ago", "len_t": "0:30", "live": False},
    {"id": SIM3, "title": "Made-up undated video", "channel": "Made-up Other Channel", "cid": None, "views_t": "800 views", "age_t": "",
     "len_t": "8:00", "live": False},
    {"id": F_HOT, "title": "Made-up hot niche video", "channel": "Made-up Feed Channel", "cid": CH_FULL, "views_t": "480K views",
     "age_t": "2 days ago", "len_t": "15:00", "live": False}]})
put(os.path.join(NFDD, "saved.json"), [dict(ITEMS[0], sid=SID, note="", saved=NOW - D)])
put(os.path.join(NFL, "runs", "20261130-000000", "report.json"), {
    "id": "20261130-000000", "seed": "made-up seed words", "query": "made-up seed words", "mode": "long", "filters": {},
    "created": RUN_AT, "seconds": 300, "youtube_calls": 60, "title": None, "ref": None, "summary": {}, "rpm_note": "",
    "channels": [
        {"id": CH_FULL, "name": "Made-up Full Channel", "handle": "@madeupfull", "url": "", "via": "search", "hits": 2, "related": [],
         "score": 40, "why": [], "filtered_out": None,
         "m": {"subs": 50_000, "outliers": [{"id": V_OUT, "title": "Made-up long upload number 5", "views": 59_000, "x": 5.9,
                                             "days": round((RUN_AT - full_vids[5]["ts"]) / D), "dur": 600},       # (NF.metrics' own "days")
                                            {"id": V_OLD, "title": "Made-up long upload number 35", "views": 100_000, "x": 10.0,
                                             "days": round((RUN_AT - full_vids[35]["ts"]) / D), "dur": 600}],
               "short_outliers": [{"id": S_OUT, "title": "Made-up short number 3", "views": 9_000, "x": 9.0}]}},
        {"id": CH_THIN, "name": "Made-up Thin Channel", "handle": None, "url": "", "via": "search", "hits": 1, "related": [], "score": 20,
         "why": [], "filtered_out": "max subs",
         "m": {"subs": 900, "outliers": [{"id": T1, "title": "Made-up thin upload 1", "views": 5_000, "x": 5.0,
                                          "days": round((RUN_AT - thin_vids[1]["ts"]) / D), "dur": 700}],
               "short_outliers": []}}]})
put(os.path.join(NFL, "start", "state.json"), {"seen": {}, "last": {
    "id": "20261130-180000", "mode": "long", "created": START_AT, "seconds": 200, "youtube_calls": 40, "searched": ["History"],
    "niches": [{"key": "history", "label": "History", "query": "made-up history words", "score": 7.1, "channels": [
        {"cid": CH_LIGHT, "name": "Made-up Light Channel", "url": "", "handle": None, "subs": 1_250, "age_months": 3.0, "median": 500,
         "x": 40.0, "score": 7.1, "why": "made up", "video": {"id": ST1, "title": "Made-up breakout of the week", "views": 20_000}}]}]}})
put(os.path.join(APD, "shorts_winners.json"), {"at": SW_AT, "channels": 2, "errors": [], "items": [
    {"id": SW_FB, "title": "Made-up top short", "xn": 1.4, "secs": 30, "views": 2_400, "cid": CH_FULL, "channel": "Made-up Full Channel",
     "short": True, "fallback": True, "vph": None},
    {"id": SW_OK, "title": "Made-up short outlier", "xn": 6.2, "secs": 40, "views": 9_000, "cid": CH_FULL, "channel": "Made-up Full Channel",
     "short": True, "fallback": False, "vph": None}]})
put(os.path.join(APD, "faceless.json"), {F_FACE: {"kind": "faceless", "cid": CH_FULL, "title": "Made-up narrated video", "at": NOW, "v": 2}})
put(os.path.join(APD, "state.json"), {"channel": {"cid": CH_OWN, "name": "Made-up Own Channel", "link": f"https://www.youtube.com/channel/{CH_OWN}"}})
TRUE.update({SR_MID: F_S1 - 3.2 * D, HID: F_S1 - 8.3 * D, SR_HCH: F_S1 - 8.3 * D, VC1: NOW - 10 * D,
             SCR1: float(calendar.timegm((2026, 11, 20, 12, 0, 0)))})


def sflat(F, vid):
    """a search's date of a made-up upload, read at F (F_S1 = 19:00 UTC: a "2 weeks ago" rounds UP to the next midnight)"""
    return flat_ts(F, (F - TRUE[vid]) / D, fixed=False)


put(os.path.join(NFC, "search", "aaaa000000000001.json"), {
    "url": "https://www.youtube.com/results?search_query=made+up+words&sp=EgIIBA%253D%253D", "fetched": F_S1, "entries": [
        {"id": V_OUT, "title": "Made-up long upload number 5", "views": 61_000, "dur": 600, "ts": sflat(F_S1, V_OUT), "cid": CH_FULL,
         "channel": "Made-up Full Channel", "short": False},
        {"id": SR_SHORT, "title": "Made-up searched short", "views": 300_000, "dur": None, "ts": None, "cid": CH_THIN,
         "channel": "Made-up Thin Channel", "short": True},
        {"id": SR_NOTS, "title": "Made-up undated result", "views": 5_000, "dur": 1_200, "ts": None, "cid": CH_NONE,
         "channel": "Made-up Other Channel", "short": False},
        {"id": SR_MID, "title": "Made-up two minute result", "views": 7_000, "dur": 120, "ts": sflat(F_S1, SR_MID), "cid": CH_NONE,
         "channel": "Made-up Other Channel", "short": False},
        {"id": HID, "title": "Made-up hidden video", "views": 1_000, "dur": 600, "ts": sflat(F_S1, HID), "cid": CH_NONE,
         "channel": "Made-up Other Channel", "short": False},
        {"id": SR_HCH, "title": "Made-up video of a hidden channel", "views": 1_000, "dur": 600, "ts": sflat(F_S1, SR_HCH), "cid": CH_HOST,
         "channel": "Made-up Host Channel", "short": False}]})
put(os.path.join(NFC, "search", "bbbb000000000002.json"), {"url": "ytsearch20:other made-up words", "fetched": F_S2, "entries": [
    {"id": V_OUT, "title": "Made-up long upload number 5", "views": 55_000, "dur": 600, "ts": sflat(F_S2, V_OUT), "cid": CH_FULL,
     "channel": "Made-up Full Channel", "short": False}]})
put(os.path.join(NFC, "videos", VC1 + ".json"), {
    "id": VC1, "title": "Made-up watched video", "views": 12_345, "dur": 640, "ts": NOW - 10 * D, "cid": CH_NONE,
    "channel": "Made-up Other Channel", "subs": 777, "keywords": [], "category": "Education", "shorts_eligible": False, "live": False,
    "description": "", "fetched": VC_AT})
SRC1 = os.path.join(LAB, "sources", SCR1)
put(os.path.join(SRC1, "meta.json"), {
    "id": SCR1, "title": "Made-up scripted video", "channel": "Made-up Full Channel", "channel_url": f"https://www.youtube.com/channel/{CH_FULL}",
    "duration": 900, "view_count": 33_000, "like_count": 100, "upload_date": "20261120", "description": "", "tags": [], "categories": [],
    "language": "en", "chapters": [{"t": 0, "title": "Intro"}, {"t": 120.5, "title": "Part one"}],
    "heatmap": {"step": 9.0, "v": [0.2, 0.3, 0.9, 0.4, 0.3, 0.2, 0.1, 0.1, 0.5, 0.2]}})
put(os.path.join(SRC1, "transcript.txt"), "made up words of the intro and a second made up line then a third a fourth line after a pause")
put(os.path.join(SRC1, "sub.en-orig.vtt"), "WEBVTT\nKind: captions\nLanguage: en\n\n"
    "00:00:00.000 --> 00:00:02.500 align:start position:0%\nmade up words of the intro\n\n"
    "00:00:02.500 --> 00:00:05.000 align:start position:0%\nmade up words of the intro\nand a second made up line\n\n"
    "00:00:05.000 --> 00:00:09.000 align:start position:0%\nand a second made up line\n<00:00:05.500><c>then</c><00:00:06.000><c> a third</c>\n\n"
    "00:00:09.000 --> 00:00:12.000\na fourth line after a pause\n")
put(os.path.join(LAB, "sources", SCR2, "transcript.txt"), "a made-up transcript kept with no caption timings")
for _f in os.listdir(SRC1):
    os.utime(os.path.join(SRC1, _f), (NOW - D, NOW - D))     # (the Script Reaper source's read time = its files' time)
os.utime(os.path.join(LAB, "sources", SCR2, "transcript.txt"), (NOW - D, NOW - D))
ALL_IDS = [V_OUT, V_OLD, S_OUT, T1, W1, SR_SHORT, SR_NOTS, SR_MID, HID, SR_HCH, ST1, SW_FB, SW_OK, VC1, SCR1, SCR2, SIM1, SIM2, SIM3] + [it["id"] for it in ITEMS]

try:
    # ============================================================ the studio, pointed at the fixtures
    from studio import nichefinder as NF, nichefeed as NFD, nichestart as NS, scripter as SC, autopilot as AP, jsonio as JIO
    from app import nicheapp as NA, nicheapp_api as NAPI, editor as E
    from app import server
    NF.LIB, NF.CACHE = NFL, NFC
    NFD.D, NFD.FEEDS, NFD.SAVED = NFDD, os.path.join(NFDD, "feeds.json"), os.path.join(NFDD, "saved.json")
    NS.D, NS.STATE, NS.BOX = os.path.join(NFL, "start"), os.path.join(NFL, "start", "state.json"), os.path.join(NFL, "start", "box.json")
    NA.PROJ = os.path.join(TMP, "projects")
    for mod, names in ((NF, ("_page", "_flat", "_flat_on", "_search_flat", "_shorts_feed", "fetch_channel", "light_channel", "video_info",
                             "resolve", "search", "demand", "saturation", "analyze", "_w")),
                       (NFD, ("_get", "_watch", "_session", "refresh", "refresh_bg", "save", "unsave", "hide", "add", "remove", "_w", "_put")),
                       (NS, ("find", "find_bg", "save", "to_box", "unbox", "box_to_feed", "_w")),
                       (SC, ("fetch", "channel_short_outliers", "_yt_sources", "_durations", "_w")),
                       (AP, ("niche_winners", "alerts", "faceless_data", "_rekind_hosts", "refresh_shorts_winners", "check_scripts",
                             "_hide_off_topic", "_w")),
                       (JIO, ("write_json", "write_text", "replace")),
                       (E, ("_launch",))):
        for nm in names:
            if hasattr(mod, nm):
                setattr(mod, nm, refuse(f"{mod.__name__}.{nm}"))
    E.app_browser = lambda: ("Fake Browser", ["fake-browser.exe"])   # (never this PC's own browser - and nothing could launch it)
    import webbrowser
    webbrowser.open = refuse("webbrowser.open")
    METRICS = []
    _real_metrics = NF.metrics

    def _metrics(c, *a, **k):
        METRICS.append((c.get("id"), bool(c.get("light")), id(c)))
        return _real_metrics(c, *a, **k)

    NF.metrics = _metrics
    ok(SC.D("sources").startswith(TMP) and AP.SHORTS_WIN.startswith(TMP) and AP.FACELESS_J.startswith(TMP) and AP.STATE.startswith(TMP),
       "every source the window reads is this test's temp folder (Script Reaper, Autopilot, Niche Finder, My feeds, Where to start)")
    ok(all(NA.vid_ok(v) for v in ALL_IDS) and all(NA.cid_ok(c) for c in (CH_FULL, CH_THIN, CH_LIGHT, CH_NONE, CH_OWN, CH_HOST)),
       "the made-up ids have the real shapes (11 characters / UC + 22)")

    # ============================================================ 1. the wiring
    print("1. the wiring")
    srv = read("app", "server.py").replace("\r\n", "\n")
    regs = re.findall(r"^app\.register_blueprint\((\w+)\)", srv, re.M)
    open_at = srv.index("OPEN = {  # always allowed")
    open_lines = srv[open_at:srv.index("\n}", open_at)].split("\n")
    ok(regs[-2:] == ["_nicheapp_bp", "_editor_bp"] and list(server.app.blueprints)[-2:] == ["nicheapp", "editor"],
       "app/server.py registers the window right before the Editor, whose blueprint stays the last one")
    ok(open_lines[1].lstrip().startswith('"editor.note_add", "editor.note_delete", "editor.approval",')
       and any('"nicheapp.open_app"' in ln for ln in open_lines[2:]) and "nicheapp.open_app" in server.OPEN
       and not any(e.startswith("nicheapp.") for e in server.WORK),
       "'nicheapp.open_app' is OPEN on a line after the first one (the Editor's), and the window has no WORK entry")
    eps = {r.endpoint for r in server.app.url_map.iter_rules() if set(r.methods) - {"GET", "HEAD", "OPTIONS"}}
    mine = {e for e in eps if e.startswith("nicheapp.")}
    both = sorted(e for e in eps if (e in server.WORK) == (e in server.OPEN))
    ok(mine == {"nicheapp.open_app"} and not both,
       f"every POST route of the studio is in exactly one of WORK / OPEN; the window's only POST opens its window ({sorted(mine)}"
       + (f" - in neither or both: {both}" if both else "") + ")")
    gets = {r.rule for r in server.app.url_map.iter_rules() if r.endpoint.startswith("nicheapp.") and "GET" in r.methods}
    ok(gets == {"/nicheapp", "/api/nicheapp/videos", "/api/nicheapp/channel/<cid>", "/api/nicheapp/transcript/<vid>", "/api/nicheapp/similar/<vid>"},
       f"its GET routes: the page, the board, the channel card, the transcript, similar videos ({sorted(gets)})")
    ok([f.__name__ for f in server.app.before_request_funcs[None]][:3] == ["_this_pc_only", "_update_gate", "_count_in"]
       and not server.app.before_request_funcs.get("nicheapp") and not server.app.after_request_funcs.get("nicheapp"),
       "the window adds no before / after request hook of its own")
    own = read("studio", "ownshot.py").splitlines()
    gate = [ln for ln in own if "licence: also when run by path" in ln or ln.startswith("from yta_license import require")][:2]
    for f in (("app", "nicheapp.py"), ("app", "nicheapp_api.py")):
        ln = read(*f).splitlines()
        end = next(i for i in range(1, len(ln)) if ln[i].rstrip().endswith('"""') and (i > 1 or ln[i].count('"""') == 2))
        ok(ln[0] == own[0] and ln[1].startswith('"""') and ln[end + 1:end + 3] == gate,
           f"{'/'.join(f)}: line 1 is the licence notice, then its docstring, then the two licence-gate lines")
    CRLF = b"\r\n" in open(os.path.join(ROOT, "app", "server.py"), "rb").read()     # (this checkout's own line ends: CRLF on Windows)

    def one_ending(b):
        return b.count(b"\n") == b.count(b"\r\n") > 0 if CRLF else b"\r" not in b and b.count(b"\n") > 0

    for f in (("app", "nicheapp.py"), ("app", "nicheapp_api.py"), ("tools", "nicheapp_selftest.py")):
        b = open(os.path.join(ROOT, *f), "rb").read()
        ok(one_ending(b) and b.isascii(), f"{'/'.join(f)} has this checkout's line ends ({'CRLF' if CRLF else 'LF'}, never mixed) and is plain ASCII")
    code = re.sub(r'"""[\s\S]*?"""', "", read("app", "nicheapp.py"))
    ok(not re.search(r"niche_winners\(|\.alerts\(|faceless_data\(|fetch_channel\(|light_channel\(|_search_flat\(|\.fetch\(|\.refresh\(", code),
       "app/nicheapp.py calls no YouTube reader and none of Autopilot's hiding / rewriting readers (the code, its docstring aside)")

    # ============================================================ the window reads: everything below runs with no write allowed
    before = snap(LIB, LAB)
    with no_writes():
        A = NA.videos(now=NOW, keep_hidden=True)             # (the hidden rows too: their numbers are checked below)
        rows = {r["id"]: r for r in A["rows"]}
        V0 = NA.videos(now=NOW)
        nvis = len(rows) - 2                             # (HID and SR_HCH: a hidden video and a video of a hidden channel)
        print("3. the board")
        ok(set(rows) == set(ALL_IDS) - {W1, SIM1, SIM2, SIM3, SCR2} and len(A["rows"]) == len(rows) == A["counts"]["all"],
           f"one row per video id the tools hold - feed, run, Where to start, Shorts winners, searches, a watch page, Script Reaper "
           f"({len(rows)} rows; the watch page a refresh read, its up-next list and a transcript with no meta are no rows)")
        r = rows[V_OUT]
        ok(r["views"] == 61_000 and r["views_src"] == "search" and r["views_at"] == int(F_S1) and r["views_late"] == 0
           and sorted((s["kind"], s.get("key") or s.get("rid")) for s in r["src"]) == [("run", "20261130-000000"), ("search", "aaaa000000000001"),
                                                                                      ("search", "bbbb000000000002")],
           "dedupe: the freshest read wins (a search 5 h ago over the channel list 2 days ago, the run and an older search) and every "
           "source stays in src, the channel list being no source of its own")
        ok([s.get("label") for s in r["src"] if s["kind"] == "search"] == ["made up words", "other made-up words"]
           and next(s for s in r["src"] if s["kind"] == "run")["late"] == 3 and next(s for s in r["src"] if s["kind"] == "run")["label"] == "made-up seed words",
           "a cached search is labelled with its search words (a results page and a ytsearch both); a run's numbers can be 3 days older")
        ok(rows[FL[0]]["views_at"] == int(W_AT) and rows[FL[0]]["views_late"] == 0 and rows[F_CARRY]["views_late"] == 7
           and rows[F_CARRY]["views_at"] == int(R_FEED) and rows[F_NEW]["views_late"] == 0 and rows[F_NEW]["views_at"] == int(R_FEED),
           "a feed row read on its watch page has that page's time; one kept from an earlier refresh says 'up to 7 days older'; one "
           "first seen in this refresh has the refresh's time")
        ok(rows[FL[0]]["saved"] and not rows[FL[1]]["saved"] and rows[HID]["hidden"] and rows[SR_HCH]["hidden"] and not rows[V_OUT]["hidden"]
           and rows[SCR1]["tx"] and not rows[V_OUT]["tx"] and rows[F_HOT]["sim"] and not rows[FL[0]]["sim"]
           and rows[F_HOT]["niches"] == [SID] and rows[T1]["niches"] == [SID] and rows[VC1]["niches"] == [],
           "saved (saved.json), hidden (a section's Not for me: the video or its channel), tx (a kept transcript), sim (a kept up-next "
           "list) and niches (the sections whose channels hold it)")
        ok({r["id"] for r in V0["rows"]} == set(rows) - {HID, SR_HCH} and V0["counts"]["all"] == V0["counts"]["in_type"] == nvis
           and V0["counts"]["shown"] == nvis and sum(V0["counts"][k] for k in ("long", "shorts", "type_unknown")) == nvis,
           "the board's answer leaves a hidden video (Not for me: the video or its channel) out - never sent, never in a count")
        ok(next(s for s in rows[ST1]["src"] if s["kind"] == "start") == {"kind": "start", "at": int(START_AT), "label": "History",
                                                                        "rid": "20261130-180000", "niche": "history", "late": 1}
           and next(s for s in rows[SW_FB]["src"] if s["kind"] == "shorts")["fallback"] is True
           and next(s for s in rows[FL[0]]["src"] if s["kind"] == "feed") == {"kind": "feed", "at": int(W_AT), "label": "Made-up Niche", "sid": SID},
           "src entries: Where to start (its niche key, a day older at most), Shorts winners (fallback), the feed (its section)")

        print("4. x its usual: one formula")
        ok((r["xc"], r["xc_n"], r["xc_how"], r["xc_at"]) == (6.0, 30, "long", int(F_FULL)),
           "an upload inside the window: its views in the channel's full read / the median of the newest 30 settled uploads (6.0) - "
           "never the run's 5.9, never the fresher 61,000 divided by an older median")
        ok((rows[V_OLD]["xc"], rows[V_OLD]["xc_how"]) == (None, "old"),
           "an upload older than the 30 the median is taken from: no x (the run said 10x)")
        ok((rows[S_OUT]["short"], rows[S_OUT]["xc"], rows[S_OUT]["xc_how"], rows[S_OUT]["xc_n"]) == (True, 9.0, "shorts", 12),
           "a Short against the channel's Shorts (9.0) - never against its long-form median (0.9)")
        ok((rows[T1]["xc"], rows[T1]["xc_how"]) == (None, "thin"), "a channel with under 8 settled uploads: no x (thin)")
        ok((rows[ST1]["xc"], rows[ST1]["xc_how"]) == (None, "light") and rows[ST1]["ch_age_m"] is None,
           "a light read: no x and no channel age (subscribers and a median only)")
        ok((rows[F_SHORT]["short"], rows[F_SHORT]["xc"], rows[F_SHORT]["xc_how"]) == (True, None, "not_listed")
           and (rows[SW_OK]["xc"], rows[SW_OK]["xc_how"]) == (None, "not_listed") and (rows[SR_SHORT]["xc"], rows[SR_SHORT]["xc_how"]) == (None, "not_listed"),
           "a Short its channel's read does not list: no x - never the feed's x against the long median (7.7), never the Shorts "
           "winners' own 6.2")
        why = {"long", "shorts", "growing", "thin", "old", "light", "not_read", "not_listed", "type", "fallback", "no_views", "no_channel"}
        ok((rows[VC1]["xc_how"], rows[VC1]["xc"]) == ("not_read", None)
           and all(x["xc_how"] in why and (x["xc"] is None) == (x["xc_how"] not in ("long", "shorts", "growing")) for x in A["rows"]),
           "a channel never read: no x (not_read); every null x says why, every x says its basis")
        ok(not any(r_["xc"] in (5.9, 7.7, 99.0, 6.2, 10.0, 5.0, 40.0) for r_ in A["rows"]), "no source's own x is ever copied")
        full_shared = NA._read(os.path.join(NFC, "channels", CH_FULL + ".json"))
        ok(not any("x" in v for v in full_shared["videos"]) and all(m[1] is False for m in METRICS) and id(full_shared) not in {m[2] for m in METRICS}
           and {m[0] for m in METRICS} == {CH_FULL, CH_THIN},
           "NF.metrics ran on copies of the FULL reads only (never on a light list, never on the shared parsed file: it writes x into "
           "the dict it gets)")

        print("5. x the niche, views per hour, ages, type, views / subscribers, faceless")
        base = sorted([66.7] * 7 + [8000.0, 13333.3, 13333.3, 36363.6, 40.0])         # (the far one and the 2 kept ones left out)
        ok(rows[FL[0]]["vph"] == 66.7 and rows[F_HOT]["vph"] == 8000.0 and rows[FL[0]]["xn"] == 1.0
           and rows[F_HOT]["xn"] == round(8000.0 / statistics.median(base), 1) and rows[F_FAR]["xn"] is not None,
           f"views per hour = views / hours since the upload (the middle of its age window); x the niche = against the same feed's "
           f"long-form median, the far one left out ({rows[F_HOT]['xn']}x)")
        ok(rows[F_CARRY]["xn"] is None and rows[F_CHOT]["xn"] is None and rows[F_CHOT]["views_late"] == 7 and rows[F_CHOT]["vph"] is not None
           and rows[F_NEW]["xn"] is not None,
           "an item kept from an earlier refresh (read at an unknown time, up to 7 days before) gets no x the niche and is not in the "
           "median: its views per hour are of another read - still shown, as of that read")
        ok(rows[F_NOAGE]["vph"] is None and rows[F_NOAGE]["xn"] is None and rows[F_NOAGE]["age_days"] is None
           and rows[SR_NOTS]["vph"] is None and rows[SR_NOTS]["age_days"] is None and rows[SR_NOTS]["vps"] is None,
           "no age = no views per hour and no x the niche (the feed's own 30-day guess is never used)")
        ok(rows[ST1]["vph"] is None and rows[ST1]["age_days"] is not None and NA._vph(1000, (0.0, 2.0)) is None
           and NA._vph(1000, (2.0, 3.0)) == round(1000 / 60, 1) and NA._vph(100, (0.0, 1 / 24)) == 100.0,
           "an age known only loosely ('this week', a day-cut list under 2 days old) gives no views per hour either - its middle "
           "could be 24x off; a window known within 3x (within 2x of the truth) does, minutes old = per hour since the upload")
        ok(rows[F_SHORT]["xn"] is None and rows[SW_FB]["xn"] is None and rows[V_OUT]["xn"] is None,
           "x the niche: feed rows only, and only with 5+ videos of the same type in that feed")
        ok(rows[VC1]["age_exact"] is True and (rows[VC1]["age_days"], rows[VC1]["age_lo"], rows[VC1]["age_hi"]) == (10.0, 10.0, 10.0)
           and rows[SCR1]["age_exact"] is True and (rows[SCR1]["age_lo"], rows[SCR1]["age_hi"]) == (10.0, 11.0),
           "exact dates: a watch page's publish time, the Script Reaper's upload date (that whole day)")
        ok(rows[F_HOT]["age_exact"] is False and (rows[F_HOT]["age_lo"], rows[F_HOT]["age_hi"]) == (2.12, 3.12)
           and rows[F_CARRY]["age_hi"] - rows[F_CARRY]["age_lo"] > 7 and rows[ST1]["age_lo"] <= 0.26 <= 8 <= rows[ST1]["age_hi"],
           "a YouTube age ('2 days ago') is a range from that read on (about); a row whose read may be older is wider; Where to "
           "start's breakout = this week")
        s1_ts = sflat(F_S1, V_OUT)
        s1 = NA._flat_age(F_S1, s1_ts, False)
        ok(round((F_S1 - s1_ts) / D, 2) == 13.79 and s1[0] == 14.0 and 21 < s1[1] < 21.1
           and all(rows[v]["age_lo"] - .01 <= (NOW - TRUE[v]) / D <= rows[v]["age_hi"] + .01 for v in (V_OUT, V_OLD, T1, SR_MID, HID, SR_HCH, VC1, SCR1)),
           "yt-dlp ROUNDS a list's date to the nearest UTC midnight: a '2 weeks ago' read at 19:00 sits 13.79 days back, read back "
           "as 2 weeks (14-21 days), never 12.8-14.8 - and every row dated by searches, channel lists and runs holds its real age")

        def moved(F_, ts_):
            d_ = (F_ - ts_) / D
            return ts_ - (182 if d_ >= 360 else 15 if d_ >= 28 else 3 if d_ >= 7 else 0) * D

        reads = [float(calendar.timegm(t_)) for t_ in ((2026, 11, 29, 0, 0, 0), (2026, 11, 29, 6, 0, 0), (2026, 11, 30, 12, 0, 0),
                                                         (2026, 11, 30, 19, 0, 0), (2027, 3, 31, 18, 0, 0), (2028, 3, 1, 6, 30, 0))]
        ages = [0.02 + i * 0.05 for i in range(600)] + [30 + i * 0.9 for i in range(1700)]   # (hours, days, weeks, months, years)
        miss, wide, runs_ = [], [], []
        for F_ in reads:
            for age in ages:
                for lag in (0.0, 0.5 * H):                    # (a list is read a moment before its file's "fetched")
                    if age - lag / D <= 0:
                        continue
                    ts_ = flat_ts(F_ - lag, age - lag / D, fixed=False)
                    for w_ in (NA._flat_age(F_, ts_, False), NA._flat_age(F_, moved(F_, ts_), True)):
                        if not (w_ and w_[0] - 1e-9 <= age <= w_[1] + 1e-9):
                            miss.append((F_, round(age, 2), lag, w_))
                    if round(ts_) % 86400 and NA._flat_age(F_, ts_, False)[1] - NA._flat_age(F_, ts_, False)[0] > 1 / 12 + 1e-9:
                        wide.append(round(age, 2))
                for g in (0.0, 1.4, 3.0):                     # a run measured its channel's list g days after that read
                    ts_ = moved(F_, flat_ts(F_, age, fixed=False))
                    w_ = NA._run_span(round((F_ + g * D - ts_) / D))
                    if not (w_ and w_[0] - 1e-9 <= age <= w_[1] + 1e-9):
                        runs_.append((F_, round(age, 2), g, w_))
        got = {}
        NA._run_obs(NF, lambda vid_, o_: got.setdefault(vid_, o_))
        ok(got[V_OUT]["rel"] == NA._run_span(round((RUN_AT - full_vids[5]["ts"]) / D), 300 / D) and got[V_OUT]["late"] == 3
           and got[T1]["rel"][0] <= (F_THIN - TRUE[T1]) / D <= got[T1]["rel"][1]
           and got[V_OLD]["rel"][0] <= (F_FULL - TRUE[V_OLD]) / D <= got[V_OLD]["rel"][1],
           "a run's outliers: their whole 'days' (counted from the run, its channel read up to 3 days before) read back into every "
           "age they can come from at that read, + the run's own length")
        ok(not miss and not wide and not runs_ and NA._run_span(46)[0] <= 29 <= NA._run_span(46)[1]
           and NA._vph(1000, NA._flat_age(NOW, NOW - 5 * H, False)) is not None and NA._flat_age(NOW + 18 * H, NOW - D, False)[0] == 2.0,
           f"every age a list can give holds the real one ({len(reads) * len(ages) * 4} dates: hours, 1-13 days, 2-4 weeks, months, "
           f"years, read at any hour and a moment late, moved by NF._fix_ts or not; a run's whole days, measured up to 3 days after "
           f"the read): 'N hours ago' stays exact to the hour (views per hour kept), a '2 days ago' read after noon is 2-3 days "
           f"({miss[:2]} {wide[:2]} {runs_[:2]})")
        ok(rows[SR_MID]["short"] is None and rows[SR_MID]["vps"] is None and rows[F_SHORT]["short"] is True and rows[SR_SHORT]["short"] is True
           and rows[V_OUT]["short"] is False and rows[VC1]["short"] is False and rows[SW_FB]["short"] is True,
           "the type: 61-180 s with no Shorts evidence = unknown; a Shorts tab, a /shorts/ link, '#shorts' or 45 s = a Short; a "
           "long-form tab or a watch page's flag = long-form")
        ok(rows[VC1]["subs"] == 777 and rows[VC1]["subs_at"] == int(VC_AT) and rows[VC1]["vps"] == round(12_345 / 777, 3)
           and (rows[ST1]["subs"], rows[ST1]["subs_late"]) == (1_250, 1) and (rows[V_OUT]["subs"], rows[V_OUT]["subs_at"]) == (50_000, int(F_FULL))
           and rows[V_OUT]["ch_age_m"] is not None and rows[SR_NOTS]["subs"] is None,
           "subscribers: the freshest read with its time (a watch page, Where to start, the channel's read); views / subscribers for "
           "uploads up to 90 days old of a known type")
        ok(rows[F_FACE]["faceless"] is True and rows[F_FACE]["face"] == "faceless" and rows[F_HOST]["face"] == "host"
           and rows[F_HOST]["faceless"] is False and rows[VC1]["faceless"] is None,
           "faceless: the transcript verdict (faceless.json, read straight from the file), a first-person title = a host, else unknown")

        print("6. New outliers")
        ok([x["id"] for x in A["strip"]] == [F_HOT],
           "the strip: feed long-form videos at 3x+ the niche, at most 3 days old - never far, a host, the member's own channel, an "
           "older hit or a big one kept from an earlier refresh ('1 day ago' up to 7 days before: maybe 9 days old) - the bell's "
           "rule, nothing hidden")
        ok(rows[SW_FB]["fallback"] is True and rows[SW_OK]["fallback"] is False
           and (rows[SW_FB]["xc"], rows[SW_FB]["xc_how"], rows[SW_FB]["xc_n"]) == (None, "fallback", 12)
           and rows[SW_FB]["xn"] is None and SW_FB not in [x["id"] for x in A["strip"]],
           "a fallback Shorts winner (its list found no outlier on that channel, no run lists it) carries fallback: true and no x "
           "(xc_how fallback) - even where its channel's full read lists it at 2.5x its usual")

        print("7. the cap, ?type=")
        cap0 = NA.CAP
        NA.CAP = 5
        try:
            Ac = NA.videos(now=NOW)
        finally:
            NA.CAP = cap0
        ages = [x["age_days"] for x in Ac["rows"]]
        ok(cap0 == 1500 and len(Ac["rows"]) == 5 and Ac["counts"]["all"] == nvis and Ac["counts"]["shown"] == 5
           and ages == sorted(ages) and None not in ages,
           "at most 1,500 rows (here 5): the newest uploads first, the counts over all of them")
        As = NA.videos(now=NOW, kind="shorts")
        ok(As["rows"] and all(x["short"] is True for x in As["rows"]) and As["counts"]["type"] == "shorts"
           and As["counts"]["all"] == nvis and As["counts"]["shorts"] == len(As["rows"]),
           "?type=shorts: the Shorts only (the Long and Shorts tabs never crowd each other out)")
        per = {kd: NA.videos(now=NOW, kind=kd) for kd in ("long", "shorts", "unknown")}
        nums = (("views", "views"), ("age", "age_days"), ("vph", "vph"), ("xc", "xc"), ("xn", "xn"), ("subs", "subs"), ("vps", "vps"),
                ("ch_age", "ch_age_m"), ("secs", "secs"), ("faceless", "faceless"), ("lang", "lang"))
        ok(all(Ak["counts"]["in_type"] == len(Ak["rows"]) and Ak["counts"]["all"] == nvis
               and all(Ak["counts"][k] == sum(x[f] is not None for x in Ak["rows"]) for k, f in nums)
               and Ak["counts"]["tx"] == sum(x["tx"] for x in Ak["rows"]) for Ak in per.values())
           and (per["long"]["counts"]["long"], per["long"]["counts"]["shorts"], per["long"]["counts"]["type_unknown"])
           == (len(per["long"]["rows"]), len(per["shorts"]["rows"]), len(per["unknown"]["rows"]))
           and A["counts"]["in_type"] == len(rows) and per["long"]["counts"]["subs"] < A["counts"]["subs"] == sum(x["subs"] is not None for x in A["rows"]),
           "?type=: each 'N of M have this number' counts that type's rows only (M = in_type, all of them, not only the 1,500 "
           "shown); all / long / shorts / type_unknown stay the totals of every type")
        try:
            NA.videos(kind="bogus")
            bad_type = None
        except NA.Bad as e:
            bad_type = e.code
        ok(bad_type == "type", "an unknown type is refused")

        print("8. the channel card")
        cf = NA.channel(CH_FULL, now=NOW)
        ok(cf["read"] == "full" and cf["n"] == 30 and cf["thin"] is False and cf["subs"] == 50_000 and cf["age_read"] is True
           and cf["age_months"] > 13 and [u["id"] for u in cf["uploads"]] == [V("Fl", k) for k in range(12)]
           and [(o["id"], o["xc"], o["xc_how"]) for o in cf["outliers"]] == [(V_OUT, 6.0, "long"), (V("Fl", 0), 5.0, "growing"), (V("Fl", 1), 3.0, "growing")]
           and cf["best_x"] == 6.0 and [o["id"] for o in cf["short_outliers"]] == [S_OUT, SW_FB] and cf["short_outliers"][0]["xc"] == 9.0,
           "a full read: its numbers, the 12 newest uploads, the outliers inside the median's window or newer (growing: x so far) - "
           "the 10x OLD upload is not one (the card is the channel's own read: the fallback Short is 2.5x there)")
        est = cf["estimate"]
        ok(est["ypp"] in ("meets_bar", "close", "under_1k") and est["basis"] == {"long": "uploads_90d", "shorts": "lifetime"}
           and len(est["revenue"]) == 2 and est["revenue"][0] <= est["revenue"][1] and len(est["monthly_views"]) == 2
           and isinstance(cf["opportunity"]["score"], int)
           and NA._basis({"recent_monthly_long_views": 0, "n_shorts": 0, "checks": {"active_since": None}}) == {"long": "lifetime", "shorts": None}
           and NA._basis({"recent_monthly_long_views": 0, "n_shorts": 4, "checks": {"active_since": {"since": NOW - 300 * D}}}) == {"long": "run", "shorts": "run"},
           "the money: a range with its basis per part (long: the uploads of the last 90 days, else the lifetime average - or the "
           "current run's; Shorts: always that average x their share, none without Shorts), the YPP bar as a code (never "
           "'likely monetised' as a fact); the opportunity score")
        ct = NA.channel(CH_THIN, now=NOW)
        ok(ct["read"] == "full" and ct["thin"] is True and ct["outliers"] == [] and ct["best_x"] is None and all(u["xc"] is None for u in ct["uploads"]),
           "a thin full read: no x anywhere on the card")
        ok(cf["per_week_floor"] is False and ct["per_week_floor"] in (True, False)
           and NA._capped({"videos": [{}] * 60}) and not NA._capped({"videos": [{}] * 59}) and not NA._capped({"videos": [{}] * 60, "deep": True})
           and NA._capped({"videos": [{}] * 10, "n_req": {"videos": 10, "shorts": 48}}) and NA._capped({"videos": [{}] * 30, "light": True}),
           "a full read's weekly pace is 'at least' only when its list was cut at what it asked for and every listed upload is inside 90 days")
        ok("2 video(s) at 5x+ median" in cf["opportunity"]["why"] and cf["hit_rate"] == 0.03
           and ct["hit_rate"] is None and not any("5x+" in w or "beat 2x" in w for w in ct["opportunity"]["why"]),
           "the opportunity score counts the one formula's outliers (2 inside the median's window - never the 10x OLD upload: "
           "NF.metrics' own count says 3) and no hit rate on a thin channel - none shown either")
        cl = NA.channel(CH_LIGHT, now=NOW)
        ok(cl["read"] == "light" and cl["age_months"] is None and cl["age_read"] is False and cl["subs"] == 1_200
           and cl["median_views"] == int(statistics.median([400 + 10 * k for k in range(30)])) and cl["n"] == 30
           and len(cl["uploads"]) == 12 and all(u["xc"] is None and u["xc_how"] == "light" for u in cl["uploads"]) and "estimate" not in cl,
           "a light read: subscribers, its median, uploads a week, the last upload - age not read, no x, no estimate")
        ok((cf["last_upload_days"], cf["last_upload_at"], ct["last_upload_days"], ct["last_upload_at"], cl["last_upload_days"], cl["last_upload_at"])
           == (0, int(F_FULL), 10, int(F_THIN), 5, int(F_LIGHT)),
           "the last upload: days BEFORE the read (last_upload_at), as its list dated it with NF._fix_ts' move taken back - never "
           "counted on to today (the channel may have uploaded since)")
        ok(all(u["age_lo"] - .01 <= (NOW - TRUE[u["id"]]) / D <= u["age_hi"] + .01 for c_ in (cf, ct, cl) for u in c_["uploads"]),
           "every upload on the cards holds its real age (full, thin and light lists, hours to months)")
        ok(NA.channel(CH_NONE, now=NOW) == {"id": CH_NONE, "read": False}, "a channel never read: read false")
        ok(all(m[1] is False for m in METRICS), "NF.metrics never ran on a light read")

        print("9. the transcript panel, similar videos")
        t = NA.transcript(SCR1)
        ok(t["read"] and [ln["t"] for ln in t["lines"]] == [0.0, 9.0]
           and t["lines"][0]["text"] == "made up words of the intro and a second made up line then a third"
           and t["lines"][1]["text"] == "a fourth line after a pause" and t["text"] is None,
           "timed lines from the captions: YouTube's rolling repeats taken out, cues joined into lines of a few seconds")
        ok(t["chapters"] == [{"t": 0.0, "title": "Intro"}, {"t": 120.5, "title": "Part one"}] and t["peaks"] == [{"t": 22.5, "v": 0.9}, {"t": 76.5, "v": 0.5}]
           and len(t["heat"]["v"]) == 10 and t["at"] == int(NOW - D) and t["title"] == "Made-up scripted video",
           "the chapters and the most-replayed peaks, with when it was read")
        t2 = NA.transcript(SCR2)
        ok(t2["read"] and t2["lines"] == [] and t2["text"] == "a made-up transcript kept with no caption timings" and not t2["cut"]
           and NA.transcript("zzNotRead01") == {"id": "zzNotRead01", "read": False},
           "no captions kept: the plain text; never read: read false")
        s = NA.similar(F_HOT, now=NOW)
        si = {x["id"]: x for x in s["items"]}
        ok(s["kept"] and s["at"] == int(NOW - 5 * H) and list(si) == [SIM1, SIM2, SIM3] and si[SIM2]["short"] is True
           and si[SIM3]["vph"] is None and si[SIM3]["age_days"] is None and si[SIM1]["views"] == 12_000 and si[SIM1]["vph"] is not None
           and NA.similar("zzNotKept01", now=NOW) == {"id": "zzNotKept01", "kept": False},
           "similar videos: the up-next list a feed refresh kept (not the video itself), with its read time; none kept: kept false")

        print("10. ids, the page, open")
        DISK = []
        real_disk = {k: getattr(NA, k) for k in ("_sig", "_ls", "_dirs", "_read", "_text", "_chan")}

        def rec(k):
            def f(*a, **kw):
                DISK.append(k)
                return real_disk[k](*a, **kw)
            return f

        for k in real_disk:
            setattr(NA, k, rec(k))
        try:
            refused = []
            for fn, arg in ((NA.channel, "UC../../../outside"), (NA.channel, "x"), (NA.channel, CH_FULL + "x"), (NA.transcript, "..\\..\\..\\x"),
                            (NA.transcript, "zzScript00."), (NA.similar, "a" * 12), (NA.similar, None)):
                try:
                    fn(arg)
                except NA.Bad as e:
                    refused.append(e.code)
            C = server.app.test_client()
            BASE = "http://localhost:8765"
            SAME = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty"}
            codes = []
            for u in ("/api/nicheapp/channel/UCshort", "/api/nicheapp/channel/" + CH_FULL + "zz", "/api/nicheapp/transcript/zzScript00.",
                      "/api/nicheapp/transcript/..%5C..%5Cx", "/api/nicheapp/similar/aaaaaaaaaaaa", "/api/nicheapp/similar/zz%2E%2Eabcdefg"):
                rr = C.get(u, headers=SAME, base_url=BASE)
                codes.append((rr.status_code, (rr.get_json(silent=True) or {}).get("error")))
                rr.close()
        finally:
            for k, v in real_disk.items():
                setattr(NA, k, v)
        ok(refused == ["id"] * 7 and all(c_[0] == 404 for c_ in codes) and codes[0][1] == "id" and DISK == [],
           f"a bad channel / video id is refused before any path is built: not one disk call ({codes})")
        C = server.app.test_client()
        BASE = "http://localhost:8765"
        SAME = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty"}
        PAGEH = {**SAME, "X-Studio": "1", "Origin": BASE}

        def get(u, h=SAME):
            rr = C.get(u, headers=h, base_url=BASE)
            body = rr.get_data()
            out = (rr.status_code, rr.headers.get("Content-Type", ""), rr.headers.get("Cache-Control", ""), body)
            rr.close()
            return out

        def post(u, body, h=PAGEH):
            rr = C.post(u, data=json.dumps(body), headers={**h, "Content-Type": "application/json"}, base_url=BASE)
            out = (rr.status_code, rr.get_json(silent=True) or {})
            rr.close()
            return out

        st_v, ty_v, cc_v, body_v = get("/api/nicheapp/videos")
        jv = json.loads(body_v)
        ok(st_v == 200 and "json" in ty_v and cc_v == "no-store" and {x["id"] for x in jv["rows"]} == set(rows) - {HID, SR_HCH} and isinstance(jv["read_at"], int)
           and get("/api/nicheapp/videos?type=long")[0] == 200 and json.loads(get("/api/nicheapp/videos?type=bogus")[3]) == {"error": "type"},
           "GET /api/nicheapp/videos: the board, never cached by the browser; ?type= checked")
        gz0 = NAPI.GZIP_MIN                                 # a big answer goes packed when the browser takes gzip (the 1 MB list was cut on its
        try:                                                #  way on the owner's PC, 2026-12-01); a client that takes none gets it plain
            NAPI.GZIP_MIN = 0
            rr = C.get("/api/nicheapp/videos", headers={**SAME, "Accept-Encoding": "gzip, deflate, br"}, base_url=BASE)
            packed, enc, vary, cc_z = rr.get_data(), rr.headers.get("Content-Encoding"), rr.headers.get("Vary", ""), rr.headers.get("Cache-Control")
            rr.close()
            rr = C.get("/api/nicheapp/videos", headers={**SAME, "Accept-Encoding": "gzip;q=0, br"}, base_url=BASE)
            refused_enc = rr.headers.get("Content-Encoding")
            rr.close()
        finally:
            NAPI.GZIP_MIN = gz0
        import gzip as _gz
        un = json.loads(_gz.decompress(packed))
        ok(enc == "gzip" and "Accept-Encoding" in vary and cc_z == "no-store" and {x["id"] for x in un["rows"]} == set(rows) - {HID, SR_HCH}
           and refused_enc is None and get("/api/nicheapp/videos")[3][:1] == b"{" and NAPI.GZIP_MIN == 32 * 1024,
           "a big videos answer goes packed (gzip) when the browser takes it, plain otherwise; still never cached")
        st_c, _t, cc_c, body_c = get(f"/api/nicheapp/channel/{CH_LIGHT}")
        ok(st_c == 200 and cc_c == "no-store" and json.loads(body_c)["read"] == "light" and json.loads(get(f"/api/nicheapp/channel/{CH_NONE}")[3])["read"] is False
           and json.loads(get(f"/api/nicheapp/transcript/{SCR1}")[3])["read"] is True and json.loads(get(f"/api/nicheapp/similar/{F_HOT}")[3])["kept"] is True,
           "GET .../channel/<cid>, .../transcript/<vid>, .../similar/<vid> answer through the studio's own guards")
        seen_p = os.path.join(NA.PROJ, ".nicheapp_seen")
        page_dir = os.path.join(TMP, "static_page")
        put(os.path.join(page_dir, "nicheapp.html"), "<!doctype html><title>made-up window page</title>")
        static0 = NAPI.STATIC
        try:
            NAPI.STATIC = os.path.join(TMP, "static_none")
            st_p, ty_p, _c, body_p = get("/nicheapp", {"Sec-Fetch-Site": "none", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"})
            NAPI.STATIC = page_dir
            st_q, ty_q, _c2, body_q = get("/nicheapp", {"Sec-Fetch-Site": "none", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"})
        finally:
            NAPI.STATIC = static0
        ok(st_p == 200 and "text/html" in ty_p and b'data-i18n="common.loading"' in body_p and b'http-equiv="refresh"' in body_p
           and b"/static/i18n.js" in body_p and st_q == 200 and b"made-up window page" in body_q and os.path.isfile(seen_p),
           "GET /nicheapp: the window's page when its file is installed, else a small Loading page that asks again (never a 404); "
           "it remembers once that this member opened the window (projects/.nicheapp_seen)")
        real_here, opened = NA.window_here, []
        NA.window_here = lambda step=None, port=8765, **k: (opened.append((step, port)), True)[1]
        try:
            o1 = post("/api/nicheapp/open", {})
            o2 = post("/api/nicheapp/open", {"step": "watch"})
            o3 = post("/api/nicheapp/open", {"step": "../x"})
            o4 = post("/api/nicheapp/open", {}, h={**SAME, "Origin": BASE})
            o5 = post("/api/nicheapp/open", {}, h={**SAME, "X-Studio": "1", "Origin": "https://evil.example"})
            NA.window_here = lambda step=None, port=8765, **k: False
            o6 = post("/api/nicheapp/open", {})
        finally:
            NA.window_here = real_here
        ok((o1, o2, o3[0], o3[1].get("error"), o4[0], o5[0], o6) == ((200, {"window": True}), (200, {"window": True}), 400, "step", 403, 403,
                                                                    (200, {"window": False}))
           and opened == [(None, 8765), ("watch", 8765)],
           "POST /api/nicheapp/open: the window on this PC (an optional step); a bad step, no X-Studio header or another site's "
           "Origin opens nothing; no Edge / Chrome = {window: false} (the page opens a tab)")
        ran = []
        ok(NA.window_here("find", 8766, browser=lambda: ("Google Chrome", ["chrome"]), launch=ran.append) is True
           and ran == [["chrome", "--app=http://localhost:8766/nicheapp#find"]]
           and NA.window_here(None, 8765, browser=lambda: None, launch=ran.append) is False and len(ran) == 1
           and NA.window_here(None, 8765, browser=lambda: ("Google Chrome", ["chrome"]), launch=lambda c: (_ for _ in ()).throw(OSError("no"))) is False,
           "the running studio opens the window itself (app.editor's browser lookup + launch): False = no Edge / Chrome, or it did not start")

        class AO:                                               # app.open's side, as open_window uses it - nothing real is started
            PORT, WAITING = 8765, "waiting"
            up, started, api, asked, start_gives = False, 0, 200, None, True

            @classmethod
            def running(cls):
                return cls.up

            @classmethod
            def start(cls):
                cls.started += 1
                cls.up = cls.start_gives is True
                return cls.start_gives

            @classmethod
            def _http(cls, path, **k):
                cls.asked = path
                return cls.api, {}

            @staticmethod
            def _still(port):
                return f"still starting on {port}"

        said, launched, fell = [], [], []
        go = lambda step=None, **k: NA.open_window(step, say=said.append, AO=AO, launch=launched.append, fallback=fell.append,   # noqa: E731
                                                   **{"browser": lambda: ("Microsoft Edge", ["C:\\x\\msedge.exe"]), **k})
        ok(go("watch") == 0 and AO.started == 1 and launched == [["C:\\x\\msedge.exe", "--app=http://localhost:8765/nicheapp#watch"]]
           and AO.asked == "/nicheapp" and "its own window" in said[-1] and not fell,
           "open <step>: the studio is started first (app.open's own start), the old-code check is GET /nicheapp, then <browser> "
           "--app=http://localhost:8765/nicheapp#<step>")
        n0 = len(launched)
        ok(go(pane=True) == 0 and said[-1] == "PANE: http://localhost:8765/nicheapp" and len(launched) == n0,
           "open --pane: only the PANE line (Claude's Browser pane goes there), nothing is opened")
        ok(go("nowhere") == 2 and "nothing was opened" in said[-1] and len(launched) == n0, "open with an unknown step: exit 2, nothing started")
        ok(go(browser=lambda: None) == 0 and fell == ["http://localhost:8765/nicheapp"] and "default browser" in said[-1],
           "no Edge / Chrome: the default browser (a stand-in here), and it says so")
        AO.api = 404
        ok(go() == 4 and "python -m app.open --restart" in said[-1] and len(launched) == n0,
           "a studio from before the window (GET /nicheapp answers 404): exit 4 + restart it, nothing opened")
        AO.api, AO.up, AO.start_gives = 200, False, "waiting"
        ok(go() == 4 and said[-1] == "still starting on 8765", "a studio still starting: exit 4 with app.open's own line")
        AO.start_gives = False
        ok(go() == 1 and "studio_server.log" in said[-1] and len(launched) == n0, "a studio that does not start: exit 1, nothing opened")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            m0, m2 = NA.main([]), NA.main(["bogus"])
        ok(m0 == 0 and m2 == 2 and "python -m app.nicheapp open [<step>] [--pane]" in out.getvalue() and "x its usual" in out.getvalue()
           and "New outliers" in out.getvalue() and "Check: python tools/nicheapp_selftest.py" in out.getvalue(),
           "python -m app.nicheapp (no argument) prints the window's how-to for Claude; an unknown command = the how-to + exit 2")

        print("11. the memo")
        mp = os.path.join(TMP, "memo", "a.json")
        put(mp, {"v": 1})
        m1, m2_ = NA._read(mp), NA._read(mp)
        put(mp, {"v": 22})
        os.utime(mp, (time.time() + 5, time.time() + 5))
        m3 = NA._read(mp)
        mx0 = NA.MEMO_MAX
        NA.MEMO_MAX = 3
        try:
            for nm in "bcde":
                put(os.path.join(TMP, "memo", nm + ".json"), {"n": nm})
                NA._read(os.path.join(TMP, "memo", nm + ".json"))
            kept = [os.path.basename(p) for p in NA._MEMO if os.path.dirname(p) == os.path.join(TMP, "memo")]
        finally:
            NA.MEMO_MAX = mx0
        ok(m1 is m2_ and m3 == {"v": 22} and kept == ["c.json", "d.json", "e.json"] and mx0 >= 2000,
           "the memo: a file is parsed once per version (mtime + size), read again when it changes; when full the oldest goes first "
           "(never every file at once); room for 2,000+ files")
    after = snap(LIB, LAB)

    print("2. the guards")
    ok(before == after, f"no file under the fixtures moved while the window read them ({len(before)} files: mtime + size)")
    ok(WRITES == [], f"nothing was opened for writing under the fixtures or this PC's library/ while the window read ({WRITES[:3]})")
    ok(NET == [] and YT == [] and CALLED == [],
       f"0 YouTube calls: no socket left this PC, yt_dlp never ran, no YouTube reader / hiding reader / browser launch was called "
       f"({NET[:2]}, {YT[:2]}, {CALLED[:3]})")

    # ============================================================ 12. the sample the page codes against
    print("12. tools/fixtures/nicheapp_sample.json")

    def trim(card, n=3):
        return {k: (v[:n] if isinstance(v, list) and k in ("uploads", "shorts", "outliers", "short_outliers", "lines", "items") else v)
                for k, v in card.items()}

    picks = [V_OUT, F_HOT, S_OUT, ST1, SW_FB, VC1, SCR1, SR_MID, F_NOAGE, F_CARRY]
    sample = {
        "_about": ("Made-up answers of the Niche window's API, written by tools/nicheapp_selftest.py --write-sample from its fixtures "
                   "(every id, title and number is invented). The shapes are checked by that test on every run; the rules behind each "
                   "number: python -m app.nicheapp. Times are epoch seconds; *_late = days the numbers may be older than *_at."),
        "GET /api/nicheapp/videos": {"rows": [rows[v] for v in picks], "strip": A["strip"], "counts": A["counts"], "read_at": A["read_at"]},
        "GET /api/nicheapp/channel/<cid> (full read)": trim(cf),
        "GET /api/nicheapp/channel/<cid> (light read)": trim(cl),
        "GET /api/nicheapp/channel/<cid> (never read)": {"id": CH_NONE, "read": False},
        "GET /api/nicheapp/transcript/<vid>": trim(t),
        "GET /api/nicheapp/transcript/<vid> (no captions kept)": t2,
        "GET /api/nicheapp/transcript/<vid> (never read)": {"id": "zzNotRead01", "read": False},
        "GET /api/nicheapp/similar/<vid>": trim(s),
        "GET /api/nicheapp/similar/<vid> (none kept)": {"id": "zzNotKept01", "kept": False},
        "POST /api/nicheapp/open": {"window": True},
        "errors": {"404 a bad id": {"error": "id"}, "400 POST /api/nicheapp/open": {"error": "step"},
                   "400 GET /api/nicheapp/videos?type=": {"error": "type"}, "500 a file the reader cannot handle": {"error": "read"}},
    }
    if WRITE_SAMPLE:
        os.makedirs(os.path.dirname(SAMPLE), exist_ok=True)
        with open(SAMPLE, "wb") as fh:
            fh.write((json.dumps(sample, indent=1, ensure_ascii=True) + "\n").replace("\n", "\r\n" if CRLF else "\n").encode("ascii"))
        print(f"  (written: {os.path.relpath(SAMPLE, ROOT)})")
    ok(os.path.isfile(SAMPLE), "tools/fixtures/nicheapp_sample.json exists (python tools/nicheapp_selftest.py --write-sample writes it)")
    raw = open(SAMPLE, "rb").read()
    have = json.loads(raw.decode("ascii"))

    def shape(o):
        if isinstance(o, dict):
            return {k: shape(v) for k, v in o.items()}
        if isinstance(o, list):
            return [shape(o[0])] if o else []
        return type(o).__name__ if o is not None else None

    def keys_of(o):
        return sorted(o) if isinstance(o, dict) else None

    live_rows = A["rows"]
    ok(one_ending(raw) and raw.isascii() and set(have) == set(sample)
       and all(keys_of(x) == keys_of(live_rows[0]) for x in have["GET /api/nicheapp/videos"]["rows"])
       and keys_of(have["GET /api/nicheapp/videos"]["counts"]) == keys_of(A["counts"])
       and all(keys_of(have[k]) == keys_of(sample[k]) for k in sample if k.startswith("GET") or k.startswith("POST")),
       "the sample has exactly the answers' keys (every row, the counts, the channel cards, transcript, similar)")
    ok(all(keys_of(x) == keys_of(cf["uploads"][0]) for k in ("GET /api/nicheapp/channel/<cid> (full read)", "GET /api/nicheapp/channel/<cid> (light read)")
           for x in have[k]["uploads"] + have[k]["shorts"])
       and all(keys_of(x) == keys_of(s["items"][0]) for x in have["GET /api/nicheapp/similar/<vid>"]["items"])
       and all({"kind", "at"} <= set(x) <= {"kind", "at", "label", "sid", "rid", "key", "niche", "late", "fallback"}
               for r_ in have["GET /api/nicheapp/videos"]["rows"] for x in r_["src"])
       and [r_["id"] for r_ in have["GET /api/nicheapp/videos"]["rows"]] == picks,
       "... and its uploads, similar items and src entries too (made-up rows of every source)")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({CHECKS[0]} checks)")
