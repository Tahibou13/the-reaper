"""My feeds on a dead download proxy lane (handoffs/2026-11-22-channel-workflow-test.md item 2 - the owner's channel-workflow test,
2026-11-22: a new niche feed got lane index 2 on a PC where 1 of 5 lanes worked - 2 proxy plans answered 401 - and every watch page
of its refresh said "Max retries exceeded" -> "0 videos" and no word why; the section moved on only after a YouTube bot check).

    python tools/feed_lanes_selftest.py         -> "ALL OK (N checks)" or every failed check

No YouTube, no internet: a refusing lane is a fake proxy on 127.0.0.1 that answers its CONNECT with 407 / 401 (or closes it
without an answer, never answers it, or a closed port: the real requests / urllib3 error comes back), a lane that works and the
home connection are stubbed watch pages (requests.Session.get), the seed channel is stubbed, and .env / .lanes / blocked.json /
library/nichefeed are temp files.
 1 two lanes, the section's own one refusing (407): the refresh still fills - every page after the failure through the other
   lane, the refusing one asked once, the home connection never
 2 the reason line: which lane failed and why in netproxy's own words (407 and 401: its refused-login words; a connect timeout; a
   closed port), the lane it goes on through, `list` - and never the proxy password, anywhere
 3 web_only (YTA_WEB_VIA_PROXY=1): both lanes refusing -> no home connection, an error with each lane's reason instead of
   "0 videos" (the page's run error, the CLI), the old feed and the section's refresh time kept; without it: the home connection
 4 add: a new section gets a lane whose last `netproxy test` passed (the least used one); none passed: an untested one; no test
   known: the old spread (len(sections))
 5 the rest: a bot check through the next lane keeps its handling (that lane rests alone, no home connection), no proxy saved =
   as before, a lane known down is never asked, a failed refresh can run again, What's new
 (2026-11-23 review of the first version)
 6 a connection that breaks off (a reset, "Connection aborted."): the same request once more on the same lane - a working lane
   that resets once: no lane switch, no down mark, no page lost; twice: netproxy's own CONNECT handshake decides - a dead proxy
   that closes its CONNECT without an answer is down (its words, the PC's other jobs skip it), a working one is not set aside;
   a proxy that never answers its CONNECT fails after CONNECT_S (each request: timeout=(CONNECT_S, READ_S)); the home
   connection that breaks off once goes on
 7 the way dies in the middle of a refresh: the feed keeps what it read, the page's run state says why, the section keeps its
   old refresh time (stale() lists it), the automatic refreshes leave it ERR_RETRY_S like a failed read (nichefeed.resting) and
   the page's Refresh runs it again at once
 8 a SOCKS5 lane whose local relay cannot start: one more failed lane with its words - never a request through the home
   connection under its name (web_only: NoLane), and the section's own lane's relay failing at the start: the next lane"""
import contextlib, hashlib, io, json, os, re, shutil, socket, sys, tempfile, threading, time, traceback
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_MAX_LANES", "YTA_LANES_COOKIES", "YTA_WEB_VIA_PROXY",
          "http_proxy", "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
TMP = tempfile.mkdtemp(prefix="feed_lanes_selftest_")
N, BAD = [0], []
PW = "fakeFeedLanePassW0rd"                                     # a fake proxy password: never in a line, a file or an error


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
    except BaseException as e:                                  # noqa: BLE001 - (a missing name on main is a failure too)
        N[0] += 1
        BAD.append(f"{title}: {type(e).__name__}: {str(e)[:160]}")
        print(f"  FAIL {title}: {type(e).__name__}: {str(e)[:300]}", flush=True)
        if os.environ.get("YTA_SELFTEST_TRACE"):
            traceback.print_exc()


import requests, urllib3                                        # noqa: E402
from studio import netproxy, nichefinder as NF, nichefeed as NFD   # noqa: E402

netproxy.ENV_FILE = os.path.join(TMP, ".env")
netproxy.LANE_DIR = os.path.join(TMP, ".lanes")
netproxy.HANDOVER_S = 0
os.makedirs(netproxy.LANE_DIR)
netproxy.home_cookies = lambda: []                              # the member's real cookies.txt never counts here
NF.CACHE = os.path.join(TMP, "cache")                           # (no cached channel of this PC: _df / _chan_median)
NF.BLOCK_FILE = os.path.join(NF.CACHE, "blocked.json")
NF._wait = lambda: None                                         # (the 4 s gap between two reads: not what is tested)
LOG, NFLOG = [], []
NF._log = lambda msg, cb=None: NFLOG.append(str(msg))


class _NoLock:                                                  # (the PC-wide YouTube lock: not what is tested)
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def touch(self):
        pass


NF._lock = _NoLock
NFD.D = os.path.join(TMP, "nichefeed")
NFD.FEEDS, NFD.SAVED = os.path.join(NFD.D, "feeds.json"), os.path.join(NFD.D, "saved.json")
os.makedirs(NFD.D)
NOW = time.time()
CID, CID2 = "UC" + "o" * 22, "UC" + "r" * 22
CHAN = {"id": CID, "name": "Ocean Crossings", "subs": 2190, "related": [CID2], "shorts": [],
        "videos": [{"id": f"seedvid{k:04d}", "title": f"Crossing the Atlantic by yacht part {k}", "views": 1000 * (k + 1),
                    "ts": NOW - k * 86400, "dur": 900} for k in range(8)]}


