"""Selftest: a Commons photo search rides out a rate limit, and a circuit breaker skips Commons while it is down (studio/fetch.py
wiki_image + _wait_net, 2026-11-17 - from a member's fix, report 20261117-082526-a6e285). Fully offline: requests.get is faked
(never a real Commons / Wikimedia call - the one real connection is refused by this PC's own 127.0.0.1), the waits (time.sleep)
and the clock are stubbed: counted, never slept. 2026-11-17 (the review): C8's check through the real netproxy.web_guard fakes
requests' transport (HTTPAdapter.send) and C9's lane-proxy errors stub urllib3's socket call - neither opens a socket.

    .venv\\Scripts\\python.exe tools\\commons_retry_selftest.py      -> "ALL OK (N checks)" or every failed check

C1 an HTML error page (Commons answers one when it rate-limits: .json() fails), then JSON: asked again after 10 s, the photo
   found; the search sends WIKI_UA (a contact address: Wikimedia's User-Agent rule), never the bare "editWithClaude/1.0"
C2 3 timeouts: None after 3 tries and 10 s + 20 s of waits - one failed search does not switch Commons off
C3 a 429 / 503 with a Retry-After: that wait (seconds or an HTTP date), at most 20 s; without one (or another status, or no
   number / date in it): the member's 10 s, then 20 s; a 5xx is a failed try even with a JSON body
C4 the breaker: 2 failed searches in a row -> Commons skipped for 15 min with ONE [fetch] line (Openverse's words), the next
   search makes no request; 15 min later it is asked again (still down: that one failed search skips it again, not said again);
   a search that answers - even with no usable photo - resets the count
C5 the internet itself down - the name does not resolve, the connection is refused, no route, a connect timeout: no retry and no
   wait, Commons held WIKI_HOLD_S (2026-11-17, the review: no longer 15 min at once - C10); the shot still ends as fetch's NetDown
   (nothing recorded, the fetch waits for the internet) and the internet back (_wait_net) clears the breaker: Commons is asked
   again at once. YTA_WEB_VIA_PROXY with no proxy saved (no request goes out at all - netproxy.web_guard's own refusal, made for
   real): None at once, no wait, the breaker untouched
C6 several lanes at once (threads of one process): the switch-off is said once, and a search waiting between its tries stops
   when another lane's searches trip the breaker meanwhile (no request after it)
C7 What's new: ONE Fix entry in the Fix block's head run (V5 stays first), plain words, a member's fix - no name
2026-11-17, the review's findings (each failed on 705b7d2):
C8 YTA_WEB_VIA_PROXY: each lane reaches Commons through its own proxy, so the breaker is that lane's - one lane's bad proxy / rate
   limited IP never switches Commons off for the other lanes (said once, naming the lane); the setting off: one breaker, as before
C9 YTA_WEB_VIA_PROXY: the lane proxy's connection never came up - refused (in this Windows' language too), no route (Windows'
   English 10051 / 10065 words), its name unresolved, a connect timeout, its CONNECT refused (407, a SOCKS5 relay's 502) - is
   "down" by its type (urllib3's own ProxyError): no 10 s / 20 s retries, Commons held on that lane only
C10 a blip (ONE failed name lookup) in a shot that then finds its clip (no NetDown, so no _wait_net): Commons held WIKI_HOLD_S,
   then asked again - never 15 min without it; a 2nd connection failure in a row: switched off for 15 min, said once.
   2026-11-17 (the final check): ONE blip that fails 2 lanes' searches in flight together counts once - held too, never 15 min
C11 a Retry-After HTTP date with no zone (or -0000) is GMT, as HTTP dates are: never an OSError out of wiki_image (Windows raises
   one for a local time before 1970 / after 3000), the same wait as its GMT twin on every PC; a date the PC can't place: 10 s
C12 the 15-min window runs on the monotonic clock: the PC clock set back (or forward) 1 h meanwhile changes nothing
"""
import contextlib, email.utils, io, json, os, shutil, socket, sys, tempfile, threading, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
try:
    sys.stdout.reconfigure(errors="backslashreplace")
except Exception:                                           # noqa: BLE001
    pass
