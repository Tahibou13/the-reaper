"""Security report 1, L-06 (2026-11-22): AdsPower's Local API is asked on THIS PC only - http://127.0.0.1:50325, by its address. When
127.0.0.1 refused (AdsPower closed: a click on "Import from AdsPower", the page's GET of its profiles), the same request - with
"Authorization: Bearer <YTA_ADSPOWER_KEY>" - went over plain HTTP to local.adspower.net, a public DNS name: on a hostile network or
DNS, to whoever answers, whose profiles' proxies and cookies the import then trusted. That name resolves to 127.0.0.1 anyway, so it
never helped. A dry run on 127.0.0.1 only: a closed port stands for AdsPower closed, a tiny local HTTP server for AdsPower open, a
temp .env holds a dummy key; every request studio.adspower makes is recorded, and one to any other host - and any DNS lookup - is
refused before a connection (no network).

  .venv\\Scripts\\python.exe tools\\adspower_local_selftest.py      -> "ALL OK (N checks)" or every failed check (exit 1)

1 AdsPower closed: running(), a Local API call and the profile list say the plain-words NOT_RUNNING, and no request - so no key -
  goes to any other address than 127.0.0.1; no host name is looked up
2 AdsPower open on 127.0.0.1: the call reaches it with the key (Bearer), running() is '' (as before)
3 YTA_ADSPOWER_URL set: that address is used, with the key, and only it (127.0.0.1:50325 is not asked besides); local.adspower.net
  only when the member wrote it there; the member's address closed: NOT_RUNNING with nothing else tried
4 _bases(): [http://127.0.0.1:50325] with no setting - no DNS name of its own"""
import http.server, json, os, socket, sys, tempfile, threading, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="adspower_local_selftest_")
for k in ("YTA_ADSPOWER_URL", "YTA_ADSPOWER_KEY", "YTA_PROXY", "YTA_PROXIES", "http_proxy", "HTTP_PROXY", "https_proxy",
          "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(k, None)                                     # the member's own settings never leak into the dry run
N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if cond:
        print(f"  ok    {what}", flush=True)
    else:
        BAD.append(what)
        print(f"  FAIL  {what}", flush=True)


from studio import netproxy as NP, adspower as AP               # noqa: E402

NP.ENV_FILE, NP.LANE_DIR = os.path.join(TMP, ".env"), os.path.join(TMP, ".lanes")
KEY = "DUMMY-NOT-A-KEY-0123456789"
SENT, LOOKED, GOT = [], [], []
_build, _gai = urllib.request.build_opener, socket.getaddrinfo


def env(*lines):
    with open(NP.ENV_FILE, "w", encoding="utf-8") as f:
        f.write("".join(ln + "\n" for ln in lines))


class Guard:
    """the opener studio.adspower builds, wrapped: every request recorded (its address, its Authorization header); a host other
    than 127.0.0.1 is refused BEFORE any connection - nothing leaves this PC"""

    def __init__(self, real):
        self.real = real

    def open(self, req, timeout=None):
        host = urllib.parse.urlsplit(req.full_url).hostname or ""
        SENT.append({"url": req.full_url, "host": host, "auth": req.get_header("Authorization") or ""})
        if host != "127.0.0.1":
            raise urllib.error.URLError(f"refused by the selftest: {host} is not this PC")
        return self.real.open(req, timeout=timeout)


def build_opener(*handlers):
    return Guard(_build(*handlers))


def getaddrinfo(host, *a, **k):                                  # no DNS in this test: only this PC's own addresses
    h = host.decode() if isinstance(host, bytes) else str(host)
    if h not in ("127.0.0.1", "::1", "localhost"):
        LOOKED.append(h)
        raise socket.gaierror(socket.EAI_NONAME, f"no DNS in this selftest ({h})")
    return _gai(host, *a, **k)


urllib.request.build_opener, socket.getaddrinfo = build_opener, getaddrinfo


class Ads(http.server.BaseHTTPRequestHandler):
    """AdsPower's Local API, open: answers every call with code 0"""

    def _answer(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n:
            self.rfile.read(n)
        GOT.append({"path": self.path, "auth": self.headers.get("Authorization") or "", "method": self.command})
        body = json.dumps({"code": 0, "msg": "success", "data": {"list": []}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_POST = _answer

    def log_message(self, *a):
        pass


def closed_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Ads)
threading.Thread(target=srv.serve_forever, daemon=True).start()
OPEN, CLOSED, CLOSED2 = f"http://127.0.0.1:{srv.server_address[1]}", f"http://127.0.0.1:{closed_port()}", f"http://127.0.0.1:{closed_port()}"


def fresh():
    SENT.clear(); LOOKED.clear(); GOT.clear()
    AP._LAST[0] = 0.0                                            # (no 1-second pause between this test's calls)


def err_of(fn):
    try:
        fn()
    except AP.AdsError as e:
        return e
    return None


def elsewhere():
    return [s["url"] + (" (with the key)" if s["auth"] else "") for s in SENT if s["host"] != "127.0.0.1"]


try:
    print("1. AdsPower closed (nothing listens on its port): NOT_RUNNING, and nothing goes anywhere else")
    env(f"YTA_ADSPOWER_KEY={KEY}")
    AP.DEFAULT = CLOSED                                          # the test's stand-in for http://127.0.0.1:50325, closed
    fresh()
    why = AP.running()
    ok(why == AP.NOT_RUNNING, f"running(): the plain-words NOT_RUNNING ({why[:70]}...)")
    ok(bool(SENT) and not elsewhere(), f"...asked on 127.0.0.1 only - no request (and no key) to another address: {elsewhere()}")
    ok(not LOOKED, f"...no host name looked up (no DNS): {LOOKED}")
    fresh()
    e = err_of(lambda: AP._call("/api/v2/browser-profile/list", body={"page": 1, "limit": 100}))
    ok(e is not None and e.kind == "down" and str(e) == AP.NOT_RUNNING and not elsewhere() and not LOOKED,
       f"a Local API call (the profile list): AdsError 'down' with the same words, 127.0.0.1 only: {elsewhere()}")
    fresh()
    e = err_of(AP.profiles)
    ok(e is not None and e.kind == "down" and str(e) == AP.NOT_RUNNING and not elsewhere() and not LOOKED,
       f"profiles() (Import from AdsPower): the same, 127.0.0.1 only: {elsewhere()}")

    print("2. AdsPower open on 127.0.0.1: as before")
    AP.DEFAULT = OPEN
    fresh()
    why = AP.running()
    ok(why == "" and GOT and GOT[-1]["path"] == "/status" and GOT[-1]["auth"] == f"Bearer {KEY}" and not elsewhere(),
       "running() is '' - the call reached it with the key (Authorization: Bearer)")
    fresh()
    env()
    ok(AP.running() == "" and GOT and not GOT[-1]["auth"], "no key saved: no Authorization header at all (as before)")

    print("3. YTA_ADSPOWER_URL: the member's address, and only it")
    AP.DEFAULT = CLOSED
    env(f"YTA_ADSPOWER_KEY={KEY}", f"YTA_ADSPOWER_URL={OPEN}/")
    fresh()
    why = AP.running()
    ok(why == "" and GOT and GOT[-1]["auth"] == f"Bearer {KEY}" and SENT and all(s["url"].startswith(OPEN + "/") for s in SENT),
       f"set to a working address: that one is used, with the key - nothing else asked ({[s['url'] for s in SENT]})")
    env(f"YTA_ADSPOWER_KEY={KEY}", f"YTA_ADSPOWER_URL={CLOSED2}")
    fresh()
    why = AP.running()
    ok(why == AP.NOT_RUNNING and SENT and all(s["url"].startswith(CLOSED2) for s in SENT),
       f"set to an address where nothing answers: NOT_RUNNING, nothing else tried ({[s['url'] for s in SENT]})")
    env(f"YTA_ADSPOWER_KEY={KEY}", "YTA_ADSPOWER_URL=http://local.adspower.net:50325")
    fresh()
    why = AP.running()
    ok(why == AP.NOT_RUNNING and [s["host"] for s in SENT] == ["local.adspower.net"] and SENT[0]["auth"] == f"Bearer {KEY}",
       "local.adspower.net only when the member wrote it in YTA_ADSPOWER_URL (refused here before any DNS / connection)")

    print("4. no address of its own but 127.0.0.1")
    env(f"YTA_ADSPOWER_KEY={KEY}")
    AP.DEFAULT = "http://127.0.0.1:50325"
    ok(AP._bases() == ["http://127.0.0.1:50325"], f"_bases() with no setting: {AP._bases()}")
finally:
    srv.shutdown()
    urllib.request.build_opener, socket.getaddrinfo = _build, _gai

import shutil                                                    # noqa: E402
shutil.rmtree(TMP, ignore_errors=True)
print(f"\n{'ALL OK' if not BAD else 'FAILED ' + str(len(BAD)) + ' of'} ({N[0]} checks)")
sys.exit(1 if BAD else 0)