def _chan(ref, fresh=False, deep=False, cb=None):
    c = json.loads(json.dumps(CHAN))
    if ref != CID:                                              # (add: each link its own channel)
        c["id"] = "UC" + hashlib.md5(str(ref).encode()).hexdigest()[:22]
    return c


NF.fetch_channel = _chan
NF.resolve = lambda ref, cb=None: _chan(ref)["id"]


# ------------------------------------------------------------------ the fake proxies (127.0.0.1 only) and the stubbed pages
def fake_proxy(status):
    """a 'proxy' on 127.0.0.1 that answers every CONNECT with `status` (never a tunnel, never the internet; "200 ..." = netproxy's
    handshake passes, nothing is relayed); None = it closes the connection without an answer; "hang" = it never answers
    -> (port, first lines)"""
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(16)
    seen = []

    def one(c):
        try:
            c.settimeout(120 if status == "hang" else 30)       # (silent longer than any page timeout)
            seen.append(c.recv(4096).split(b"\r\n", 1)[0].decode("latin-1"))
            if status == "hang":
                while c.recv(4096):                             # (until the client gives up and closes)
                    pass
            elif status:
                c.sendall(f"HTTP/1.1 {status}\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".encode())
        except OSError:
            pass
        finally:
            c.close()

    def loop():
        while True:
            try:
                c, _ = srv.accept()
            except OSError:
                return
            threading.Thread(target=one, args=(c,), daemon=True).start()
    threading.Thread(target=loop, daemon=True).start()
    return srv.getsockname()[1], seen


def closed_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()                                                   # (nothing listens there: connection refused)
    return p


P407, SEEN407 = fake_proxy("407 Proxy Authentication Required")
P401, SEEN401 = fake_proxy("401 Unauthorized")
PCLOSE, SEENCLOSE = fake_proxy(None)                            # takes the connection, closes its CONNECT without an answer
PHANG, SEENHANG = fake_proxy("hang")                            # takes the connection, never answers its CONNECT
P200, SEEN200 = fake_proxy("200 Connection established")        # opens every tunnel (netproxy's handshake passes)
PDEAD, PDEAD5, PNORELAY = closed_port(), closed_port(), closed_port()
URL = {"refuse407": f"http://user1:{PW}@127.0.0.1:{P407}", "refuse401": f"http://user2:{PW}@127.0.0.1:{P401}",
       "refused": f"http://user3:{PW}@127.0.0.1:{PDEAD}", "socks_dead": f"socks5h://user8:{PW}@127.0.0.1:{PDEAD5}",
       "works": f"http://user4:{PW}@127.0.0.1:9", "works2": f"http://user5:{PW}@127.0.0.1:19", "works3": f"http://user6:{PW}@127.0.0.1:29",
       "timeout": f"http://user7:{PW}@127.0.0.1:39", "closer": f"http://user10:{PW}@127.0.0.1:{PCLOSE}",
       "hung": f"http://user11:{PW}@127.0.0.1:{PHANG}", "tunnel200": f"http://user12:{PW}@127.0.0.1:{P200}",
       "socks_norelay": f"socks5h://user9:{PW}@127.0.0.1:{PNORELAY}"}
REAL = ("refuse407", "refuse401", "refused", "socks_dead", "closer", "hung")   # their errors come from the real requests /
#                                                                 urllib3 (a SOCKS5 one through netproxy's own local relay, which
#                                                                 dials 127.0.0.1 - socks5h: the proxy looks names up, so the relay
#                                                                 asks no DNS); "tunnel200": its pages are stubbed, netproxy's
#                                                                 own handshake reaches the fake proxy for real
TIMEOUT = requests.exceptions.ProxyError(urllib3.exceptions.MaxRetryError(None, "/watch?v=seedvid0007", urllib3.exceptions.ProxyError(
    "Unable to connect to proxy", urllib3.exceptions.ConnectTimeoutError(None, "Connection to 127.0.0.1 timed out. (connect timeout=15)"))))
RESET = lambda: requests.exceptions.ConnectionError(urllib3.exceptions.ProtocolError(   # noqa: E731 - requests' words for a working
    "Connection aborted.", ConnectionResetError(10054, "An existing connection was forcibly closed by the remote host")))  # lane's reset
PX407 = lambda: requests.exceptions.ProxyError(urllib3.exceptions.MaxRetryError(None, "/watch", urllib3.exceptions.ProxyError(  # noqa: E731
    "Unable to connect to proxy", OSError("Tunnel connection failed: 407 Proxy Authentication Required"))))
ROUTE, CALLS, BOT, ONCE, DIE, NCALL, TOUTS = {}, [], set(), {}, {}, Counter(), []
REAL_GET = requests.Session.get


class Resp:
    def __init__(self, code, text, url):
        self.status_code, self.text, self.url = code, text, url
        self.reason = "OK" if code == 200 else "Too Many Requests"

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} Client Error")