for k in ("YTA_PROXY", "YTA_PROXIES", "YTA_LANES_DIRECT", "YTA_WEB_VIA_PROXY", "http_proxy", "HTTP_PROXY", "https_proxy",
          "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(k, None)                                 # the member's own settings never leak into the dry run
os.environ["YTA_SOURCING_QUEUE"] = "0"
TMP = tempfile.mkdtemp(prefix="commons_retry_selftest_")
N = {"ok": 0, "bad": 0}


def ok(cond, what):
    N["ok" if cond else "bad"] += 1
    print(f"  {'ok' if cond else 'FAILED'}  {what}", flush=True)


import requests                                             # noqa: E402
from urllib3.exceptions import (ConnectTimeoutError, MaxRetryError, NameResolutionError, NewConnectionError,  # noqa: E402
                                ProxyError as U3ProxyError, ReadTimeoutError)
from studio import fetch as F, netproxy, progress          # noqa: E402

netproxy.ENV_FILE, netproxy.LANE_DIR, netproxy.ROOT = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes"), TMP
open(netproxy.ENV_FILE, "w", encoding="utf-8").write("\n")
os.makedirs(netproxy.LANE_DIR, exist_ok=True)
progress.ROOT = TMP

# ------------------------------------------------------------------ the stand-ins
API = "https://commons.wikimedia.org/w/api.php"
Q = "Abilene railroad depot"
DEST = os.path.join(TMP, "shot_7.jpg")
HTML = (b"<!DOCTYPE html><html lang=\"en\"><head><title>Wikimedia Error</title></head><body><h1>Error</h1><p>Too many requests"
        b" - please wait and try again.</p></body></html>")
JPEG = b"\xff\xd8\xff\xe0" + b"\0" * 4000
PAGES = {"batchcomplete": "", "query": {"pages": {"7": {"title": "File:Abilene railroad depot 2019.jpg", "imageinfo": [{
    "thumburl": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/Abilene_depot.jpg/2560px-Abilene_depot.jpg",
    "url": "https://upload.wikimedia.org/wikipedia/commons/a/ab/Abilene_depot.jpg", "width": 2560, "height": 1440,
    "descriptionurl": "https://commons.wikimedia.org/wiki/File:Abilene_depot.jpg",
    "extmetadata": {"ImageDescription": {"value": "The Abilene railroad depot"}, "LicenseShortName": {"value": "CC BY-SA 4.0"},
                    "Artist": {"value": "A. Photographer"}}}]}}}}


def answer(status=200, body=b"", ctype="application/json; charset=utf-8", **headers):
    """a real requests Response: its .json() fails on an HTML page exactly as Commons' error page makes it fail"""
    r = requests.models.Response()
    r.status_code, r._content, r.encoding, r.url = status, body, "utf-8", API
    r.headers = requests.structures.CaseInsensitiveDict({"Content-Type": ctype,
                                                         **{k.replace("_", "-"): v for k, v in headers.items()}})
    return r


def page(status=429, **headers):                            # Commons' HTML error page
    return answer(status, HTML, "text/html; charset=utf-8", **headers)


def found():                                                # a search that answers with a usable photo
    return answer(200, json.dumps(PAGES).encode())


def empty():                                                # a search that answers - nothing usable in it
    return answer(200, b'{"batchcomplete": ""}')


def dns():                                                  # as requests raises them (urllib3 2: NameResolutionError is a
    return requests.ConnectionError(MaxRetryError(None, "/w/api.php", NameResolutionError(   # NewConnectionError)
        "commons.wikimedia.org", None, socket.gaierror(11001, "getaddrinfo failed"))))


def no_route():
    return requests.ConnectionError(MaxRetryError(None, "/w/api.php", NewConnectionError(
        None, "Failed to establish a new connection: [WinError 10065] A socket operation was attempted to an unreachable host")))


def connect_timeout():
    return requests.ConnectTimeout(MaxRetryError(None, "/w/api.php", ConnectTimeoutError(
        None, "Connection to commons.wikimedia.org timed out. (connect timeout=30)")))


def read_timeout():
    return requests.ReadTimeout(ReadTimeoutError(None, "/w/api.php", "Read timed out. (read timeout=30)"))


def refused():
    """a REAL refused connection, made on this PC's own 127.0.0.1 (a port nothing listens on; no proxy of the PC in between) - the
    exception exactly as requests raises it here, in this Windows' own language"""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    se = requests.Session()
    se.trust_env = False
    try:
        se.get(f"http://127.0.0.1:{port}/w/api.php", timeout=10)
    except requests.RequestException as e:
        return e
    return RuntimeError("the closed port answered")


CALLS, SCRIPT, DEFAULT = [], [], [None]                     # every request; the next search tries' answers; else DEFAULT[0]()


def fake_get(url, params=None, headers=None, timeout=None, **k):
    if url.startswith(API):
        CALLS.append(("search", (params or {}).get("gsrsearch"), dict(headers or {}), timeout))
        time.sleep(0.002)                                   # (a real moment: the lanes' threads interleave)
        x = SCRIPT.pop(0) if SCRIPT else (DEFAULT[0]() if DEFAULT[0] else None)
        if x is None:
            raise RuntimeError("a Commons search the test did not expect")
        if isinstance(x, BaseException):
            raise x
        return x
    CALLS.append(("image", url, dict(headers or {}), timeout))
    return answer(200, JPEG, "image/jpeg")


class Clock:
    """fetch's clock and waits: time() / monotonic() move only when a wait is 'slept' (or a check moves them: advance; set_back
    steps the wall clock alone, as a time sync does); hook runs inside the next wait"""

    def __init__(self):
        self.t, self.m, self.slept, self.hook = time.time(), 1000.0, [], None

    def time(self):
        return self.t

    def monotonic(self):
        return self.m

    def advance(self, s):
        self.t += s
        self.m += s

    def set_back(self, s):                                  # the PC's clock stepped back (forward: a negative s)
        self.t -= s

    def sleep(self, s):
        self.slept.append(s)
        self.advance(max(0.0, float(s)))
        if self.hook:
            h, self.hook = self.hook, None
            h()


CLK = Clock()
FAKE_TIME = types.SimpleNamespace(time=CLK.time, sleep=CLK.sleep, strftime=time.strftime, localtime=time.localtime,
                                  gmtime=time.gmtime, perf_counter=time.perf_counter, monotonic=CLK.monotonic)
OFF = getattr(F, "WIKI_OFF_S", 900)
HOLD = getattr(F, "WIKI_HOLD_S", 60)


def state():
    st = getattr(F, "_WIKI", None)
    return st if isinstance(st, dict) else {}


def routes():
    """the breaker's state per route ('' = this PC's own internet, else a lane's proxy) - 705b7d2 kept one: {'': it}"""
    st = state()
    return st.get("routes", {}) if "routes" in st else {"": st}


def reset():
    F._wiki_on()                                            # (every route: what _wait_net does when the internet is back)
    CLK.hook = None


def env(*lines):
    open(netproxy.ENV_FILE, "w", encoding="utf-8").write("".join(x + "\n" for x in lines) or "\n")


def closed_ports(n):
    """n different ports nothing listens on, on this PC's own 127.0.0.1"""
    ss = [socket.socket() for _ in range(n)]
    for s in ss:
        s.bind(("127.0.0.1", 0))
    ports = tuple(s.getsockname()[1] for s in ss)
    for s in ss:
        s.close()
    return ports


PORTS = closed_ports(2)                                     # the 2 lanes' proxies: never contacted (requests.get is faked)


def two_lanes(via):
    """2 download lanes, each with its own proxy (http://127.0.0.1:<closed port>), YTA_WEB_VIA_PROXY on / off -> {n: lane}"""
    env(*(f"YTA_PROXIES=http://127.0.0.1:{p}" for p in PORTS), f"YTA_WEB_VIA_PROXY={1 if via else 0}")
    return {ln["n"]: ln for ln in netproxy.lanes()}


def on(lane, script=(), **kw):
    """one search on that lane: this thread rides it (netproxy.using - fetch's lane workers do so)"""
    with netproxy.using(lane, what="commons-retry-selftest"):
        return search(script, **kw)


def search(script=(), q=Q, default=None):
    """one wiki_image call; its tries get these answers in order -> (meta, requests sent, waits, console, calls)"""
    SCRIPT[:] = list(script)
    DEFAULT[0] = default
    c0, s0 = len(CALLS), len(CLK.slept)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            meta = F.wiki_image(q, DEST, line=None)
        except Exception as e:                              # noqa: BLE001 - shown by the check that fails
            meta = e
    res = types.SimpleNamespace(meta=meta, sent=sum(1 for c in CALLS[c0:] if c[0] == "search"), waits=CLK.slept[s0:],
                                out=out.getvalue(), calls=CALLS[c0:])
    SCRIPT.clear()
    DEFAULT[0] = None
    return res


def said(text):
    return text.count("Wikimedia Commons is not answering")


def took(res):
    return isinstance(res.meta, dict) and res.meta.get("title") == "File:Abilene railroad depot 2019.jpg"


def short(x):
    return str(x)[:70]


def seq(*vals):
    """a fake _net_ok answering vals in order (the last one forever)"""
    it = list(vals)
    return lambda timeout=5.0: it.pop(0) if len(it) > 1 else it[0]


# ------------------------------------------------------------------ the checks
def c1():
    print("C1 an HTML error page, then JSON: asked again, the photo found; the search sends WIKI_UA")
    reset()
    r = search([page(429), found()])
    ok(took(r) and r.sent == 2 and r.waits == [10],
       f"an HTML error page (Commons' rate limit: .json() fails), then JSON: asked again after 10 s, the photo found "
       f"({r.sent} requests, waits {r.waits}, {short(r.meta)})")
    ok("Wikimedia search failed" in r.out and "retry in 10 s" in r.out, f"the console says it waits and tries again ({r.out.strip()[:90]})")
    reset()
    r = search([answer(200, HTML, "text/html"), found()])
    ok(took(r) and r.sent == 2 and r.waits == [10], "the same page with a 200 status (only its .json() fails): asked again, the photo found")
    ua = [c[2].get("User-Agent") for c in CALLS if c[0] == "search"]
    ok(bool(ua) and all(u == F.WIKI_UA for u in ua) and F.WIKI_UA.startswith("editWithClaude/1.0 (") and "https://" in F.WIKI_UA,
       f"every Commons search sends WIKI_UA - a contact address, as Wikimedia asks - never the bare 'editWithClaude/1.0' ({ua[:1]})")
    ok(all(c[3] == 30 for c in CALLS if c[0] == "search"), "each try keeps its 30 s timeout")


def c2():
    print("C2 3 timeouts: None after 3 tries, 10 s + 20 s of waits")
    reset()
    r = search([read_timeout()] * 3)
    ok(r.meta is None and r.sent == 3 and r.waits == [10, 20],
       f"3 timeouts: None after 3 tries and 10 s + 20 s of (stubbed) waits ({r.sent} requests, waits {r.waits}, {short(r.meta)})")
    nx = search([found()])
    ok(said(r.out) == 0 and nx.sent == 1 and took(nx), "one failed search does not switch Commons off: the next one asks it (it takes 2 in a row)")


def c3():
    print("C3 a 429 / 503's Retry-After: honoured, at most 20 s")
    reset()
    r = search([page(429, Retry_After="3"), found()])
    ok(took(r) and r.waits == [3], f"a 429 with Retry-After: 3 -> asked again after 3 s ({r.waits})")
    r = search([page(429, Retry_After="120"), page(429, Retry_After="120"), found()])
    ok(took(r) and r.waits == [20, 20], f"Retry-After: 120 -> capped at 20 s, each time ({r.waits})")
    r = search([page(503, Retry_After="5"), found()])
    ok(took(r) and r.waits == [5], f"a 503 with Retry-After: 5 -> 5 s ({r.waits})")
    when = email.utils.formatdate(CLK.t + 7, usegmt=True)
    r = search([page(503, Retry_After=when), found()])
    ok(took(r) and len(r.waits) == 1 and 6 <= r.waits[0] <= 7, f"a Retry-After as an HTTP date ({when}) -> the seconds until then ({r.waits})")
    r = search([page(429), page(429), found()])
    ok(took(r) and r.waits == [10, 20], f"a 429 with no Retry-After: the member's 10 s, then 20 s ({r.waits})")
    r = search([page(500, Retry_After="2"), answer(502, b'{"error": "bad gateway"}'), found()])
    ok(took(r) and r.waits == [10, 20],
       f"a 500 and a 502 - even with a JSON body - are failed tries; only a 429 / 503's Retry-After counts ({r.waits}, {short(r.meta)})")
    r = search([page(429, Retry_After="soon"), found()])
    ok(took(r) and r.waits == [10], f"a Retry-After that is no number and no date: the member's 10 s ({r.waits})")


def c4():
    print("C4 the breaker: 2 failed searches in a row -> Commons skipped 15 min, said once; an answer resets the count")
    reset()
    r1, r2 = search([page(429)] * 3), search([page(429)] * 3)
    r3 = search([found()])
    ok(r1.meta is None and r2.meta is None and r1.sent == 3 and r2.sent == 3 and said(r1.out) == 0 and said(r2.out) == 1,
       f"2 failed searches in a row (each with its 3 tries): the 2nd switches Commons off with ONE [fetch] line "
       f"({said(r1.out)} + {said(r2.out)})")
    ln = next((x for x in r2.out.splitlines() if "Wikimedia Commons is not answering" in x), "")
    ok(ln.startswith("[fetch] the photo site Wikimedia Commons is not answering (") and "skipping it for 15 min" in ln
       and "(Openverse and the other sources still look)" in ln, f"Openverse's shape and words: {ln}")
    ok(r3.meta is None and r3.sent == 0 and r3.waits == [] and said(r3.out) == 0,
       f"the next search makes NO request, returns None at once and says nothing more ({r3.sent} requests, waits {r3.waits})")
    CLK.advance(OFF - 60)
    r4 = search([found()])
    ok(r4.sent == 0 and r4.meta is None, f"14 min later: still skipped, no request ({r4.sent})")
    CLK.advance(61)
    r5 = search([found()])
    ok(took(r5) and r5.sent == 1, f"15 min later (the stubbed clock) Commons is asked again - it answers: the photo found ({r5.sent})")
    r6, r7 = search([page(429)] * 3), search([found()])
    ok(r6.meta is None and r7.sent == 1 and took(r7) and said(r6.out) == 0,
       "...and that answer reset the count: one failed search after it does not switch Commons off")

    reset()
    search([page(429)] * 3)
    search([page(429)] * 3)
    CLK.advance(OFF + 1)
    h1 = search([page(429)] * 3)
    h2 = search([found()])
    ok(h1.sent == 3 and h1.meta is None and h2.sent == 0 and said(h1.out) == 0,
       "15 min later and Commons still down: that one failed search skips it again (no 2nd one needed) - not said again")

    reset()
    a1, a2 = search([page(429)] * 3), search([empty()])
    a3, a4 = search([page(429)] * 3), search([found()])
    ok(a2.sent == 1 and a2.meta is None and a3.sent == 3 and a4.sent == 1 and took(a4) and said(a1.out + a2.out + a3.out) == 0,
       "a search that answers - even with no usable photo - resets the count: failed, answered, failed -> Commons still asked")
    reset()
    b1, b2, b3 = search([page(429)] * 3), search([read_timeout()] * 3), search([found()])
    ok(b3.sent == 0 and said(b1.out + b2.out) == 1, "(control) 2 failed searches in a row - an error page, then timeouts - do switch it off")


def c5():
    print("C5 the internet itself down: no retry, no wait, Commons held a moment; fetch's NetDown and the internet back")
    ref = refused()
    ok(isinstance(ref, requests.ConnectionError), f"(a real refused connection on 127.0.0.1: {type(ref).__name__}: {short(ref)})")
    for name, exc in (("the name does not resolve (DNS)", dns()), ("the connection is refused (the real refusal above)", ref),
                      ("no route to the host", no_route()), ("a connect timeout", connect_timeout())):
        reset()
        r = search([exc])
        nx = search([found()])
        CLK.advance(HOLD + 1)
        back = search([found()])
        ok(r.meta is None and r.sent == 1 and r.waits == [] and said(r.out) == 0 and nx.sent == 0 and took(back) and back.sent == 1,
           f"{name}: 1 request, no wait; Commons held {HOLD} s (nothing said - a blip is over by then): the next search makes no "
           f"request, {HOLD + 1} s later it is asked again ({r.sent} requests, waits {r.waits}, said {said(r.out)}x, next "
           f"{nx.sent}, then {back.sent})")

    saved = F._do_shot, F._net_ok, F.NET_WAIT_S
    try:
        reset()

        def do_shot(cx, si, sh, rt):                        # the shot's photo search, then its card when nothing came
            m = F.wiki_image(Q, DEST, line=None)
            return dict(m, platform="wikimedia", kind="image") if m else {"platform": "none", "file": None, "kind": "card",
                                                                         "from": 0, "to": 0}
        F._do_shot = do_shot
        F._net_ok = lambda timeout=5.0: False
        SCRIPT[:] = [dns()]
        c0, s0, out = len(CALLS), len(CLK.slept), io.StringIO()
        with contextlib.redirect_stdout(out):
            try:
                F._shot(None, 0, {"id": 7, "kind": "image", "queries": [Q], "text": "the depot"}, None)
                err = None
            except BaseException as e:                      # noqa: BLE001
                err = e
        SCRIPT.clear()
        sent = sum(1 for c in CALLS[c0:] if c[0] == "search")
        ok(isinstance(err, F.NetDown) and sent == 1 and CLK.slept[s0:] == [],
           f"the internet down mid-fetch: the shot's Commons search gives up at once (no wait) and the shot still ends as fetch's "
           f"NetDown - nothing recorded, the fetch waits for the internet ({type(err).__name__}, {sent} request, waits {CLK.slept[s0:]})")
        nx = search([found()])
        F.NET_WAIT_S = 0
        F._net_ok = seq(False, True)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            back = F._wait_net("commons-retry-selftest", "the test's outage")
        r = search([found()])
        ok(nx.sent == 0 and back is True and "the internet is back" in out.getvalue() and took(r) and r.sent == 1,
           f"skipped while the internet is down ({nx.sent} requests); the internet back (fetch's _wait_net): Commons is asked again at "
           f"once - the photo found, never 15 more minutes without it ({r.sent} request)")
    finally:
        F._do_shot, F._net_ok, F.NET_WAIT_S = saved
        SCRIPT.clear()

    reset()
    real_req, guard0 = requests.sessions.Session.request, list(netproxy._GUARD)

    def no_net(self, method, url, *a, **k):                 # under the guard: what would have gone out - never sent
        raise RuntimeError(f"a real request to {url} - the dry run never sends one")
    open(netproxy.ENV_FILE, "w", encoding="utf-8").write("YTA_WEB_VIA_PROXY=1\n")
    requests.sessions.Session.request = no_net
    try:
        netproxy.web_guard()                                # (no proxy saved: it refuses before the request)
        try:
            requests.Session().get(API, params={"gsrsearch": Q}, timeout=30)
            g = None
        except Exception as e:                              # noqa: BLE001
            g = e
        ok(isinstance(g, requests.ConnectionError) and "none is saved" in str(g),
           f"(netproxy.web_guard's own refusal, made for real: {type(g).__name__}: {short(g)})")
        r = search([g])
        rs = routes()
        ok(bool(state()) and r.meta is None and r.sent == 1 and r.waits == [] and said(r.out) == 0
           and not any(st.get("fails") or st.get("until") for st in rs.values()),
           f"YTA_WEB_VIA_PROXY with no proxy saved (no request goes out at all): None at once, no wait, nothing said, the breaker "
           f"untouched ({r.sent} request, waits {r.waits})")
    finally:
        requests.sessions.Session.request = real_req
        netproxy._GUARD[:] = guard0
        open(netproxy.ENV_FILE, "w", encoding="utf-8").write("\n")


def c6():
    print("C6 several lanes at once: said once; a search waiting between its tries stops when another lane trips the breaker")
    reset()
    lk = state().get("lock")
    ok(lk is not None and hasattr(lk, "acquire") and hasattr(lk, "release"),
       "the breaker's state sits under a lock, as Openverse's (_OV): the lanes are threads of one fetch process")
    errs, out = [], io.StringIO()

    def lane(k):
        try:
            F.wiki_image(f"harbour boats lane {k}", os.path.join(TMP, f"lane{k}.jpg"), line=None)
        except Exception as e:                              # noqa: BLE001
            errs.append(e)
    DEFAULT[0] = lambda: page(429)
    with contextlib.redirect_stdout(out):
        ths = [threading.Thread(target=lane, args=(k,), daemon=True) for k in range(6)]
        for t in ths:
            t.start()
        for t in ths:
            t.join(60)
    DEFAULT[0] = None
    nx = search([found()])
    ok(not errs and not any(t.is_alive() for t in ths) and said(out.getvalue()) == 1 and nx.sent == 0,
       f"6 lanes search at once while Commons answers error pages: the switch-off is said ONCE ({said(out.getvalue())}x), no error, "
       f"then no request ({errs[:1]})")

    reset()
    done = []

    def other_lane():                                       # inside this search's first wait: another lane's 2 searches fail
        th = threading.Thread(target=lambda: [F.wiki_image(f"other lane {k}", os.path.join(TMP, f"o{k}.jpg"), line=None)
                                              for k in range(2)], daemon=True)
        th.start()
        th.join(60)
        done.append(not th.is_alive())
    CLK.hook = other_lane
    r = search(default=lambda: page(429))
    mine = [c for c in r.calls if c[0] == "search" and c[1] == Q]
    ok(done == [True] and len(mine) == 1 and r.meta is None and said(r.out) == 1,
       f"a search waiting between its tries while another lane's 2 failed searches switch Commons off: it stops - no request "
       f"after its first ({len(mine)} requests, said {said(r.out)}x)")


def c7():
    print("C7 What's new: ONE Fix entry in the Fix block's head run, plain words")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e.get("id") for e in wn]
    e_ = next((e for e in wn if e.get("id") == "2026-11-17-commons-retry"), None)
    i = ids.index(e_["id"]) if e_ else -1
    first_fix = next((j for j, x in enumerate(wn) if str(x.get("title", "")).startswith(("Fix:", "Fixes:"))), -2)
    tx = json.dumps(e_ or {}, ensure_ascii=False)
    v5 = ids.index("2026-11-16-v5") if "2026-11-16-v5" in ids else -1    # (2026-11-17: a newer MAJOR release - Smart finder's
    v5top = v5 >= 0 and all(not str(x.get("title", "")).startswith(("Fix:", "Fixes:", "V5.1")) for x in wn[:v5])   # unlock - may
    # (2026-11-17 builder: the next push's own Fix entry heads the Fix block - Reaper phase 2's did, and C7 failed on main: the entry
    # stays in the Fix block's head run: newer Fix entries may sit above it (dated by the day they were built, not pushed) - gta6's rule)
    above = [x for x in wn[first_fix:i] if first_fix >= 0]
    ok(bool(e_) and 0 <= first_fix <= i and v5top and len(set(ids)) == len(ids)                                    # sit above V5)
       and all(str(x.get("title", "")).startswith(("Fix:", "Fixes:")) for x in above)
       and i + 1 < len(wn) and str(wn[i + 1].get("title", "")).startswith(("Fix:", "Fixes:")),   # (inside the block, never above the features)
       f"ONE entry in the Fix block's head run (newer Fix entries may sit above it; the entries above the Fix block are no "
       f"fixes, V5 stays first - only a newer major release above it) - at {i}, the Fix block at {first_fix}")
    ok(bool(e_) and e_.get("date") == "2026-11-17" and e_["title"].startswith("Fix:") and len(e_.get("items") or []) >= 2
       and e_.get("try") and "Commons" in e_["title"] and "a member's fix" in tx.lower()
       and not any(x in tx for x in (".py", "studio.", "/api/", "python -m", "Retry-After", "429", "503", "circuit", "WIKI_")),
       "plain words: what changes for the member, thanks to a member's fix (no name), a try line - no file, code or status names")


