"""Download lanes whose saved YouTube login went stale (bug mwdh701b, 2026-11-12: a member's 3 proxy lanes each stopped at their FIRST
bot check - their logins, exported ~1.5 h before from browser profiles that stayed open, had been retired - and 76 shots became
photos / library clips / cards with no word why). A dry run, fully offline, on the fetch_lanes_selftest harness: fake proxies that
are never dialled (their handshake set as working), the REAL studio.fetch lookups / lane workers / journal and the REAL
studio.netproxy lanes + login checks, with only yt_dlp.YoutubeDL made up (it answers by the lane's IP and the login it carries, and
gives yt-dlp's own "cookies are no longer valid" warning for a dead login), a fake picture check, temp .env / .lanes / projects.

  .venv\\Scripts\\python.exe tools\\lane_login_selftest.py      -> "ALL OK (N checks)" or the first failed check

 1 the limits stay: BOT_LIMIT 6, SPARE_BOT_LIMIT 1; a bare proxy lane stops at its first bot check with the words of before
 2 a lane WITH its own login: its first bot check stops it, the line names lane N + Proxy M, says its saved login looks stale,
   has the safe-export steps and "joins this run again by itself" - never the fake host, user or password
 3 yt-dlp's warning without a bot check: one line per lane, its next lookups make ONE request (no login - counted), logins.json
   'stale'; the home cookies.txt says the same in its own words
 4 the rejoin: the same file dropped again or a home-account file -> no rejoin; a FRESH login -> the lane joins again at the next
   tick (its line, real clips again, a video bot-checked before looked up again); bot-checked again -> the 'flagged' words
 5 the check before a long fetch: 40 shots, lane 2 stale (the video still came) and lane 3 blocked -> 3 lines; lane 2 runs without
   its login, lane 3 starts out (no lookup through it); a verdict under 20 min -> no new call; a 10-shot redo / bare lanes -> no
   check; the console's check before --detach serves the run (no 2nd call); stale at the check + a fresh login dropped then ->
   lane 2's lookups carry it; a fresh login landing at the bot check -> the stop records the DEAD file, the lane joins again; the
   PC's YouTube queue busy -> the check gives up after its bounded wait (0 calls, "unknown", a rejoin stays out); a lane another
   process holds / another job rides -> never asked
 6 the wait: every lane out mid-run -> journal login_wait + the bar + no YouTube request while it waits; a refreshed login -> the
   run goes on with clips; the wait over -> the stand-ins; YTA_LOGIN_WAIT_MIN=0 -> at once as before; every lane blocked at the
   start -> NoLane (exit 5), no shot written
 7 the marks: the stand-ins of a run with no lane left and the shot that fell back after HANDBACK_MAX carry yt_skipped; an image
   shot's photo and a failed-download card do not
 8 --retry-skipped: exactly the marked shots (the others byte for byte), real clips replace the stand-ins, nothing better -> each
   keeps its stand-in (the mark gone when YouTube was searched to its end, kept when it was skipped again); none marked -> exit 0 +
   its line; with ids -> the usage line; the journal's what; app.status's carry-on repeats the flag
 9 the summary + app.status: _finish's last line (the count + the command), the bar, fetch_run.json skipped_yt / lanes_out; check:
   the FOOTAGE line + VERDICT of a done fetch with marks, the WAITING and LANES lines while it runs
10 the lane test: a lane login + the warning -> PROBLEM 'no longer works' although the video answered; recorded; the page row's
   login_state; a new login (attach_cookies) drops it
11 no secrets: no proxy password and no cookie value in any line, sources.json, fetch_run.json or logins.json"""
import contextlib, glob, io, json, os, re, shutil, subprocess, sys, tempfile, threading, time
__import__("os").environ.setdefault("YTA_NO_COMMUNITYLIB", "1")   # (the community library is ON since 2026-11-26: this test never asks the real index)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
TMP = tempfile.mkdtemp(prefix="lane_login_selftest_")
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_FETCH_LANES", "http_proxy",
          "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "YTA_LOGIN_WAIT_MIN", "YTA_WEB_VIA_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
os.environ.update(YTA_NO_GATE="1", YTA_NO_POOL="1", YTA_NO_OVERLAY="1", YTA_NO_YT_LOCK="1", YTA_SOURCING_QUEUE="0",
                  YTA_FETCH_NO_SHEETS="1", NO_PROXY="", no_proxy="")
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")
N = [0]
PW = "fakePassW0rdLogin"
HOME_SID, LI = "fakeHOMEsidVALUE112233", "fakeLOGININFOvalue"


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}", flush=True)


import yt_dlp  # noqa: E402
from studio import netproxy, fetch, progress, gate as G  # noqa: E402

netproxy.ENV_FILE = os.path.join(TMP, ".env")
netproxy.LANE_DIR = LANES = os.path.join(TMP, ".lanes")
netproxy.HANDOVER_S = 0
progress.ROOT = TMP
os.makedirs(LANES)
fetch.COOKIES_TXT = os.path.join(TMP, "cookies.txt")
PX = {i: f"http://user{i}:{PW}@127.0.0.1:{9200 + i}" for i in (1, 2, 3)}


def cookie_file(path, who, home=False):
    """a Netscape cookies file with a YouTube login (LOGIN_INFO + SAPISID: yt-dlp's own test) and the marker YTA_WHO=<who>"""
    sid = HOME_SID if home else f"fakeSID{who}value"
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Netscape HTTP Cookie File\n" + "".join(f".youtube.com\tTRUE\t/\tTRUE\t0\t{n}\t{v}\n" for n, v in (
            ("LOGIN_INFO", f"{LI}{who}"), ("SAPISID", f"fakeSAPISID{who}"), ("SID", sid), ("YTA_WHO", who))))


cookie_file(fetch.COOKIES_TXT, "home", home=True)


def env(proxies=(1, 2, 3), logins=(1, 2, 3), direct=False):
    """the saved lanes (proxy i with its own login 'spare<i>' when i in logins); every handshake 'works' (never dialled); every
    per-run state cleared"""
    lines = (["YTA_LANES_DIRECT=1"] if direct else []) + [f"YTA_PROXIES={PX[i]}" + (f" # login:spare{i}" if i in logins else "")
                                                            for i in proxies]
    open(netproxy.ENV_FILE, "w").write("\n".join(lines) + "\n")
    for i in (1, 2, 3):
        cookie_file(os.path.join(LANES, f"cookies_spare{i}.txt"), f"spare{i}")
    with contextlib.suppress(OSError):
        os.remove(os.path.join(LANES, netproxy.LOGINS_NAME))
    netproxy._STATE.clear(); netproxy._HINTED.clear()
    for l in netproxy.lanes(every=True):
        if l["proxy"]:
            netproxy._STATE[l["proxy"]] = ("", time.time())
    fetch._BOT.clear(); fetch._BOT["n"] = 0; fetch._LOOK.clear(); fetch._SLOW.clear(); fetch._BOT_N.clear(); fetch._NOHD.clear()
    fetch._LOGIN_BAD.clear(); fetch._REFRESHED.clear(); fetch._DEAD_H.clear()
    return {l["n"]: l for l in netproxy.lanes()}