def page(url):
    m = re.search(r"[?&]v=([\w-]{11})", url)
    if not m:
        return "<html>the home page</html>"
    v = m.group(1)
    h = hashlib.md5(v.encode()).hexdigest()[:5]                 # (each watched video its own recommendations)
    recs = [{"compactVideoRenderer": {
        "videoId": f"{h}R{k:05d}", "title": {"simpleText": f"Yacht ocean crossing in a storm {v} {k}"},
        "longBylineText": {"runs": [{"text": "Rival Sailors", "navigationEndpoint": {"browseEndpoint": {"browseId": CID2}}}]},
        "viewCountText": {"simpleText": f"{(k + 1) * 12345:,} views"}, "publishedTimeText": {"simpleText": f"{k + 2} days ago"},
        "lengthText": {"simpleText": "14:05"}}} for k in range(5)]
    data = {"contents": {"twoColumnWatchNextResults": {"secondaryResults": {"secondaryResults": {"results": recs}}}}}
    return f"<html><script>var ytInitialData = {json.dumps(data)};</script></html>"


def fake_get(self, url, **kw):
    p = ((kw.get("proxies") or {}).get("https") or (self.proxies or {}).get("https") or "")
    route = ROUTE.get(p, "home" if not p else "?")
    CALLS.append(route)
    TOUTS.append(kw.get("timeout"))
    NCALL[route] += 1
    if route in REAL:                                           # the refusing fake proxy on 127.0.0.1: the real error
        return REAL_GET(self, url, **kw)
    if ONCE.get(route):                                         # (its next calls fail with these errors, one each)
        raise ONCE[route].pop(0)
    if route in DIE and NCALL[route] > DIE[route][0]:           # (it works for that many calls, then fails for good)
        raise DIE[route][1]()
    if route == "timeout":
        raise TIMEOUT
    if route in BOT:
        return Resp(429, "", url)
    return Resp(200, page(url), url)


requests.Session.get = fake_get


def env(names, web=False, direct=False):
    """the saved proxies (lane n = names[n-1]), every handshake 'works' in netproxy's memory, blocked.json, the watch cache, the
    feeds and the run states gone -> {n: lane}"""
    lines = (["YTA_LANES_DIRECT=1"] if direct else []) + [f"YTA_PROXIES={URL[x]}" for x in names] + (["YTA_WEB_VIA_PROXY=1"] if web else [])
    with open(netproxy.ENV_FILE, "w") as f:
        f.write("\n".join(lines) + "\n")
    netproxy._STATE.clear()
    ROUTE.clear()
    for l, x in zip([l for l in netproxy.lanes(every=True) if l["proxy"]], names):
        netproxy._STATE[l["proxy"]] = ("", time.time())        # "works": nothing dials them
        ROUTE[netproxy.as_http(l["proxy"])] = x
    with contextlib.suppress(OSError):
        os.remove(NF.BLOCK_FILE)
    shutil.rmtree(os.path.join(NFD.D, "watch"), ignore_errors=True)
    for x in os.listdir(NFD.D):
        if x.endswith(".json") or x.endswith(".txt"):
            os.remove(os.path.join(NFD.D, x))
    NFD._RUN.clear()
    BOT.clear(); ONCE.clear(); DIE.clear(); NCALL.clear(); TOUTS.clear(); CALLS.clear(); LOG.clear(); NFLOG.clear()
    return {l["n"]: l for l in netproxy.lanes()}


def put_section(lane=0, refreshed=0, sid="sec1"):
    sec = {"id": sid, "name": "Ocean Crossings", "seed": "https://www.youtube.com/@oceancrossings", "cid": CID, "channel": "Ocean Crossings",
           "subs": 2190, "kind": "both", "words": ["yacht", "ocean", "crossing", "atlantic"], "leads": [], "channels": [CID, CID2],
           "lane": lane, "created": NOW - 86400, "refreshed": refreshed, "hidden": [], "hidden_ch": []}
    NFD._w(NFD.FEEDS, [x for x in NFD.sections() if x["id"] != sid] + [sec])
    return sec


def run(sid="sec1"):
    """refresh(sid) -> (its feed | None, the error it raised | None)"""
    try:
        return NFD.refresh(sid, force=True, cb=LOG.append), None
    except Exception as e:                                      # noqa: BLE001
        return None, e


def cli(*a):
    """python -m studio.nichefeed <a> -> (its printed text, its exit code)"""
    out, code = io.StringIO(), 0
    with contextlib.redirect_stdout(out):
        try:
            NFD.main(list(a))
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
    return out.getvalue(), code


def everything():
    """every text a refresh leaves: its lines, the Niche Finder's log, the feed files, the run states"""
    files = ""
    for x in os.listdir(NFD.D):
        if x.endswith(".json"):
            files += open(os.path.join(NFD.D, x), encoding="utf-8").read()
    return "\n".join(LOG + NFLOG) + files + json.dumps(NFD._RUN)