# ------------------------------------------------------------------ 2026-11-17, the review's findings
def c8():
    print("C8 YTA_WEB_VIA_PROXY: each lane reaches Commons through its own proxy - one bad lane never switches it off for the others")
    reset()
    L = two_lanes(True)
    ok(sorted(L) == [1, 2] and L[1]["proxy"] != L[2]["proxy"] and all(L[n]["proxy"] for n in L),
       f"(2 lanes, each with its own proxy - closed ports on 127.0.0.1, never contacted: {[L[n]['label'] for n in sorted(L)]})")
    a1, a2 = on(L[2], [page(429)] * 3), on(L[2], [page(429)] * 3)     # lane 2's own IP rate-limited by Commons
    b = on(L[1], [found()])
    a3 = on(L[2], [found()])
    ok(a1.sent == 3 and a2.sent == 3 and said(a1.out) == 0 and said(a2.out) == 1 and took(b) and b.sent == 1
       and a3.sent == 0 and a3.meta is None,
       f"lane 2's 2 failed searches switch Commons off on lane 2 only: lane 1 still asks it - the photo found ({b.sent} request) "
       f"- lane 2 makes no request ({a3.sent})")
    ln = next((x for x in a2.out.splitlines() if "Wikimedia Commons is not answering" in x), "")
    ok(ln.startswith("[fetch] lane 2: the photo site Wikimedia Commons is not answering through this lane's proxy (")
       and "skipping it on this lane for 15 min" in ln and "Openverse and the other sources still look" in ln,
       f"the line names the lane: {ln}")
    c = on(L[1], [page(429)] * 3)
    d = on(L[2], [page(429)] * 3)
    ok(c.sent == 3 and said(c.out) == 0 and d.sent == 0,
       f"lane 1's own count is its own: one failed search there does not switch it off (lane 2's 2 did not count for it) "
       f"({c.sent} requests, said {said(c.out)}x; lane 2 still skips: {d.sent})")

    reset()                                                 # the REAL netproxy.web_guard picks each call's proxy - only requests'
    L = two_lanes(True)                                     # transport is faked (no socket): the breaker follows the same proxy
    real_req, guard0, send0, via = requests.sessions.Session.request, list(netproxy._GUARD), requests.adapters.HTTPAdapter.send, []

    def fake_send(self, request, stream=False, timeout=None, verify=True, cert=None, proxies=None):
        p = requests.utils.select_proxy(request.url, proxies or {})
        via.append(p)
        if p == L[2]["proxy"]:                              # lane 2's IP: Commons' rate-limit page
            r = page(429)
        elif p == L[1]["proxy"]:
            r = found() if request.url.startswith(API) else answer(200, JPEG, "image/jpeg")
        else:
            raise RuntimeError(f"a request not sent through a lane's proxy ({p!r}) - the dry run never sends one")
        r.request, r.url = request, request.url
        return r
    out = io.StringIO()
    requests.get, requests.adapters.HTTPAdapter.send = saved_get, fake_send
    try:
        netproxy._GUARD[:] = []
        netproxy.web_guard()                                # (as python -m studio.fetch installs it)
        with contextlib.redirect_stdout(out):
            with netproxy.using(L[2], what="commons-retry-selftest"):
                m2 = [F.wiki_image(Q, DEST, line=None) for _ in range(2)]
            n2 = len(via)
            with netproxy.using(L[1], what="commons-retry-selftest"):
                m1 = F.wiki_image(Q, DEST, line=None)
    except Exception as e:                                  # noqa: BLE001 - shown by the check
        m2, n2, m1 = [e], len(via), e
    finally:
        requests.get, requests.adapters.HTTPAdapter.send = fake_get, send0
        requests.sessions.Session.request = real_req
        netproxy._GUARD[:] = guard0
    ok(m2 == [None, None] and via[:n2] == [L[2]["proxy"]] * 6 and isinstance(m1, dict) and via[n2:] == [L[1]["proxy"]] * 2
       and said(out.getvalue()) == 1 and "lane 2: " in out.getvalue(),
       f"through the real web_guard: lane 2's 6 tries all went through lane 2's proxy and switched Commons off there; lane 1's "
       f"search + photo went through lane 1's proxy - the photo found ({n2} + {len(via) - n2} requests, {short(m1)})")
    reset()
    L = two_lanes(False)
    on(L[2], [page(429)] * 3)
    e2 = on(L[2], [page(429)] * 3)
    e1 = on(L[1], [found()])
    ok(said(e2.out) == 1 and "lane 2:" not in e2.out and e1.sent == 0,
       f"(control) the setting off: every lane reaches Commons through this PC's own internet - one breaker for the fetch, as before "
       f"(lane 1 after lane 2's 2 failed searches: {e1.sent} requests)")
    env()
    reset()