# ------------------------------------------------------------------ the fakes
LK = threading.Lock()
CALLS, PSET, ALL_OUT, OUTS = [], [], [], []
CFG = {}
DEAD_TXT = ("The provided YouTube account cookies are no longer valid. They have likely been rotated in the browser as a security "
            "measure. For tips on how to effectively export YouTube cookies, refer to  "
            "https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies .")   # yt-dlp's own words (_base.py)


def cfg(**k):
    CFG.clear()
    CFG.update({"hits": vids(8), "ip_bot": set(), "need_login": set(), "dead": set(), "dl_s": 0.02, "photos": [], "fail": set(),
                "search_bot": set()})
    CFG.update(k)


def vids(n, dur=300, name="Boat harbour drone footage"):
    return [{"id": f"vid{chr(97 + i % 26) * 7}{i:02d}", "title": f"{name} {i}", "duration": dur} for i in range(n)]


def lane_of(o):
    """the lane a yt-dlp call goes through: this thread's lane, else the proxy in its options"""
    lid = fetch._lid()
    if lid:
        return lid
    p = str(o.get("proxy") or "")
    return next((l["id"] for l in netproxy.lanes(every=True) if l["proxy"] and l["proxy"] == p), "direct" if not p else "?")


def who_of(ck):
    try:
        m = re.search(r"\tYTA_WHO\t(\S+)", open(ck, encoding="utf-8").read()) if ck else None
    except OSError:
        m = None
    return m.group(1) if m else None


class FakeYDL:
    """yt_dlp.YoutubeDL made up: the answer goes by the lane's IP (CFG ip_bot: a robot check whatever it carries; need_login: one
    unless it carries a WORKING login) and the login (CFG dead: yt-dlp's warning, and it counts as logged out)"""

    def __init__(self, opts=None, auto_init=True):
        self.o = dict(opts or {})

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def extract_info(self, url, download=False, process=True, **k):
        vid = url.rsplit("=", 1)[-1]
        lid, who = lane_of(self.o), who_of(self.o.get("cookiefile"))
        with LK:
            CALLS.append(("test" if process is False and "format" not in self.o else "lookup", lid, vid, who, time.time()))
            #   (2026-11-23, the durable YouTube fix B1: the lookup asks with process=False too - with its format; a lane's login
            #    test never names one)
        lg = self.o.get("logger")
        if who and who in CFG["dead"] and lg is not None:
            lg.warning(DEAD_TXT)
        working = bool(who) and who not in CFG["dead"]
        if lid in CFG["ip_bot"] or (lid in CFG["need_login"] and not working):
            if CFG.get("on_bot"):                                 # (a check's hook: what the member does at that very moment)
                CFG["on_bot"](lid, who)
            raise yt_dlp.utils.DownloadError(f"ERROR: [youtube] {vid}: Sign in to confirm you're not a bot. Use --cookies-from-browser")
        return {"id": vid, "title": vid, "url": "https://rr1---sn.googlevideo.invalid/videoplayback?x=1", "duration": 300,
                "formats": [{"format_id": "137", "height": 1080, "vcodec": "avc1", "url": "https://x.invalid/v"}],
                "license": "Creative Commons Attribution license (reuse allowed)"}


yt_dlp.YoutubeDL = FakeYDL
REAL_LOOKUP = fetch._lookup


def fake_search(q, limit=8, cc=True, own_login=None):
    lid = fetch._lid()
    if lid in CFG["search_bot"]:
        raise RuntimeError("ERROR: [youtube:search] Sign in to confirm you're not a bot")
    time.sleep(0.005)
    return [dict(h) for h in CFG["hits"]]


def fake_dl(vid, dest, start, dur, total=0, tell=None):
    """the real lookup (its login order, its bot-check count, the dead-login warning) through FakeYDL, then a file - no download"""
    REAL_LOOKUP(vid)
    if vid in CFG["fail"]:
        raise RuntimeError("HTTP Error 500: the piece failed (test)")
    time.sleep(CFG["dl_s"])
    open(dest, "wb").write(b"\0" * 6000)
    return {"title": vid, "uploader": "Someone", "license": "Creative Commons Attribution license (reuse allowed)"}


def fake_openverse(q, dest, min_w=900, exclude=None, subject=None, line=""):
    for u in CFG["photos"]:
        if exclude and u in exclude:
            continue
        open(dest, "wb").write(b"x" * 100)
        return {"title": "a harbour photo", "url": u, "license": "CC BY", "author": "someone"}
    return None


fetch._yt_search, fetch.yt_download, fetch._probe = fake_search, fake_dl, (lambda p: (1920, 1080, 60.0))
fetch.clean_offset = lambda path, need, have: 0.0
fetch.has_talking_head = lambda p: False
fetch.openverse_image = fake_openverse
fetch.wiki_image = lambda q, dest, subject=None, line="", **k: None
fetch.web_image = lambda *a, **k: None
fetch.web_screenshot = lambda *a, **k: None
fetch.sheets = lambda slug: None
fetch._Ahead.start = lambda *a, **k: None
fetch.SEARCH_GAP_S = 0.01
fetch.RUN_MEMORY = False
fetch.JOIN_S = 0.3
fetch.BEAT_S = 0.2
G.score, G.warm = (lambda path, texts: 0.5), (lambda: None)
G.clip_emb, G.score_emb = (lambda path: ("emb", path)), (lambda emb, texts: 0.5)
G.slide_prob = lambda path, ws=None, lt="": None
G.slide_reason = lambda path, lt="": None
G.file_reason = lambda path: None
G.slide_ban = lambda *a, **k: None
G.prefetch = lambda path, extra=None: None
_pset = progress.set


def _rec_set(slug, step, pct, detail="", quiet=False):
    PSET.append((slug, pct, detail))
    return _pset(slug, step, pct, detail, quiet)


progress.set = _rec_set
STOCK = os.path.join(TMP, "stock")
os.makedirs(STOCK)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=10", "-t", "80", "-c:v", "libx264",
                "-preset", "ultrafast", "-pix_fmt", "yuv420p", os.path.join(STOCK, "harbour1.mp4")], check=True)
for i in (2, 3, 4, 5, 6):
    shutil.copy(os.path.join(STOCK, "harbour1.mp4"), os.path.join(STOCK, f"harbour{i}.mp4"))