# ------------------------------------------------------------------ 1
with section("1. two lanes, the section's own one refusing (407): the refresh still fills"):
    L = env(["refuse407", "works"])
    put_section(lane=0)
    out, err = run()
    ok(err is None and out and len(out["items"]) >= 10, f"the feed fills: {len(out['items']) if out else None} videos ({err})")
    ok(CALLS[:1] == ["refuse407"] and CALLS.count("refuse407") == 1 and set(CALLS[1:]) == {"works"},
       f"the refusing lane is asked once, every page after it goes through the other lane ({CALLS})")
    ok("home" not in CALLS, "the home connection is never used while a proxy lane works")
    ok(len(SEEN407) == 1 and SEEN407[0].startswith("CONNECT www.youtube.com:443"),
       f"the refusing proxy really answered one CONNECT with 407 ({SEEN407})")
    ok(len(NFD.feed("sec1")["items"]) == len(out["items"]) and NFD.section("sec1")["refreshed"] > NOW,
       "the feed is saved and the section counts as refreshed")
    ok(netproxy._ldown(L[1]) and not netproxy._ldown(L[2]),
       "lane 1 now counts as down in netproxy's memory (this process's other jobs skip it 10 min), lane 2 does not")
    ok(not any("[warn]" in x for x in LOG), "no page is skipped with a warning: the failure moved the refresh, it lost nothing")
    ok(NFD.section("sec1")["lane"] == 0, "the section keeps its own lane (the next refresh tries it first)")

# ------------------------------------------------------------------ 2
with section("2. the reason line: which lane failed and why, in netproxy's own words - never the password"):
    line = next((x for x in LOG if "is not working" in x), "")
    ok(line.startswith("[feed] Ocean Crossings: lane 1 (Proxy 1) is not working: " + netproxy.BAD_LOGIN)
       and line.endswith("this refresh goes on through lane 2 (Proxy 2)"), f"407: {line}")
    ok("through lane 2 (Proxy 2) (lane 1 (Proxy 1) is not working: the proxy refused the login" in LOG[-1],
       f"the last line says the way it took and why: {LOG[-1][-170:]}")
    rt = (out or {}).get("route") or {}
    ok(rt.get("via") == "lane 2 (Proxy 2)" and [f["lane"] for f in rt.get("failed") or []] == ["lane 1 (Proxy 1)"]
       and rt["failed"][0]["why"] == netproxy.BAD_LOGIN, f"the feed keeps it: {rt}")
    txt, _ = cli("list")
    ok("last refresh: lane 1 (Proxy 1) was not working: " + netproxy.BAD_LOGIN in txt and "read through lane 2 (Proxy 2)" in txt,
       f"`list` says it: {txt.strip()[-200:]}")
    ok(PW not in everything() and PW not in txt, "the proxy password is in no line, no file, no run state")
    # the other ways a proxy fails to connect: 401 (a proxy plan's refused login: the same plain words as a 407 - it read "the
    # proxy did not work: ProxyError: ..."), a connect timeout, a closed port (Max retries exceeded)
    for name, words in (("refuse401", netproxy.BAD_LOGIN), ("timeout", "can't reach the proxy - it did not answer"),
                        ("refused", "can't reach the proxy - check the host and the port"),
                        ("socks_dead", "can't reach the proxy - check the host and the port")):
        L = env([name, "works"])
        put_section(lane=0)
        out, err = run()
        line = next((x for x in LOG if "is not working" in x), "")
        ok(err is None and out and len(out["items"]) >= 10 and CALLS.count(name) == 1 and "home" not in CALLS
           and words in line and "lane 1 (Proxy 1) is not working" in line and line.endswith("goes on through lane 2 (Proxy 2)")
           and PW not in everything(), f"{name}: the feed fills through lane 2 ({CALLS}) and says why: {line[:220]}")
    real401 = None
    try:
        REAL_GET(requests.Session(), "https://www.youtube.com/watch?v=seedvid0007", timeout=(5, 10),
                 proxies={"https": URL["refuse401"], "http": URL["refuse401"]})
    except Exception as e:                                      # noqa: BLE001
        real401 = e
    t = NFD._err_text(real401)
    ok(isinstance(real401, requests.exceptions.ProxyError) and "max retries exceeded" in str(real401).lower()
       and t == "ProxyError: Unable to connect to proxy: Tunnel connection failed: 401 Unauthorized"
       and NFD._fail_kind(real401, L[1]) == "lane" and netproxy._why(t, URL["refuse401"]) == netproxy.BAD_LOGIN
       and netproxy._why(t, f"http://user2@127.0.0.1:{P401}") == netproxy.NO_PW,
       f"requests' long error (\"Max retries exceeded ...\", its 401 near the end) in a few words that keep the 401 - netproxy "
       f"says it as a refused login (no password saved: the missing password): {t}")
    slow = "HTTPSConnectionPool(host='www.youtube.com', port=443): Read timed out. (read timeout=%s)"
    ok(NFD._fail_kind(requests.exceptions.ReadTimeout(slow % NFD.READ_S), L[1]) == ""
       and NFD._fail_kind(requests.HTTPError("403 Client Error"), L[1]) == "" and NFD._fail_kind(NF.YtBlocked("not a bot"), L[1]) == ""
       and NFD._fail_kind(requests.exceptions.SSLError("Max retries exceeded (Caused by SSLError(CERTIFICATE_VERIFY_FAILED))"), L[1]) == "",
       "a slow page, YouTube's own error page, a bot check and this PC's certificate trouble are no lane failure (as before)")
    ok(NFD._fail_kind(requests.exceptions.ReadTimeout(slow % NFD.CONNECT_S), L[1]) == "lane"
       and NFD._fail_kind(requests.exceptions.ReadTimeout(slow % NFD.CONNECT_S), None) == ""
       and NFD._fail_kind(RESET(), L[1]) == "broke" and NFD._fail_kind(RESET(), None) == "broke"
       and NFD._fail_kind(TIMEOUT, L[1]) == "lane",
       "no CONNECT answer in CONNECT_S s through a proxy lane = a lane that cannot connect (at home: a slow page, as before); a "
       "connection that broke off = 'broke' (sent once more first); a proxy that cannot be reached = 'lane'")