def real_proxied(make):
    """a requests error as requests raises it through a lane's proxy (http://127.0.0.1:<closed port>): requests + urllib3's REAL
    code, only urllib3's socket call stubbed - it raises what Windows raises and no socket is opened (nothing can leave this PC)
    -> (the exception, the addresses urllib3 tried to connect to)"""
    import urllib3.util.connection as U3C
    tried, cc0 = [], U3C.create_connection

    def cc(address, *a, **k):
        tried.append(tuple(address))
        raise make()
    se = requests.Session()
    se.trust_env = False
    px = f"http://127.0.0.1:{PORTS[1]}"
    U3C.create_connection = cc
    try:
        se.get(API, params={"gsrsearch": Q}, proxies={"http": px, "https": px}, timeout=30)
        e = RuntimeError("no error")
    except requests.RequestException as x:
        e = x
    finally:
        U3C.create_connection = cc0
    return e, tried


def win_words(code, en):
    """this Windows' own words for a WinSock error (another language on a French Windows), else the English ones"""
    try:
        import ctypes
        return ctypes.FormatError(code).strip().rstrip(".").strip() or en
    except Exception:                                       # noqa: BLE001 - not Windows
        return en


def tunnel(words):
    """urllib3's ProxyError for a proxy that answered its CONNECT with an error, as urllib3 + requests build it (the relay of a
    SOCKS5 lane passes its proxy's failure on that way: netproxy.SocksError)"""
    return requests.exceptions.ProxyError(MaxRetryError(None, "/w/api.php", U3ProxyError(
        "Unable to connect to proxy", OSError(f"Tunnel connection failed: {words}"))))