json.dump([{"file": f"harbour{i}.mp4", "words": ["boat", "harbour"]} for i in range(1, 7)], open(os.path.join(STOCK, "stock.json"), "w"))
fetch.STOCK_DIR = STOCK
os.makedirs(os.path.join(TMP, "projects"))
os.chdir(TMP)


def plan(slug, n, gap=10.0, kinds=None):
    d = os.path.join(TMP, "projects", slug)
    os.makedirs(d, exist_ok=True)
    shots = [{"id": i + 1, "kind": (kinds or {}).get(i + 1, "video"), "start": i * gap, "text": f"the boat in the harbour, line {i + 1}",
              "queries": ["boat harbour", "boat harbour drone"]} for i in range(n)]
    json.dump({"subject": "boat", "photo_every": 0, "commentary": False, "shots": shots},
              open(os.path.join(d, "plan.json"), "w", encoding="utf-8"))
    json.dump({"duration": n * gap}, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    return d


def sources(slug):
    try:
        return json.load(open(os.path.join(TMP, "projects", slug, "sources.json"), encoding="utf-8"))
    except OSError:
        return {}


def journal(slug):
    return json.load(open(os.path.join(TMP, "projects", slug, "fetch_run.json"), encoding="utf-8"))


def run(slug, redo=None, what=None, timeout=120, during=None, wait_min=None):
    """fetch.fetch(slug) as the page runs it -> (console lines, seconds, the error raised or None); during(buf) runs alongside"""
    if wait_min is None:
        os.environ.pop("YTA_LOGIN_WAIT_MIN", None)
    else:
        os.environ["YTA_LOGIN_WAIT_MIN"] = str(wait_min)
    CALLS.clear()
    out, res = io.StringIO(), {}

    def go():
        try:
            fetch.fetch(slug, redo, what=what)
        except BaseException as e:                                  # noqa: BLE001
            res["e"] = e
    t0 = time.time()
    with contextlib.redirect_stdout(out):
        th = threading.Thread(target=go, daemon=True)
        th.start()
        if during:
            during(out)
        th.join(timeout)
    ALL_OUT.append(out.getvalue())
    if th.is_alive():
        raise SystemExit(f"FAILED: the fetch of {slug} hung (over {timeout} s)\n{out.getvalue()[-3000:]}")
    os.environ.pop("YTA_LOGIN_WAIT_MIN", None)
    return out.getvalue().splitlines(), time.time() - t0, res.get("e")


def wait_for(buf, pat, timeout=60):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if re.search(pat, buf.getvalue()):
            return True
        time.sleep(0.05)
    return False


def lookups(lid, after=0.0):
    return [c for c in CALLS if c[0] == "lookup" and c[1] == lid and c[4] >= after]


try:
    # ================================================================ 1. the limits stay
    print("1. the stop limits stay; a bare proxy lane stops with the words of before")
    ok(fetch.BOT_LIMIT == 6 and fetch.SPARE_BOT_LIMIT == 1, "BOT_LIMIT 6 (the home lane), SPARE_BOT_LIMIT 1 (a proxy lane)")
    L = env(proxies=(1, 2), logins=())
    cfg(ip_bot={L[2]["id"]})
    plan("b1", 6, gap=50.0)
    lines, _, e = run("b1", wait_min=0)
    st = [l for l in lines if l.startswith("[fetch] lane 2 stopped:")]
    ok(e is None and len(st) == 1 and "YouTube asked its IP for a bot check 1 time(s) in a row" in st[0] and "stale" not in st[0]
       and "goes to another lane" in st[0], f"a bare lane: its first bot check, today's words: {st[:1]}")
    ok(all(v.get("platform") == "youtube" for v in sources("b1").values()), "...its shot went to the other lane")

    # ================================================================ 2. a lane with its own login
    print("2. a lane WITH its own login: its first bot check stops it - its saved login looks stale")
    L = env()
    cfg(need_login={L[3]["id"]}, dead={"spare3"})
    plan("o2", 9, gap=50.0)
    lines, _, e = run("o2", wait_min=0)
    st = [l for l in lines if l.startswith("[fetch] lane 3 stopped:")]
    ok(e is None and len(st) == 1, f"lane 3 stopped once ({len(st)})")
    s0 = st[0] if st else ""
    ok("Proxy 3's saved YouTube login looks stale" in s0 and "robot check even with this proxy's own YouTube login" in s0
       and "added " in s0, f"...names the lane and its box, says its saved login looks stale: {s0[:170]}")
    ok("youtube.com/robots.txt" in s0 and "without logging out" in s0 and "joins this run again by itself" in s0
       and "goes to another lane" in s0, "...with the safe-export steps and 'joins this run again by itself'")
    ok(PW not in s0 and "127.0.0.1" not in s0 and "user3" not in s0, "...never the proxy's host, user or password")
    ok(all(v.get("platform") == "youtube" for v in sources("o2").values()), "the other lanes did every shot")
    lv = netproxy.login_verdict(L[3])
    ok(lv and lv["state"] == "blocked", f"logins.json: lane 3 blocked for its current file ({lv})")

    # ================================================================ 3. the warning without a bot check
    print("3. yt-dlp's 'cookies are no longer valid' without a bot check")
    L = env()
    cfg(dead={"spare2"})
    plan("w3", 12, gap=50.0)
    lines, _, e = run("w3", wait_min=0)
    dl = [l for l in lines if "its saved YouTube login no longer works" in l]
    ok(e is None and len(dl) == 1 and dl[0].startswith("[fetch] lane 2 (Proxy 2):") and "WITHOUT it" in dl[0],
       f"said once for lane 2: {dl[:1]}")
    l2 = lookups(L[2]["id"])
    ok(l2 and l2[0][3] == "spare2" and all(c[3] is None for c in l2[1:]) and len({c[2] for c in l2}) == len(l2),
       f"lane 2: its first lookup carried the dead login, every later one ONE request without it ({len(l2)} lookups)")
    ok(all(v.get("platform") == "youtube" for v in sources("w3").values()), "every shot still got its clip")
    ok(netproxy.login_verdict(L[2])["state"] == "stale" and [r["n"] for r in netproxy.stale_logins()] == [2],
       "logins.json: lane 2 stale (its box / the bell / preflight read it)")
    L = env(proxies=())                                          # the home internet only: cookies.txt
    cfg(need_login={"direct"}, dead={"home"})
    plan("w3h", 3, gap=50.0)
    lines, _, e = run("w3h", wait_min=0)
    hl = [l for l in lines if "your cookies.txt no longer works" in l]
    ok(len(hl) == 1 and "close that YouTube tab" in hl[0], f"the home cookies.txt: the same in its own words: {hl[:1]}")
    hd = lookups("direct")
    ok(sum(1 for c in hd if c[3] == "home") == 1, f"...and it is left out after it ({[c[3] for c in hd]})")

    # ================================================================ 4. the rejoin
    print("4. a stopped lane takes its fresh login back mid-run")
    L = env(proxies=(1, 2), logins=(1, 2))
    cfg(need_login={L[1]["id"], L[2]["id"]}, dead={"spare1", "spare2"}, dl_s=0.05)
    plan("r4", 10, gap=50.0)
    seen = {}

    def during4(buf):
        if not wait_for(buf, r"Waiting up to", 60):
            return
        f1, f2 = os.path.join(LANES, "cookies_spare1.txt"), os.path.join(LANES, "cookies_spare2.txt")
        t = time.time()
        open(f1, "wb").write(open(f1, "rb").read())               # the same file again: the same hash
        os.utime(f1, (t + 5, t + 5))
        shutil.copy(fetch.COOKIES_TXT, f2)                        # the home account on lane 2: never taken back
        time.sleep(1.2)
        seen["no_rejoin"] = "joins again" not in buf.getvalue()
        seen["calls_wait"] = [c for c in CALLS if c[4] >= t]       # (the hashes were read; no YouTube request)
        cookie_file(f1, "fresh1")                                 # a FRESH login on lane 1
        seen["t_fresh"] = time.time()
        CFG["dead"] = {"spare2"}
    lines, secs, e = run("r4", during=during4, wait_min=1)
    ok(seen.get("no_rejoin") and not [c for c in seen.get("calls_wait", []) if c[0] == "lookup"],
       "the same file dropped again / a home-account file: no rejoin, no lookup")
    jl = [l for l in lines if "joins again: its YouTube login was refreshed" in l]
    ok(e is None and len(jl) == 1 and jl[0].startswith("[fetch] lane 1 (Proxy 1) joins again"), f"lane 1 joins again: {jl[:1]}")
    after = lookups(L[1]["id"], seen.get("t_fresh", 0))
    ok(after and all(c[3] == "fresh1" for c in after) and all(v.get("platform") == "youtube" for v in sources("r4").values()),
       f"...with its fresh login: every shot got a real clip ({len(after)} lookups after it)")
    bot_before = {c[2] for c in CALLS if c[1] == L[1]["id"] and c[4] < seen.get("t_fresh", 0)}
    ok(bot_before & {c[2] for c in after}, "...a video bot-checked before was looked up again with the new login")
    ok(netproxy.login_verdict(netproxy.lanes()[0])["state"] == "ok", "logins.json: lane 1 ok again")
    L = env(proxies=(1, 2), logins=(1, 2))                       # bot-checked again after its fresh login: flagged
    cfg(need_login={L[1]["id"], L[2]["id"]}, dead={"spare1", "spare2"}, dl_s=0.05)
    plan("r4b", 10, gap=50.0)

    def during4b(buf):
        if not wait_for(buf, r"Waiting up to", 60):
            return
        cookie_file(os.path.join(LANES, "cookies_spare1.txt"), "fresh1b")
        if wait_for(buf, r"lane 1 \(Proxy 1\) joins again", 30) and wait_for(buf, r"\[fetch\] shot \d+ \(lane 1\): OK", 30):
            CFG["ip_bot"] = {L[1]["id"]}                          # its IP / its new account flagged (after a real clip)
    lines, _, e = run("r4b", during=during4b, wait_min=0.15)
    fl = [l for l in lines if l.startswith("[fetch] lane 1 stopped:") and "even with a fresh login" in l]
    ok(e is None and len(fl) == 1 and "flagged" in fl[0], f"bot-checked again with a fresh login: the 'flagged' words: {fl[:1]}")

    # ================================================================ 5. the check before a long fetch
    print("5. the login check before a long fetch")
    L = env()
    cfg(dead={"spare2", "spare3"}, need_login={L[3]["id"]}, hits=vids(60))   # (60 videos: a video gives at most 2 shots of one plan)
    plan("c5", 40, gap=20.0)
    lines, _, e = run("c5", wait_min=0)
    head = [l for l in lines if l.startswith("[lanes] login check before this 40-shot fetch")]
    rows = {n: next((l for l in lines if l.startswith(f"[lanes]   lane {n} (Proxy {n}):")), "") for n in (1, 2, 3)}
    ok(e is None and len(head) == 1 and "one YouTube call per proxy" in head[0], f"the check said once: {head[:1]}")
    ok("its YouTube login works" in rows[1] and "LOGIN STALE - YouTube says its saved cookies are no longer valid" in rows[2]
       and "go on without it" in rows[2] and "LOGIN STALE" in rows[3] and "kept out of this run" in rows[3],
       f"lane 1 works, lane 2 stale, lane 3 blocked: {rows[2][:90]} | {rows[3][:110]}")
    tests = [c for c in CALLS if c[0] == "test"]
    ok(len(tests) == 3, f"ONE YouTube call per own-login lane ({len(tests)})")
    ok(lookups(L[2]["id"]) and all(c[3] is None for c in lookups(L[2]["id"])), "lane 2 runs WITHOUT its dead login")
    ok(not lookups(L[3]["id"]) and all(v.get("platform") == "youtube" for v in sources("c5").values()),
       "lane 3 starts out: no lookup through it; lanes 1-2 did every shot" + (
           "" if not lookups(L[3]["id"]) and all(v.get("platform") == "youtube" for v in sources("c5").values()) else
           f" - lane 3 lookups {len(lookups(L[3]['id']))}, platforms {sorted({v.get('platform') for v in sources('c5').values()})}\n"
           + "\n".join(l for l in lines if l.startswith(("[fetch] lane", "[fetch] 2 lanes", "[fetch] 3 lanes", "[fetch] lanes")))))
    plan("c5b", 40, gap=20.0)
    lines, _, e = run("c5b", wait_min=0)
    ok(any("checked minutes ago - no new YouTube call" in l for l in lines) and not [c for c in CALLS if c[0] == "test"],
       "a verdict under 20 min for the same files: used again, no new call")
    plan("c5c", 40, gap=20.0)
    lines, _, e = run("c5c", redo=list(range(1, 11)), wait_min=0)
    ok(not any("login check" in l for l in lines), "a 10-shot redo: no check")
    L = env(logins=())
    cfg()
    plan("c5d", 40, gap=20.0)
    lines, _, e = run("c5d", wait_min=0)
    ok(not any("login check" in l for l in lines) and not [c for c in CALLS if c[0] == "test"], "bare lanes: no check")
    L = env()
    cfg(dead={"spare2"})
    plan("c5e", 40, gap=20.0)
    con = io.StringIO()
    with contextlib.redirect_stdout(con):
        fetch.login_precheck(fetch._todo_light("c5e"), out=print)    # what the console does before --detach
    n_tests = len([c for c in CALLS if c[0] == "test"])
    lines, _, e = run("c5e", wait_min=0)
    ok("LOGIN STALE" in con.getvalue() and n_tests == 3 and not [c for c in CALLS if c[0] == "test"]
       and any("checked minutes ago" in l for l in lines), "the console's check before --detach: said there, the run makes no 2nd call")

    # review: the check says lane 2 is stale and the member drops a fresh export on its box right away, as the line asks, while the
    # run goes on - lane 2's next lookup carries the FRESH login (left out, it met a bot check with no login and never came back)
    f2 = os.path.join(LANES, "cookies_spare2.txt")
    real_pre, AFTER = fetch.login_precheck, []

    def pre_then(*a, **k):                                        # what happens right after the check, before any lookup
        rows = real_pre(*a, **k)
        for fn in AFTER:
            fn()
        return rows
    fetch.login_precheck = pre_then
    try:
        L = env()
        cfg(dead={"spare2"}, hits=vids(60))                       # stale at the check (the video still came) ...
        AFTER[:] = [lambda: CFG.update(need_login={L[2]["id"]}),  # ... its IP asks a robot check of every call without a login
                    lambda: cookie_file(f2, "fresh2")]            # ... and the fresh export lands on its box right away
        plan("c5f", 40, gap=20.0)
        lines, _, e = run("c5f", wait_min=0)
        l2 = lookups(L[2]["id"])
        ok(e is None and any(l.startswith("[lanes]   lane 2 (Proxy 2): LOGIN STALE - YouTube says") for l in lines) and l2
           and all(c[3] == "fresh2" for c in l2) and not any(l.startswith("[fetch] lane 2 stopped:") for l in lines),
           f"stale at the check, a fresh login dropped then: every lane-2 lookup carries it, no stop ({[c[3] for c in l2][:4]})")
        ok(sum("lane 2 (Proxy 2): a fresh YouTube login is on its box" in l for l in lines) == 1
           and all(v.get("platform") == "youtube" for v in sources("c5f").values()), "...said once; every shot a real clip")
        # blocked at the check (its first lane starts out) and the fresh export lands while the check still runs: the lane's stop
        # keeps the CHECKED file's hash, so the fresh login brings it back through its own check (the new hash kept it out all run)
        L = env()
        cfg(dead={"spare2"}, need_login={L[2]["id"]}, hits=vids(60), dl_s=0.05)
        AFTER[:] = [lambda: cookie_file(f2, "fresh2b")]
        plan("c5h", 40, gap=20.0)
        lines, _, e = run("c5h", wait_min=0)
        l2 = lookups(L[2]["id"])
        tests2 = [c[3] for c in CALLS if c[0] == "test" and c[1] == L[2]["id"]]
        ok(e is None and any(l.startswith("[lanes]   lane 2 (Proxy 2): LOGIN STALE") and "kept out" in l for l in lines)
           and tests2 == ["spare2", "fresh2b"] and l2 and all(c[3] == "fresh2b" for c in l2),
           f"blocked at the check, a fresh login dropped then: its own check of the fresh login, then lane 2 runs with it "
           f"(checks {tests2}, lookups {sorted({c[3] for c in l2}, key=str)})")
    finally:
        fetch.login_precheck = real_pre
    # ...and the fresh file lands just as the lane (its dead login left out) meets its bot check: the stop records the DEAD file, so
    # the fresh one brings the lane back through its check - never 'blocked' for a login that was never used
    fetch.login_precheck = pre_then
    L = env()
    cfg(dead={"spare2"}, hits=vids(60), dl_s=0.05)
    AFTER[:] = [lambda: CFG.update(need_login={L[2]["id"]})]
    dead_h, dropped, notes = netproxy.login_hash(f2), [], []

    def fresh_at_bot(lid, who):
        if lid == L[2]["id"] and who is None and not dropped:
            dropped.append(len(CALLS))                            # (the bot-checked call is CALLS[-1]: every call after it)
            cookie_file(f2, "fresh2r")
    CFG["on_bot"] = fresh_at_bot
    real_note = netproxy.login_note

    def rec_note(lid, state, why="", h=None, path=None):
        notes.append((lid, state, h if h is not None else netproxy.login_hash(path)))
        return real_note(lid, state, why, h=h, path=path)
    netproxy.login_note = rec_note
    plan("c5g", 40, gap=20.0)
    try:
        lines, _, e = run("c5g", wait_min=0)
    finally:
        netproxy.login_note, fetch.login_precheck = real_note, real_pre
    after = [c for c in CALLS[dropped[0]:] if c[0] == "lookup" and c[1] == L[2]["id"]] if dropped else []
    blk = [n for n in notes if n[0] == L[2]["id"] and n[1] == "blocked"]
    ok(e is None and dropped and sum(l.startswith("[fetch] lane 2 stopped:") for l in lines) == 1
       and any("lane 2 (Proxy 2) joins again" in l for l in lines) and after and all(c[3] == "fresh2r" for c in after),
       f"a fresh login landing at the bot check: lane 2 stops, then joins again with it ({len(after)} lookups after, "
       f"{sorted({str(c[3]) for c in after})})")
    ok(blk and all(n[2] == dead_h for n in blk) and netproxy.login_verdict(netproxy.lanes()[1])["state"] == "ok",
       f"the stop's 'blocked' went to the dead file, never the fresh one; the fresh one checked ok ({len(blk)} note(s))")
    ok(fetch.BOT_LIMIT == 6 and fetch.SPARE_BOT_LIMIT == 1, "the stop limits unchanged")

    # review: the check waits at most LOGIN_LOCK_WAIT_S for the PC's YouTube queue (a Podcast / Stream link download holds it for a
    # whole episode: the console's check before --detach hung behind it) - then no call at all, "unknown": the run of before
    from studio import ytlock as YL
    L = env()
    cfg()
    saved = (YL.LOCK, YL.QUEUE, YL.DL_DIR, YL.GAP, netproxy.LOGIN_LOCK_WAIT_S, fetch.REJOIN_LOCK_WAIT_S)
    yd = os.path.join(TMP, "ytlock")
    os.makedirs(yd)
    YL.LOCK, YL.QUEUE, YL.DL_DIR, YL.GAP = os.path.join(yd, ".yt.lock"), os.path.join(yd, ".yt.queue"), os.path.join(yd, "dl"), 0
    netproxy.LOGIN_LOCK_WAIT_S, fetch.REJOIN_LOCK_WAIT_S = 1, 1
    os.environ.pop("YTA_NO_YT_LOCK", None)
    held, go = threading.Event(), threading.Event()

    def hold():
        with YL.YtLock(what="a podcast link (test)"):
            held.set()
            go.wait(60)
    th = threading.Thread(target=hold, daemon=True)
    th.start()
    try:
        held.wait(10)
        CALLS.clear()
        con, t0 = io.StringIO(), time.time()
        with contextlib.redirect_stdout(con):
            rows = fetch.login_precheck(40, netproxy.lanes(), out=print)
        secs = time.time() - t0
        ok(held.is_set() and len(rows) == 3 and all(r["state"] == "unknown" and r.get("busy") for r in rows) and not CALLS and secs < 8,
           f"another YouTube job holds the PC's queue: the check gives up after its wait ({secs:.1f} s), 0 calls, 'unknown'")
        ok(con.getvalue().count("another YouTube job is using this PC's YouTube queue) - it runs as usual") == 3,
           "...each lane said in plain words: it runs as usual")
        ok(netproxy.login_verdict(L[2]) is None, "...nothing recorded for a check that never ran")
        lz = fetch._Lanes.__new__(fetch._Lanes)                  # a mid-run rejoin at that moment: it stays out, the same fresh
        lz.tried, lz.botout = {}, {L[2]["id"]: "0" * 16}          # login is asked again at the next join tick
        cookie_file(f2, "fresh2z")
        with contextlib.redirect_stdout(io.StringIO()):
            back = lz._rejoin(netproxy.lanes()[1])
        ok(back is False and not lz.tried.get(L[2]["id"]) and L[2]["id"] in lz.botout and not CALLS,
           "a rejoin with the queue busy: never back unchecked, its fresh login tried again later, 0 calls")
    finally:
        go.set()
        th.join(30)
        time.sleep(0.3)                                           # (the lock's release thread: GAP 0)
        YL.LOCK, YL.QUEUE, YL.DL_DIR, YL.GAP, netproxy.LOGIN_LOCK_WAIT_S, fetch.REJOIN_LOCK_WAIT_S = saved
        os.environ["YTA_NO_YT_LOCK"] = "1"

    # review: one job per IP - the check never asks a lane another process downloads on (its lane lock) or another job rides
    # unlocked (its ride mark): the console's check before --detach runs outside the sourcing turn
    L = env()
    cfg()
    other = os.getppid()                                          # a live process that is not this one
    mk = [netproxy._lock(L[2]["id"]), os.path.join(LANES, f"ride_{other}_1.json")]
    json.dump({"pid": other, "what": "another video's footage fetch", "since": time.time()}, open(mk[0], "w"))
    json.dump({"pid": other, "lane": L[3]["id"], "what": "a podcast link", "since": time.time()}, open(mk[1], "w"))
    try:
        CALLS.clear()
        rows = {r["n"]: r for r in netproxy.login_check(netproxy.lanes(), fresh=0)}
        tests = [c for c in CALLS if c[0] == "test"]
        ok([c[3] for c in tests] == ["spare1"] and rows[2].get("busy") and rows[3].get("busy")
           and rows[2]["state"] == rows[3]["state"] == "unknown" and rows[1]["state"] == "ok",
           f"lane 2 held by another process, lane 3 ridden by another job: no call through either, lane 1 asked ({[c[3] for c in tests]})")
    finally:
        for p in mk:
            with contextlib.suppress(OSError):
                os.remove(p)

    # ================================================================ 6. the wait
    print("6. no lane left: the run waits (bounded) for a fresh login")
    L = env(proxies=(1, 2), logins=(1, 2))
    cfg(dl_s=0.05)
    plan("w6", 12, gap=50.0)
    PSET.clear()
    seen = {}

    def during6(buf):
        wait_for(buf, r"\[fetch\] shot \d+ \(lane \d\): OK", 30)   # a few real clips first: then both logins die
        CFG["need_login"] = {L[1]["id"], L[2]["id"]}
        CFG["dead"] = {"spare1", "spare2"}
        if not wait_for(buf, r"Waiting up to", 60):
            return
        t = time.time()
        time.sleep(1.0)
        seen["journal"] = journal("w6").get("login_wait")
        seen["calls"] = [c for c in CALLS if c[4] >= t]
        cookie_file(os.path.join(LANES, "cookies_spare2.txt"), "fresh2")
        CFG["dead"] = {"spare1"}
    lines, _, e = run("w6", during=during6, wait_min=1)
    wl = [l for l in lines if "no download lane can reach YouTube" in l and "Waiting up to 1 min" in l]
    ok(e is None and len(wl) == 1 and "--retry-skipped" in wl[0], f"the wait said once: {wl[:1]}")
    ok(isinstance(seen.get("journal"), dict) and "Proxy 1 or 2" in seen["journal"].get("lanes", ""), f"fetch_run.json login_wait "
                                                                                                     f"({seen.get('journal')})")
    ok(any("waiting for a fresh YouTube login on Proxy 1 or 2" in p[2] for p in PSET if p[0] == "w6"), "the bar says it")
    ok(not seen.get("calls"), f"no YouTube request while it waits ({len(seen.get('calls') or [])})")
    reg6 = sources("w6")
    ok(any("lane 2 (Proxy 2) joins again" in l for l in lines) and len(reg6) == 12
       and all(v.get("platform") == "youtube" for v in reg6.values()), "a refreshed login: the run goes on, every shot a real clip")
    L = env(proxies=(1, 2), logins=(1, 2))
    cfg(dl_s=0.05)
    plan("w6b", 8, gap=50.0, kinds={8: "image"})
    CFG["photos"] = [f"https://photos.invalid/harbour{k}.jpg" for k in range(8)]   # (one a shot: since Smart finder stage 5.1 (66bf5c7,
    # 2026-11-16) a video shot whose YouTube search was skipped takes a photo before library stock - with one photo, a video shot took it
    # and the image shot, never handed a picture already on screen, became a library clip)
    PSET.clear()

    def during6b(buf):                                            # one real clip, then both logins die and nobody refreshes them
        wait_for(buf, r"\[fetch\] shot \d+ \(lane \d\): OK", 30)
        CFG["need_login"], CFG["dead"] = {L[1]["id"], L[2]["id"]}, {"spare1", "spare2"}
    lines, secs, e = run("w6b", during=during6b, wait_min=0.05)
    reg = sources("w6b")
    ok(e is None and any("no fresh login came in" in l for l in lines) and secs >= 2.5 and len(reg) == 8,
       f"the wait over (3 s): the other shots got stand-ins ({secs:.1f} s)")
    marks = {k for k, v in reg.items() if v.get("yt_skipped")}
    ok(marks and all(reg[k].get("platform") != "youtube" for k in marks) and "8" not in marks and reg["8"].get("kind") == "image",
       f"the stand-ins carry yt_skipped ({sorted(marks, key=int)}); the image shot's photo does not")
    L = env(proxies=(1, 2), logins=(1, 2))
    cfg(need_login={L[1]["id"], L[2]["id"]}, dead={"spare1", "spare2"})
    plan("w6c", 6, gap=50.0)
    lines, secs, e = run("w6c", wait_min=0)
    ok(e is None and not any("Waiting up to" in l for l in lines) and any("no download lane is left" in l for l in lines)
       and secs < 30, "YTA_LOGIN_WAIT_MIN=0: the stand-ins at once, as before")
    L = env()
    cfg(need_login={l["id"] for l in L.values()}, dead={"spare1", "spare2", "spare3"})
    plan("w6d", 40, gap=20.0)
    lines, secs, e = run("w6d", wait_min=0.05)
    ok(isinstance(e, fetch.NoLane) and "stopped before its first shot" in str(e) and not sources("w6d"),
       f"every lane blocked at the start: the wait, then NoLane - no shot written ({type(e).__name__})")
    ok(journal("w6d").get("how", "").startswith("stopped: no download lane could reach YouTube"), "...the journal says how it ended")

    # ================================================================ 7. the marks
    print("7. which stand-ins are marked")
    L = env(proxies=(1, 2, 3), logins=())
    cfg(ip_bot={l["id"] for l in L.values()})
    plan("m7", 1)
    lines, _, e = run("m7", wait_min=0)
    r7 = sources("m7").get("1") or {}
    ok(e is None and sum("goes to another lane" in l for l in lines) == fetch.HANDBACK_MAX and r7.get("yt_skipped")
       and r7.get("platform") != "youtube", f"handed back {fetch.HANDBACK_MAX} times, then a stand-in where it is: marked ({r7.get('yt_skipped')})")
    L = env(proxies=(1,), logins=())
    cfg(hits=vids(2), fail={v["id"] for v in vids(2)})
    plan("m7b", 1)
    lines, _, e = run("m7b", wait_min=0)
    r7b = sources("m7b").get("1") or {}
    ok(e is None and r7b.get("platform") in ("none", "library") and not r7b.get("yt_skipped"),
       f"a failed download's stand-in is NOT marked ({r7b.get('platform')}, partly: {r7b.get('partly')})")

    # ================================================================ 8. --retry-skipped
    print("8. --retry-skipped: exactly the marked shots")
    before = sources("w6b")
    ids = fetch.skipped_ids("w6b")
    ok(ids == sorted(int(k) for k in marks), f"skipped_ids: the marked shots in plan order ({ids})")
    L = env(proxies=(1, 2), logins=(1, 2))
    cfg(hits=[])                                                  # YouTube searched to its end, nothing comes: each keeps its stand-in
    lines, _, e = run("w6b", redo=ids, what="--retry-skipped", wait_min=0)
    reg = sources("w6b")
    ok(e is None and all(reg[str(i)].get("file") == before[str(i)].get("file") and not reg[str(i)].get("yt_skipped") for i in ids),
       "nothing better: each keeps its stand-in, the mark gone (YouTube searched to its end)")
    ok(all(reg[k] == before[k] for k in before if int(k) not in ids), "the other shots byte for byte")
    ok(journal("w6b").get("what") == "--retry-skipped", "the journal's what: --retry-skipped")
    from app import status as AS
    AS.PROJ = os.path.join(TMP, "projects")
    ok("--retry-skipped --detach" in AS._carry_on("w6b", os.path.join(TMP, "projects", "w6b"), journal("w6b")),
       "app.status's carry-on line repeats the flag")
    plan("s8", 6, gap=50.0)
    L = env(proxies=(1, 2), logins=(1, 2))
    cfg(need_login={L[1]["id"], L[2]["id"]}, dead={"spare1", "spare2"})
    lines, _, e = run("s8", wait_min=0)
    b8 = sources("s8")
    m8 = fetch.skipped_ids("s8")
    cfg(need_login={L[1]["id"], L[2]["id"]}, dead={"spare1", "spare2"})
    lines, _, e = run("s8", redo=m8, what="--retry-skipped", wait_min=0)
    r8 = sources("s8")
    ok(m8 and all(r8[str(i)].get("yt_skipped") for i in m8), "skipped again: the mark is kept")
    L = env(proxies=(1, 2), logins=(1, 2))
    cfg()
    lines, _, e = run("s8", redo=m8, what="--retry-skipped", wait_min=0)
    r8 = sources("s8")
    ok(e is None and all(r8[str(i)].get("platform") == "youtube" and not r8[str(i)].get("yt_skipped") for i in m8)
       and any(b8[str(i)].get("platform") == "library" for i in m8), "the lanes work again: real clips replace the stand-ins")
    ok(not fetch.skipped_ids("s8"), "...nothing left to retry")
    plan("lg8", 5, gap=50.0)                                      # a video fetched BEFORE the marks: its fetch.log names them
    json.dump({"1": {"platform": "youtube", "id": "x1", "file": "media/shot_1.mp4", "kind": "video"},
               "2": {"platform": "library", "title": "harbour1", "file": "media/shot_2.mp4", "kind": "video"},
               "3": {"platform": "none", "file": None, "kind": "card", "partly": "YouTube was skipped (no working download lane / bot checks)"},
               "4": {"platform": "wikimedia", "file": "media/shot_4.jpg", "kind": "image"},
               "5": {"platform": "youtube", "id": "x5", "file": "media/shot_5.mp4", "kind": "video"}},
              open(os.path.join(TMP, "projects", "lg8", "sources.json"), "w"))
    open(os.path.join(TMP, "projects", "lg8", "fetch.log"), "w", encoding="utf-8").write(
        "[fetch] shot 1 (lane 1): OK  a boat @ 12s\n[fetch] shot 2 (lane 3): YouTube asked for a bot check (1 in a row) -> another video\n"
        "[fetch] lane 3 stopped: YouTube asked its IP for a bot check 1 time(s) in a row - shot 2 goes to another lane\n"
        "[fetch] no download lane is left for YouTube in this run - the other shots use photos, library clips or cards\n"
        "[fetch] shot 2: library clip harbour1\n[fetch] shot 3: NOTHING FOUND -> will render as card\n"
        "[fetch] shot 4: photo 'boat harbour' -> a boat\n[fetch] shot 5: library clip harbour2\n"
        "[fetch] lanes: lane 1 did 1 shot, 4 without a lane (photos / library clips / cards)\n")
    ok(fetch.skipped_ids("lg8") == [] and fetch.legacy_skipped("lg8") == [2, 3, 4],
       f"no marks yet (fetched before them): the log's shots without a lane after 'no download lane is left' that are still "
       f"stand-ins ({fetch.legacy_skipped('lg8')}) - shot 5 has a real clip now")
    CHILD = {**os.environ, "PYTHONPATH": ROOT}
    cp = subprocess.run([sys.executable, "-m", "studio.fetch", "s8", "--retry-skipped"], capture_output=True, text=True, cwd=TMP,
                        env=CHILD, timeout=300)
    ok(cp.returncode == 0 and "nothing to retry: no shot of this video got a stand-in because YouTube was skipped" in cp.stdout,
       f"none marked: exit 0 + its line ({cp.returncode})")
    cp = subprocess.run([sys.executable, "-m", "studio.fetch", "s8", "3,4", "--retry-skipped"], capture_output=True, text=True, cwd=TMP,
                        env=CHILD, timeout=300)
    ok(cp.returncode != 0 and "usage: python -m studio.fetch" in cp.stderr + cp.stdout and "--retry-skipped" in cp.stderr + cp.stdout,
       "shot ids with --retry-skipped: the usage line")

    # ================================================================ 9. the summary + app.status
    print("9. the run's summary and app.status check")
    L = env(proxies=(1, 2), logins=(1, 2))
    cfg(need_login={L[1]["id"], L[2]["id"]}, dead={"spare1", "spare2"})
    plan("s9", 6, gap=50.0)
    PSET.clear()
    lines, _, e = run("s9", wait_min=0)
    n9 = len(fetch.skipped_ids("s9"))
    last = [l for l in lines if "got a photo / library clip / card only because YouTube was skipped" in l]
    ok(e is None and n9 and last and last[-1] == [l for l in lines if l.startswith("[fetch]")][-1]
       and f"{n9} shot(s)" in last[-1] and "--retry-skipped --detach" in last[-1]
       and re.search(r"lanes (1 and 2|2 and 1) stopped at a robot check - their saved YouTube logins look stale", last[-1])
       and "BEFORE the line check" in last[-1], f"_finish's last line: {last[-1][:200] if last else None}")
    ok(any(p[0] == "s9" and p[1] == 100 and f"{n9} without YouTube (no download lane left)" in p[2] for p in PSET), "the bar says it")
    j9 = journal("s9")
    ok(j9.get("skipped_yt") == n9 and {o["n"] for o in j9.get("lanes_out", [])} == {1, 2}
       and all(o["why"] == "stale" for o in j9["lanes_out"]), f"fetch_run.json: skipped_yt {j9.get('skipped_yt')}, lanes_out "
                                                           f"{j9.get('lanes_out')}")
    AS._procs = lambda slug: None                                  # (this PC's process list is not what is tested here)
    ck = AS.check("s9")
    fl = next((l for l in ck if l.startswith("FOOTAGE: done")), "")
    ok(f"{n9} shot(s) got a stand-in because YouTube was skipped" in fl and "stale logins" in fl, f"check: {fl[:150]}")
    ok(ck[-1].startswith("VERDICT: the footage step is done, but") and "--retry-skipped --detach" in ck[-1], f"{ck[-1][:150]}")
    jw = dict(j9)
    jw.update(pid=os.getpid(), beat=round(time.time()), how=None, ended=None,
              login_wait={"since": "14:05", "lanes": "Proxy 1 or 2", "until": "14:25"},
              login_check=[{"n": 1, "line": 1, "state": "ok"}, {"n": 2, "line": 2, "state": "stale"}])
    jw.pop("how"); jw.pop("ended")
    json.dump(jw, open(os.path.join(TMP, "projects", "s9", "fetch_run.json"), "w"))
    ck = AS.check("s9")
    ok(any(l.startswith("FOOTAGE: WAITING FOR A FRESH PROXY LOGIN since 14:05") and "until 14:25" in l for l in ck)
       and ck[-1].startswith("VERDICT: not stuck - the footage step waits for a fresh YouTube login on Proxy 1 or 2 until 14:25"),
       f"while it waits: the WAITING line + VERDICT ({ck[-1][:120]})")
    ok(any(l.startswith("LANES:") and "lane 2 (Proxy 2) login STALE" in l for l in ck), "...and the LANES line")

    # ================================================================ 10. the lane test
    print("10. the lane test (Test / Test all)")
    L = env()
    cfg(dead={"spare2"})
    ck2 = L[2]["cookies"]
    okv, verdict, _ = netproxy._test_one("", None, lambda s: None, ck2)
    ok(not okv and "its own YouTube login no longer works" in verdict and "robots.txt" in verdict,
       f"a dead login: PROBLEM although the video answered: {verdict[:120]}")
    row = next(r for r in netproxy.proxy_rows() if r["n"] == 2)
    ok(row.get("login_state") and row["login_state"]["state"] == "stale", f"recorded: Proxy 2's box says so ({row.get('login_state')})")
    from studio import preflight as PF, autopilot as AP
    pl = PF.proxy_login_lines()
    ok(len(pl) == 1 and pl[0].startswith("PROXY LOGIN: Proxy 2's YouTube login stopped working") and "robots.txt" in pl[0],
       f"preflight (no network): {pl[:1]}")
    nt = next((x for x in AP.notices() if x["id"] == "notice-proxy-login-stale-2026-11-12"), None)
    ok(nt and nt.get("proxies") == [2] and nt.get("why") == "stale" and "robots.txt" in nt["text"],
       f"the bell names Proxy 2 ({nt and nt.get('proxies')}) with the safe steps")
    nf = os.path.join(TMP, "fresh_login.txt")
    cookie_file(nf, "fresh2b")
    netproxy.attach_cookies(2, nf)
    row = next(r for r in netproxy.proxy_rows() if r["n"] == 2)
    ok(row.get("login_state") is None and netproxy.login_verdict(netproxy.lanes()[1]) is None, "a new login dropped on its box: forgotten")
    cfg()
    okv, verdict, _ = netproxy._test_one("", None, lambda s: None, netproxy.lanes()[1]["cookies"])
    ok(okv and netproxy.login_verdict(netproxy.lanes()[1])["state"] == "ok", "a passing test records ok (a long fetch right after "
                                                                              "needs no check of its own)")

    # ================================================================ 11. no secrets
    print("11. no proxy password, no cookie value anywhere")
    files = (glob.glob(os.path.join(TMP, "projects", "*", "sources.json")) + glob.glob(os.path.join(TMP, "projects", "*", "fetch_run.json"))
             + [os.path.join(LANES, netproxy.LOGINS_NAME)])
    text = "\n".join(ALL_OUT) + "".join(open(f, encoding="utf-8").read() for f in files if os.path.exists(f))
    ok(PW not in text and HOME_SID not in text and LI not in text and "fakeSAPISID" not in text and "fakeSIDspare" not in text,
       f"not in any run's console nor in {len(files)} files")
finally:
    os.chdir(ROOT)
    shutil.rmtree(TMP, ignore_errors=True)
print(f"ALL OK ({N[0]} checks)")