# ------------------------------------------------------------------ 3
with section("3. web_only: both lanes refusing -> never the home connection, an error with each lane's reason"):
    L = env(["refuse407", "refuse401"], web=True)
    OLD_T = NOW - 30 * 3600
    put_section(lane=0, refreshed=OLD_T)
    old = {"items": [{"id": f"oldvid{k:05d}", "title": "an old yacht video", "score": 1.0, "first_seen": NOW} for k in range(3)],
           "refreshed": OLD_T}
    NFD._w(os.path.join(NFD.D, "feed_sec1.json"), old)
    out, err = run()
    e = str(err)
    ok(isinstance(err, NFD.NoLane), f"the refresh stops with every lane's reason ({type(err).__name__}: {e[:160]})")
    ok(CALLS == ["refuse407", "refuse401"], f"each lane is asked once, then not one request more ({CALLS})")
    ok("home" not in CALLS, "web_only: the home connection is never used")
    ok(e.startswith("no download lane could reach YouTube for this feed - lane 1 (Proxy 1): " + netproxy.BAD_LOGIN)
       and "lane 2 (Proxy 2): " + netproxy.BAD_LOGIN in e and "your own internet is never used" in e
       and "ProxyError" not in e and netproxy.FIX in e, f"its text (the 401 in plain words too): {e[:400]}")
    ok(NFD._RUN.get("sec1", {}).get("error") == e and "pct" not in NFD._RUN["sec1"],
       "the page's run state holds that error - no progress bar left running")
    ok(NFD.feed("sec1")["items"] == old["items"] and NFD.section("sec1")["refreshed"] == OLD_T,
       "the old feed and the section's refresh time are kept (never '0 videos'; the next refresh tries again)")
    line = next((x for x in LOG if "lane 2 (Proxy 2) is not working" in x), "")
    ok("your own internet is never used for it" in line, f"the line says so: {line[-200:]}")
    CALLS.clear()
    txt, code = cli("refresh", "sec1", "--force")
    ok(code == 1 and "[feed] Ocean Crossings: no download lane could reach YouTube for this feed" in txt and CALLS == [],
       f"the console: exit 1 and the reasons; both lanes known down now - not one request ({CALLS}): {txt.strip()[:160]}")
    ok(PW not in everything() and PW not in txt and PW not in e, "no password in the error, the lines or the files")
    L = env(["refuse407"], web=True, direct=True)               # the home internet is a lane too (direct on): still never
    put_section(lane=0, refreshed=OLD_T)
    out, err = run()
    ok(isinstance(err, NFD.NoLane) and CALLS == ["refuse407"] and "lane 2 (Proxy 1): " + netproxy.BAD_LOGIN in str(err),
       f"web_only with the home internet as a lane (direct on): never the home connection either ({CALLS}, {str(err)[:120]})")
    L = env(["refuse407", "refuse401"])
    put_section(lane=0, refreshed=OLD_T)
    out, err = run()
    ok(err is None and out and len(out["items"]) >= 10 and CALLS[:2] == ["refuse407", "refuse401"] and set(CALLS[2:]) == {"home"},
       f"without web_only: both lanes, then the home connection - and the feed fills ({CALLS})")
    line = next((x for x in LOG if "lane 2 (Proxy 2) is not working" in x), "")
    ok(line.endswith("this refresh goes on through your own internet (no other proxy lane works)")
       and (out or {}).get("route", {}).get("via") == "your own internet", f"...said: {line[-120:]}")

# ------------------------------------------------------------------ 4
with section("4. add: a new section gets a lane whose last `netproxy test` passed"):
    L = env(["works", "works2", "works3"])
    rows = lambda *oks: [{"key": L[i + 1]["id"], "ok": v, "verdict": "works" if v else "the proxy refused the login"}
                         for i, v in enumerate(oks) if v is not None]
    netproxy._tests_note(rows(False, True, False))
    s1 = NFD.add("https://www.youtube.com/@oceanone")
    ok(s1["lane"] == 1, f"lanes 1 and 3 failed their last test, lane 2 passed: the new section reads through lane 2 (index {s1['lane']})")
    netproxy._tests_note(rows(False, True, True))
    s2 = NFD.add("https://www.youtube.com/@oceantwo")
    ok(s2["lane"] == 2, f"lanes 2 and 3 passed, lane 2 has a section already: lane 3 (index {s2['lane']})")
    for x in NFD.sections():
        NFD.remove(x["id"])
    os.remove(os.path.join(netproxy.LANE_DIR, netproxy.TESTS_NAME))
    netproxy._tests_note(rows(False, None, False))
    s3 = NFD.add("https://www.youtube.com/@oceanthree")
    ok(s3["lane"] == 1, f"no lane passed: one never tested (lane 2) before one that failed (index {s3['lane']})")
    os.remove(os.path.join(netproxy.LANE_DIR, netproxy.TESTS_NAME))
    s4 = NFD.add("https://www.youtube.com/@oceanfour")
    ok(s4["lane"] == 1, f"no test known: the old spread - len(sections) = 1 (index {s4['lane']})")
    env([])
    s5 = NFD.add("https://www.youtube.com/@oceanfive")
    ok(s5["lane"] == 0, f"no proxy saved: as before (index {s5['lane']})")