def c9():
    print("C9 YTA_WEB_VIA_PROXY: the lane proxy's connection never came up = 'down' by its type: no 10 s / 20 s retries, that lane only")
    fr = ("Aucune connexion n\u2019a pu \u00eatre \u00e9tablie car l\u2019ordinateur cible l\u2019a express\u00e9ment "
          "refus\u00e9e")
    en = "No connection could be made because the target machine actively refused it"
    cases = [("its proxy refuses - in another Windows language (French)", lambda: OSError(None, fr, None, 10061)),
             ("its proxy refuses - in this Windows' own words", lambda: OSError(None, win_words(10061, en), None, 10061)),
             ("no route to its proxy's network - English Windows 10051",
              lambda: OSError(None, "A socket operation was attempted to an unreachable network", None, 10051)),
             ("no route to its proxy's host - English Windows 10065",
              lambda: OSError(None, "A socket operation was attempted to an unreachable host", None, 10065)),
             ("a connect timeout to its proxy", lambda: socket.timeout("timed out")),
             ("its proxy's name does not resolve", lambda: socket.gaierror(11001, "getaddrinfo failed"))]
    built = []
    for name, make in cases:
        e, tried = real_proxied(make)
        built.append((name, e))
        ok(isinstance(e, requests.exceptions.ProxyError) and tried == [("127.0.0.1", PORTS[1])],
           f"({name}: requests raises {type(e).__name__} - urllib3 tried only the lane's proxy {tried})")
    built += [("its proxy answers the CONNECT with 407 (a stale proxy login)",
               tunnel("407 Proxy Authentication Required")),
              ("a SOCKS5 lane: its relay answers 502 (the SOCKS5 proxy can't be reached)",
               tunnel("502 can't reach the SOCKS5 proxy (refused)"))]
    for name, e in built:
        reset()
        L = two_lanes(True)
        r = on(L[2], [e])
        b = on(L[1], [found()])
        nx = on(L[2], [found()])
        ok(r.meta is None and r.sent == 1 and r.waits == [] and took(b) and b.sent == 1 and nx.sent == 0,
           f"lane 2 - {name}: 1 request, no retry, no wait; lane 1 still gets its photo ({b.sent} request); lane 2 holds Commons "
           f"({r.sent} requests, waits {r.waits}, then {nx.sent})")
    reset()
    L = two_lanes(True)
    on(L[2], [built[0][1]])
    CLK.advance(HOLD + 1)
    g = on(L[2], [built[0][1]])
    CLK.advance(HOLD + 1)
    h = on(L[2], [found()])
    ln = next((x for x in g.out.splitlines() if "Wikimedia Commons is not answering" in x), "")
    ok(g.sent == 1 and said(g.out) == 1 and "ProxyError" in ln and ln.startswith("[fetch] lane 2: ") and h.sent == 0,
       f"that lane's proxy still refusing {HOLD + 1} s later: Commons switched off on that lane for 15 min, said once ({ln[:110]})")
    env()
    reset()


def c10():
    print("C10 a blip: ONE failed name lookup, the internet back before the shot ends - Commons held a moment, never 15 min")
    saved = F._do_shot, F._net_ok
    try:
        reset()

        def do_shot(cx, si, sh, rt):                        # the shot's Commons search, then (the blip over) its YouTube clip
            m = F.wiki_image(Q, DEST, line=None)
            return (dict(m, platform="wikimedia", kind="image") if m else
                    {"platform": "youtube", "kind": "video", "file": "media/shot_7.mp4", "from": 3, "to": 8})
        F._do_shot = do_shot
        F._net_ok = lambda timeout=5.0: True
        SCRIPT[:] = [dns()]
        c0, out = len(CALLS), io.StringIO()
        with contextlib.redirect_stdout(out):
            try:
                ent, err = F._shot(None, 0, {"id": 7, "kind": "video", "queries": [Q], "text": "the depot"}, None), None
            except BaseException as e:                      # noqa: BLE001
                ent, err = None, e
        SCRIPT.clear()
        sent = sum(1 for c in CALLS[c0:] if c[0] == "search")
        ok(err is None and (ent or {}).get("platform") == "youtube" and sent == 1 and said(out.getvalue()) == 0,
           f"the shot's Commons search fails once (DNS), then it finds its clip: no NetDown - fetch's _wait_net never runs - "
           f"and nothing said ({type(err).__name__ if err else (ent or {}).get('platform')}, {sent} request)")
    finally:
        F._do_shot, F._net_ok = saved
        SCRIPT.clear()
    CLK.advance(30)
    a = search([found()])
    CLK.advance(HOLD - 30 + 1)
    b = search([found()])
    ok(a.sent == 0 and a.meta is None and took(b) and b.sent == 1,
       f"30 s later: still held, no request ({a.sent}); {HOLD + 1} s after the blip Commons is asked again - the photo found "
       f"({b.sent} request) - not 15 min without it")
    reset()
    r1 = search([dns()])
    CLK.advance(HOLD + 1)
    r2 = search([connect_timeout()])
    CLK.advance(HOLD + 1)
    r3 = search([found()])
    CLK.advance(OFF - HOLD)
    r4 = search([found()])
    ok(r1.sent == 1 and r2.sent == 1 and said(r1.out) == 0 and said(r2.out) == 1 and r3.sent == 0 and took(r4) and r4.sent == 1,
       f"the connection still not coming up when Commons is asked again: that 2nd failure in a row switches it off for 15 min, "
       f"said once - then it is asked again ({r1.sent} + {r2.sent} requests, said {said(r1.out)} + {said(r2.out)}, "
       f"then {r3.sent}, 15 min later {r4.sent})")
    reset()
    r1 = search([page(429)] * 3)
    r2 = search([dns()])
    r3 = search([found()])
    ok(r1.sent == 3 and r2.sent == 1 and said(r2.out) == 1 and r3.sent == 0,
       "a connection failure right after a failed search is the 2nd in a row: Commons switched off for 15 min at once")

    reset()                                                 # 2026-11-17 (the final check): ONE blip while 2 lanes' searches are in
    gate = threading.Barrier(2)                             # flight on the same route - both fail: one failure, not 2 in a row

    def in_flight():
        with contextlib.suppress(threading.BrokenBarrierError):
            gate.wait(10)
        return dns()
    errs, out = [], io.StringIO()

    def lane(k):
        try:
            F.wiki_image(f"blip lane {k}", os.path.join(TMP, f"blip{k}.jpg"), line=None)
        except Exception as e:                              # noqa: BLE001
            errs.append(e)
    DEFAULT[0] = in_flight
    with contextlib.redirect_stdout(out):
        ths = [threading.Thread(target=lane, args=(k,), daemon=True) for k in range(2)]
        for t in ths:
            t.start()
        for t in ths:
            t.join(60)
    DEFAULT[0] = None
    sent = sum(1 for c in CALLS if c[0] == "search" and str(c[1]).startswith("blip lane"))
    a = search([found()])
    CLK.advance(HOLD + 1)
    b = search([found()])
    ok(not errs and sent == 2 and said(out.getvalue()) == 0 and a.sent == 0 and took(b) and b.sent == 1,
       f"ONE blip while 2 lanes' searches are in flight (both fail): counted once - Commons held {HOLD} s, nothing said, then "
       f"asked again - never 15 min on every lane ({sent} requests, said {said(out.getvalue())}x, then {a.sent}, {HOLD + 1} s "
       f"later {b.sent})")
    reset()