# ------------------------------------------------------------------ 5
with section("5. a bot check keeps its handling; no proxy = as before; a lane known down is never asked; a run again; What's new"):
    L = env(["refuse407", "works"])
    BOT.add("works")
    put_section(lane=0)
    out, err = run()
    b = json.load(open(NF.BLOCK_FILE, encoding="utf-8")) if os.path.exists(NF.BLOCK_FILE) else {}
    ok(isinstance(err, NF.YtBlocked) and getattr(err, "lane", None) == 2 and CALLS == ["refuse407", "works"],
       f"lane 2 meets a bot check: the refresh stops at once, as before ({type(err).__name__}, {CALLS})")
    ok(sorted(v.get("n") for v in (b.get("lanes") or {}).values()) == [2] and not b.get("at") and "home" not in CALLS,
       f"only lane 2 rests (an anonymous viewer: kin=False), no PC-wide pause, no home connection ({b})")
    ok("error" in NFD._RUN.get("sec1", {}), "the page's run state holds the bot check's words")
    L = env([])
    ONCE["home"] = [requests.exceptions.ConnectionError("Max retries exceeded with url: /watch (Caused by NameResolutionError)")]
    put_section(lane=0)
    out, err = run()
    ok(err is None and out and len(out["items"]) >= 10 and set(CALLS) == {"home"} and any("[warn] watch" in x for x in LOG),
       f"no proxy saved: the home internet as before - a failed page is skipped with its warning, the rest fills ({CALLS})")
    L = env(["works", "works2"])
    netproxy._STATE[L[1]["proxy"]] = (netproxy.BAD_LOGIN, time.time())   # another job found lane 1 dead 1 minute ago
    put_section(lane=0)
    out, err = run()
    line = next((x for x in LOG if "is not working" in x), "")
    ok(err is None and out and "works" not in CALLS and set(CALLS) == {"works2"}
       and line.endswith(f"lane 1 (Proxy 1) is not working: {netproxy.BAD_LOGIN} - this refresh goes on through lane 2 (Proxy 2)"),
       f"a lane known down is never asked - its remembered words are said ({CALLS}): {line[-160:]}")
    L = env(["works"])
    put_section(lane=0, refreshed=NOW - 30 * 3600)
    NFD._RUN["sec1"] = {"error": "no download lane could reach YouTube for this feed - ...", "at": time.time() - NFD.ERR_RETRY_S - 1}
    todo = NFD.refresh_bg(["sec1"])
    t0 = time.time()
    while "pct" in (NFD._RUN.get("sec1") or {}) and time.time() - t0 < 60:
        time.sleep(0.2)
    ok(todo == ["sec1"] and "sec1" not in NFD._RUN and len(NFD.feed("sec1")["items"]) >= 10,
       f"a section whose last refresh failed runs again from the page once it rested {NFD.ERR_RETRY_S // 60} min (the member's "
       f"Refresh: at once) ({todo}, {NFD._RUN.get('sec1')})")
    s_, _ = NFD._session({"id": "selftest", "lane": 0})
    ok(getattr(s_, "yta_lane", {}).get("n") == 1 and s_.proxies.get("https") == netproxy.as_http(L[1]["proxy"]),
       "a section's session still reads through its own lane")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [x.get("id") for x in wn]
    is_fix = lambda x: str(x.get("title", "")).startswith(("Fix:", "Fixes:"))   # noqa: E731
    e_ = next((x for x in wn if x.get("id") == "2026-11-23-feed-dead-lane"), {})
    fix = next((j for j, x in enumerate(wn) if is_fix(x)), -1)
    i = ids.index(e_["id"]) if e_ else -1
    txt = json.dumps({k: v for k, v in e_.items() if k not in ("id", "date")}, ensure_ascii=False)   # (the member's words)
    ok(e_ and 0 <= fix <= i and all(is_fix(x) for x in wn[fix:i + 1]) and e_.get("date") == "2026-11-23" and e_.get("items")
       and e_.get("try") and ids[0] == "2026-11-16-v5"
       and re.search(r"0 videos", txt) and re.search(r"your own internet", txt) and re.search(r"Test", txt)
       and not any(x in txt for x in (".py", "studio.", "/api/", "--", "YTA_", "lane")) and len(set(ids)) == len(ids),
       f"What's new: a Fix: entry at the head of the Fix block (newer Fix entries may sit above it; V5 stays on top), plain words "
       f"({e_.get('id')} at {i}, the Fix block starts at {fix})")

# ------------------------------------------------------------------ 6
N0, PAGES0, clean = 0, 0, None
with section("6. a connection that breaks off: the same request once more; twice: netproxy's own handshake decides"):
    L = env(["works", "works2"])
    put_section(lane=0)
    clean, _ = run()
    N0, PAGES0 = len((clean or {}).get("items") or []), len(CALLS)       # a clean refresh: its videos, its requests
    ok(N0 >= 10 and PAGES0 >= 4 and set(TOUTS) == {(getattr(NFD, "CONNECT_S", 0), getattr(NFD, "READ_S", 0))} == {(15, 40)},
       f"a clean refresh: {N0} videos from {PAGES0} requests, each with timeout=(15, 40) - its connection (a proxy's CONNECT "
       f"answer too) / its page ({set(TOUTS)})")
    L = env(["works", "works2"])
    ONCE["works"] = [RESET()]                                   # the section's own (working) lane resets one request once
    put_section(lane=0)
    out, err = run()
    ok(err is None and out and len(out["items"]) == N0 and out["watched"] == clean["watched"] and CALLS == ["works"] * (PAGES0 + 1),
       f"a working lane whose connection resets once: that request once more on it - no lane switch, no page lost "
       f"({len((out or {}).get('items') or [])} of {N0} videos, {CALLS})")
    ok(out and not netproxy._ldown(L[1]) and not any("is not working" in x for x in LOG) and not any("[warn]" in x for x in LOG)
       and "route" not in out and "sec1" not in NFD._RUN,
       "...no down mark in netproxy's memory (the PC's other jobs keep it), no 'not working' line, no skipped page, no route note")
    L = env(["closer", "works"])                                # a dead proxy: takes the connection, closes its CONNECT unanswered
    put_section(lane=0)
    out, err = run()
    line = next((x for x in LOG if "is not working" in x), "")
    conn = [x for x in SEENCLOSE if x.startswith("CONNECT ")]
    ok(err is None and out and len(out["items"]) == N0 and CALLS[:2] == ["closer", "closer"] and set(CALLS[2:]) == {"works"},
       f"a proxy that closes its CONNECT without an answer: asked twice, then the refresh goes on through lane 2 and fills ({CALLS})")
    ok(netproxy._ldown(L[1]) and len(conn) == 3 and "before any YouTube call (opening its connection to YouTube)" in line
       and line.endswith("this refresh goes on through lane 2 (Proxy 2)") and PW not in everything(),
       f"...netproxy's own handshake (the 3rd CONNECT, no YouTube request) found it down: its words, and the PC's other jobs skip "
       f"it ({len(conn)} CONNECTs): {line[-230:]}")
    L = env(["tunnel200", "works"])                             # a working proxy (it opens every tunnel) whose connection breaks
    ONCE["tunnel200"] = [RESET(), RESET()]                      # off twice in a row
    put_section(lane=0)
    n200 = len(SEEN200)
    out, err = run()
    line = next((x for x in LOG if "is not working" in x), "")
    ok(err is None and out and len(out["items"]) == N0 and CALLS[:2] == ["tunnel200", "tunnel200"] and set(CALLS[2:]) == {"works"}
       and line.startswith("[feed] Ocean Crossings: lane 1 (Proxy 1) is not working: its connection broke off twice in a row "
                           "(Connection aborted.: An existing connection was forcibly closed by the remote host)")
       and line.endswith("this refresh goes on through lane 2 (Proxy 2)"),
       f"a working proxy whose connection breaks off twice in a row: this refresh moves on to lane 2 and fills ({CALLS}): {line[-200:]}")
    ok(not netproxy._ldown(L[1]) and len(SEEN200) == n200 + 1 and SEEN200[-1].startswith("CONNECT www.youtube.com:443"),
       "...netproxy's own handshake opened its tunnel (one CONNECT, no YouTube request): it is NOT set aside for the PC's other jobs")
    NFD.CONNECT_S, dt, tl = 1, 99.0, set()                      # (15 s for real: netproxy's own handshake waits as long)
    try:
        L = env(["hung", "works"])                              # takes the connection, never answers its CONNECT
        put_section(lane=0)
        t0 = time.time()
        out, err = run()
        dt, tl = time.time() - t0, set(TOUTS)
    finally:
        NFD.CONNECT_S = 15
    line = next((x for x in LOG if "is not working" in x), "")
    ok(err is None and out and len(out["items"]) == N0 and CALLS[:1] == ["hung"] and CALLS.count("hung") == 1
       and set(CALLS[1:]) == {"works"} and dt < 15 and tl == {(1, getattr(NFD, "READ_S", 0))},
       f"a proxy that never answers its CONNECT: after CONNECT_S (1 s here) the refresh goes on through lane 2 and fills - "
       f"{dt:.1f} s, {CALLS}")
    ok(netproxy._ldown(L[1]) and line.startswith("[feed] Ocean Crossings: lane 1 (Proxy 1) is not working: " + netproxy.SLOW_PROXY)
       and line.endswith("goes on through lane 2 (Proxy 2)") and len(SEENHANG) == 1,
       f"...said in netproxy's words and it counts as down (it was 40 s a page and every page lost, no reason): {line[-200:]}")
    L = env(["refuse407", "refuse401"])                         # both lanes refuse; the home connection breaks off once
    ONCE["home"] = [RESET()]
    put_section(lane=0)
    out, err = run()
    ok(err is None and out and len(out["items"]) == N0 and CALLS[:4] == ["refuse407", "refuse401", "home", "home"]
       and set(CALLS[2:]) == {"home"} and not any("your own internet is not working" in x for x in LOG),
       f"the home connection breaks off once: that request once more - the refresh goes on through it and fills ({CALLS})")