def c11():
    print("C11 a Retry-After HTTP date with no zone is GMT: never an OSError out of wiki_image, the wait of its GMT twin")
    reset()
    for naive, gmt in (("Thu, 01 Jan 1960 00:00:00", "Thu, 01 Jan 1960 00:00:00 GMT"),
                       ("Fri, 31 Dec 9999 23:59:59", "Fri, 31 Dec 9999 23:59:59 GMT"),
                       ("Thu, 01 Jan 1970 00:00:00 -0000", "Thu, 01 Jan 1970 00:00:00 GMT")):
        for code in (503, 429):
            a = search([page(code, Retry_After=naive), found()])
            b = search([page(code, Retry_After=gmt), found()])
            ok(took(a) and took(b) and a.waits == b.waits and len(a.waits) == 1,
               f"a {code} with Retry-After: {naive} -> the photo after {a.waits} (its GMT twin: {b.waits}) - no "
               f"{type(a.meta).__name__ if isinstance(a.meta, BaseException) else 'error'}")
    when = email.utils.formatdate(CLK.t + 7)                # "... -0000": a GMT time with the zone unsaid
    r = search([page(503, Retry_After=when), found()])
    ok(took(r) and len(r.waits) == 1 and 6 <= r.waits[0] <= 7,
       f"a date 7 s ahead written with -0000 ({when}) -> 7 s on every PC, whatever its time zone ({r.waits})")
    import email.utils as eu
    p0 = eu.parsedate_to_datetime

    class Unplaceable:                                      # a date this PC's clock functions refuse (Windows: [Errno 22])
        tzinfo = None

        def replace(self, **k):
            return self

        def timestamp(self):
            raise OSError(22, "Invalid argument")
    eu.parsedate_to_datetime = lambda s: Unplaceable()
    try:
        r = search([page(503, Retry_After="Thu, 01 Jan 1960 00:00:00"), found()])
    finally:
        eu.parsedate_to_datetime = p0
    ok(took(r) and r.waits == [10], f"a date the PC can't place (an OSError): the member's 10 s, then the photo ({r.waits}, "
                                    f"{short(r.meta)})")
    reset()