# ------------------------------------------------------------------ 7
with section("7. the way dies in the middle of a refresh: the feed keeps what it read, the page says why, the next one tries again"):
    L = env(["works", "refuse407"], web=True)
    DIE["works"] = (2, PX407)                                   # the section's own lane reads 2 pages, then refuses its login
    OLD_T = NOW - 30 * 3600
    put_section(lane=0, refreshed=OLD_T)
    out, err = run()
    note = (NFD._RUN.get("sec1") or {}).get("error") or ""
    n1 = len((out or {}).get("items") or [])
    ok(err is None and out and 0 < n1 < N0 and CALLS == ["works", "works", "works", "refuse407"],
       f"lane 1 dies after 2 pages, lane 2 refuses, web_only: what the 2 pages gave is kept ({n1} of {N0} videos, {CALLS})")
    ok(note.startswith("this refresh stopped early - 4 of the 6 niche videos could not be read: no download lane could reach "
                       "YouTube for this feed - lane 1 (Proxy 1): " + netproxy.BAD_LOGIN)
       and "lane 2 (Proxy 2): " + netproxy.BAD_LOGIN in note and note.endswith("the feed shows what it read; the next refresh tries again")
       and "pct" not in NFD._RUN["sec1"] and PW not in note,
       f"the page's run state says why over the feed it kept (it showed the thin feed and no word why): {note[:260]}")
    ok(NFD.section("sec1")["refreshed"] == OLD_T and "sec1" in NFD.stale() and len(NFD.feed("sec1")["items"]) == n1,
       "the feed keeps what it read; the section keeps its old refresh time (stale: the page refreshes it again by itself)")
    ok(bool(LOG) and "this refresh stopped early" in LOG[-1] and LOG[-1].endswith("the next refresh tries again"),
       f"the last line says it too: {(LOG or [''])[-1][-160:]}")
    ok(NFD.resting("sec1") and NFD.refresh_bg(["sec1"]) == [] and (NFD._RUN.get("sec1") or {}).get("error") == note,
       f"...the automatic refreshes (the page's daily one, Autopilot's bell: resting) leave it {NFD.ERR_RETRY_S // 60} min like a "
       "failed read - never read again on every page load; the member's Refresh runs it at once (below)")
    DIE.clear(); CALLS.clear()                                  # the proxy works again (fixed, or its 10 min are over)
    for l in L.values():
        netproxy._STATE[l["proxy"]] = ("", time.time())
    todo = NFD.refresh_bg(["sec1"], force=True)
    t0 = time.time()
    while "pct" in (NFD._RUN.get("sec1") or {}) and time.time() - t0 < 60:
        time.sleep(0.2)
    ok(todo == ["sec1"] and "sec1" not in NFD._RUN and len(NFD.feed("sec1")["items"]) >= N0 and NFD.section("sec1")["refreshed"] > NOW
       and set(CALLS) == {"works"},
       f"the page's Refresh runs it again (its run state held the note): through lane 1 the feed fills, the note is gone and the "
       f"refresh time moves ({todo}, {CALLS})")

# ------------------------------------------------------------------ 8
with section("8. a SOCKS5 lane whose local relay cannot start: one more failed lane - never the home connection under its name"):
    real_as_http, NORELAY = netproxy.as_http, set()

    def as_http_(p):
        if p in NORELAY:
            raise OSError(10048, "[WinError 10048] Only one usage of each socket address is normally permitted")
        return real_as_http(p)
    try:
        L = env(["refuse407", "socks_norelay"], web=True)
        netproxy.as_http = as_http_
        NORELAY.add(L[2]["proxy"])
        put_section(lane=0)
        out, err = run()
        e = str(err)
        line = next((x for x in LOG if "is not working" in x), "")
        ok(isinstance(err, NFD.NoLane) and CALLS == ["refuse407"]
           and "lane 2 (Proxy 2): this PC could not start its local SOCKS5 relay (OSError: [WinError 10048]" in e,
           f"lane 1 refuses, lane 2's relay cannot start, web_only: no request through the home connection (its proxy was cleared "
           f"first: the next request went out with none, under lane 2's name), NoLane with both reasons ({CALLS}): {e[:260]}")
        ok(line.startswith("[feed] Ocean Crossings: lane 1 (Proxy 1) is not working: " + netproxy.BAD_LOGIN
                           + "; lane 2 (Proxy 2) is not working: this PC could not start its local SOCKS5 relay")
           and not netproxy._ldown(L[2]), f"...one line says both; the relay's lane is not set down for the PC's other jobs: {line[-200:]}")
        NORELAY.clear()
        L = env(["socks_norelay", "works"])                     # the section's own lane: its relay fails when the session starts
        NORELAY.add(L[1]["proxy"])
        put_section(lane=0)
        out, err = run()
        line = next((x for x in LOG if "is not working" in x), "")
        ok(err is None and out and len(out["items"]) == N0 and set(CALLS) == {"works"}
           and line.startswith("[feed] Ocean Crossings: lane 1 (Proxy 1) is not working: this PC could not start its local SOCKS5 relay")
           and line.endswith("this refresh goes on through lane 2 (Proxy 2)") and PW not in everything(),
           f"the section's own lane's relay fails at the start: every page through lane 2, none through the home connection ({CALLS})")
    finally:
        netproxy.as_http = real_as_http

requests.Session.get = REAL_GET
shutil.rmtree(TMP, ignore_errors=True)
if BAD:
    print(f"FAILED {len(BAD)} of {N[0]} checks:", *BAD, sep="\n  ")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