def c12():
    print("C12 the 15-min window runs on the monotonic clock: the PC clock set back / forward meanwhile changes nothing")
    for step, what in ((3600, "set back 1 h (a time sync)"), (-3600, "set forward 1 h")):
        reset()
        search([page(429)] * 3)
        r = search([page(429)] * 3)
        CLK.advance(120)
        CLK.set_back(step)
        CLK.advance(OFF - 120 - 60)
        a = search([found()])
        CLK.advance(61)
        b = search([found()])
        ok(said(r.out) == 1 and a.sent == 0 and took(b) and b.sent == 1,
           f"switched off, the PC clock {what} 2 min later: still skipped at 14 min ({a.sent} requests), asked again at 15 min - "
           f"the photo found ({b.sent} request)")
    reset()


saved_get, saved_time = requests.get, F.time
try:
    requests.get = fake_get
    F.time = FAKE_TIME
    for fn in (c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12):
        try:
            fn()
        except Exception as e:                              # noqa: BLE001 - a crash is one failed check, the others still run
            ok(False, f"{fn.__name__} crashed: {type(e).__name__}: {e}")
finally:
    requests.get, F.time = saved_get, saved_time
    reset()
    shutil.rmtree(TMP, ignore_errors=True)

if N["bad"]:
    print(f"\n{N['bad']} FAILED of {N['ok'] + N['bad']} checks")
    sys.exit(1)
print(f"ALL OK ({N['ok']} checks)")
