"""YTA_WEB_VIA_PROXY selftest (studio.netproxy.web_guard / chrome_flags): offline - a fake local proxy logs every host it is asked
for and answers itself, and every direct connection out of this process is recorded. No .env is read or written (the settings
come from the environment; studio.netproxy reads .env first, so a .env with YTA_PROXY / YTA_WEB_VIA_PROXY lines skips the test).
Since 2026-11-12 also a proxy that needs a LOGIN (answers 407 without it): Chrome is given the local relay (never the login on its
command line), every request through the relay carries the login - a kept-alive connection's next one too -, and a real headless
Chrome screenshot goes through (the old flags, the login inside --proxy-server, never got the page: a member's report).
Since 2026-11-12 (bug report mwd4we5l) also a page its scripts build, through that login proxy: the real studio.fetch
web_screenshot waits until it SHOWS its post - the post's text (JSON, 4.5 s late) and its picture, fetched by the page's own
script, come through the proxy with the login (the old 2.5 s after the load event took the empty shell: no screenshot).

  python tools/web_proxy_selftest.py"""
import os, socket, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio import netproxy as NP

ok = bad = 0


def check(name, cond):
    global ok, bad
    ok, bad = ok + bool(cond), bad + (not cond)
    print(("ok   " if cond else "FAIL ") + name)


if any(NP._get(k) for k in (NP.KEY, NP.KEYS, NP.WEB)) and not os.environ.get("YTA_SELFTEST_FORCE"):
    print("skip: this PC's .env has proxy settings - the test would mix them in (YTA_SELFTEST_FORCE=1 to run anyway)")
    sys.exit(0)

SEEN = []


class P(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):                                   # an http:// URL through the proxy: absolute-form, answered here
        SEEN.append(("GET", self.path))
        body = b"via-proxy"
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_CONNECT(self):                               # https:// through the proxy: logged, then refused (offline test)
        SEEN.append(("CONNECT", self.path))
        self.send_response(502); self.end_headers()


srv = ThreadingHTTPServer(("127.0.0.1", 0), P)
threading.Thread(target=srv.serve_forever, daemon=True).start()
PROXY = f"http://127.0.0.1:{srv.server_address[1]}"

DIRECT = []                                             # every connection this process opens to a non-local address
_orig_cc = socket.create_connection


def _cc(addr, *a, **kw):
    if addr[0] not in ("127.0.0.1", "localhost", "::1"):
        DIRECT.append(addr[0])
        raise OSError("offline selftest: no direct connections")
    return _orig_cc(addr, *a, **kw)


socket.create_connection = _cc
import urllib3.util.connection as _u3c                  # requests opens its sockets through urllib3's own helper
_orig_u3 = _u3c.create_connection


def _u3(addr, *a, **kw):
    if addr[0] not in ("127.0.0.1", "localhost", "::1"):
        DIRECT.append(addr[0])
        raise OSError("offline selftest: no direct connections")
    return _orig_u3(addr, *a, **kw)


_u3c.create_connection = _u3
import urllib3.connection as _u3conn
if hasattr(_u3conn, "connection"):
    _u3conn.connection.create_connection = _u3

import requests
NP.web_guard()
NP.web_guard()                                          # idempotent
check("web_guard installs once", len(NP._GUARD) == 1)

# 1. setting OFF: nothing changes (the call goes direct - recorded, blocked by the offline stub)
os.environ.pop(NP.WEB, None); os.environ[NP.KEY] = PROXY
try:
    requests.get("http://footage.example/a.jpg", timeout=5)
except Exception:
    pass
check("off: a footage call is NOT routed", not SEEN and DIRECT == ["footage.example"])
check("off: chrome_flags = [] (as before)", NP.chrome_flags("https://news.example/") == [])
SEEN.clear(); DIRECT.clear()

# 2. ON with a proxy: footage hosts through it, infrastructure hosts never
os.environ[NP.WEB] = "1"
DIRECT.clear()
r = requests.get("http://footage.example/a.jpg", timeout=5)
check("on: http footage call answered by the proxy", r.text == "via-proxy" and SEEN[-1] == ("GET", "http://footage.example/a.jpg"))
try:
    requests.get("https://commons.wikimedia.org/w/api.php", timeout=5)
except Exception:
    pass
check("on: https Commons call tunnels through the proxy", ("CONNECT", "commons.wikimedia.org:443") in SEEN)
for host in ("generativelanguage.googleapis.com", "api.github.com", "yta-license.daviddalyndiaye.workers.dev", "api.anthropic.com"):
    n = len(SEEN)
    try:
        requests.get(f"https://{host}/x", timeout=5)
    except Exception:
        pass
    check(f"on: {host} is not routed", len(SEEN) == n)
n = len(SEEN)
try:
    requests.get("https://www.youtube.com/x", timeout=5)
except Exception:
    pass
check("on: YouTube is left to the lanes (not routed by the guard)", len(SEEN) == n)
n = len(SEEN)
try:
    requests.get("http://127.0.0.1:9/x", timeout=2)
except Exception:
    pass
check("on: localhost is never routed", len(SEEN) == n)
n = len(SEEN)
r = requests.get("http://footage.example/b.jpg", timeout=5, proxies={"http": PROXY, "https": PROXY})
check("on: a call with its own proxies is left as it is", r.text == "via-proxy")
fl = NP.chrome_flags("https://news.example/story")
check("on: chrome_flags route Chrome straight to a proxy with no login, as before (+ WebRTC kept on it)",
      fl and fl[0] == f"--proxy-server={PROXY}" and any("disable_non_proxied_udp" in f for f in fl))
os.environ[NP.KEY] = "socks5://zzs5user:zzs5pass@127.0.0.1:9"     # SOCKS5: Chrome gets its local relay (never the login)
fl5 = NP.chrome_flags("https://news.example/story")
check("on: a SOCKS5 proxy is given as its local relay, never its address or login",
      fl5 and fl5[0] == f"--proxy-server={NP.relay(os.environ[NP.KEY])}" and fl5[0].startswith("--proxy-server=http://127.0.0.1:")
      and "zzs5" not in " ".join(fl5))
os.environ[NP.KEY] = PROXY
check("on: no footage host was reached directly", not [d for d in DIRECT if "footage" in d or "wikimedia" in d])

# 2b. ON with a proxy that needs a LOGIN (2026-11-12, a member's report: Chrome takes no login written into --proxy-server, so every
#     screenshot failed with 407): Chrome gets the local relay, the relay adds the login to every request - a page's pictures too
import base64, glob, json, shutil, struct, subprocess, tempfile, time, zlib
USER, PASS = "zzuser", "s3cret-pass-77"
GOOD = "Basic " + base64.b64encode(f"{USER}:{PASS}".encode()).decode()
AUTH_LOG = []                                           # (path, login ok)
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
PAGE = (b"<html><body style='margin:0;background:linear-gradient(90deg,#c0392b,#2980b9,#27ae60)'>"
        b"<h1 style='font:bold 90px sans-serif;color:#fff;padding:40px'>through the proxy</h1>"
        b"<img src='http://footage.example/img.png' width=300 height=200 style='image-rendering:pixelated'></body></html>")


def solid_png(w, h, rgb):                               # a picture of one colour (a small answer)
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    raw = b"".join(b"\0" + bytes(rgb) * w for _ in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


# a page its scripts build (the Rockstar newswire's way, bug report mwd4we5l): an empty shell whose own script fetches its post's
# text (JSON - 4.5 s late, a slow proxy) and then shows it with its picture and a noisy canvas (a real page's weight)
POST_PX, POST_BG = (255, 120, 0), (190, 230, 255)
POST_PNG = solid_png(600, 300, POST_PX)
POST_JSON = json.dumps({"title": "Grand Theft Auto VI: the new trailer", "body": "Vice City, its beaches and its swamps, and the "
                        "story of Lucia and Jason, two criminals pulled into the biggest job of their lives. " * 5}).encode()
WIRE = (b"<!doctype html><html><head><meta charset='utf-8'><style>html, body { margin: 0; background: #fff; font: 20px Arial, "
        b"sans-serif; } #post { margin: 30px 40px; padding: 20px; background: rgb(190, 230, 255); } #post img { display: block; "
        b"width: 600px; height: 300px; } canvas { display: block; }</style></head><body><div id='app'></div><script>"
        b"fetch('/api/post.json').then(r => r.json()).then(p => {"
        b" const app = document.getElementById('app');"
        b" app.innerHTML = \"<div id='post'><h1></h1><p></p><img src='/post.png'><canvas width='700' height='150'></canvas></div>\";"
        b" app.querySelector('h1').textContent = p.title; app.querySelector('p').textContent = p.body;"
        b" const cv = app.querySelector('canvas'), g = cv.getContext('2d'), im = g.createImageData(cv.width, cv.height);"
        b" for (let i = 0; i < im.data.length; i += 4) { const v = Math.random() * 256 | 0;"
        b" im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }"
        b" g.putImageData(im, 0, 0); });</script></body></html>")


class PA(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"                       # keeps connections alive like a real proxy (HTTP/1.0 closes after each answer,
    #                                                     so a kept-alive 2nd request without the login could never be seen here)

    def log_message(self, *a):
        pass

    def _auth(self):
        ok = self.headers.get("Proxy-Authorization") == GOOD
        AUTH_LOG.append((self.path, ok))
        if not ok:
            self.send_response(407); self.send_header("Proxy-Authenticate", 'Basic realm="zz"'); self.send_header("Content-Length", "0")
            self.end_headers()
        return ok

    def do_GET(self):
        if not self._auth():
            return
        time.sleep(4.5 if self.path.endswith("/api/post.json") else 1 if self.path.endswith("/post.png") else 0)   # (slow)
        body, kind = ((POST_PNG, "image/png") if self.path.endswith("/post.png") else (PNG, "image/png") if self.path.endswith(".png")
                      else (POST_JSON, "application/json") if self.path.endswith("/api/post.json")
                      else (WIRE, "text/html") if self.path.endswith("/wire") else (PAGE, "text/html"))
        self.send_response(200); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def do_CONNECT(self):                               # https through it: logged + refused (offline test)
        if self._auth():
            self.send_response(502); self.send_header("Content-Length", "0"); self.end_headers()


srv2 = ThreadingHTTPServer(("127.0.0.1", 0), PA)
threading.Thread(target=srv2.serve_forever, daemon=True).start()
LOGIN_PROXY = f"http://{USER}:{PASS}@127.0.0.1:{srv2.server_address[1]}"
os.environ[NP.KEY] = LOGIN_PROXY
fl = NP.chrome_flags("http://footage.example/page")
check("login proxy: Chrome gets the local relay, never the address with the login",
      fl and fl[0].startswith("--proxy-server=http://127.0.0.1:") and PASS not in " ".join(fl) and USER not in " ".join(fl))
AUTH_LOG.clear()
s = requests.Session()                                  # keep-alive: the 2nd and 3rd request may ride the same connection
rel = {"http": NP.relay(LOGIN_PROXY), "https": NP.relay(LOGIN_PROXY)}
codes = [s.get(u, proxies=rel, timeout=10).status_code for u in
         ("http://footage.example/page", "http://footage.example/img.png", "http://footage.example/page")]
check(f"login proxy: every request through the relay carries the login (a kept-alive connection too) {codes}",
      codes == [200, 200, 200] and AUTH_LOG and all(ok for _, ok in AUTH_LOG))
exe = (glob.glob(os.path.join(os.path.expanduser("~"), ".cache", "hyperframes", "chrome", "chrome-headless-shell", "*", "*",
                              "chrome-headless-shell*")) or [None])[0]
if exe and os.path.isfile(exe):
    def chrome_shot(flags):
        AUTH_LOG.clear()
        tmp = tempfile.mkdtemp(prefix="zzshot_")
        out = os.path.join(tmp, "s.png")
        try:
            subprocess.run([exe, "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run", *flags,
                            f"--user-data-dir={os.path.join(tmp, 'profile')}", f"--screenshot={out}",
                            "--window-size=800,500", "--virtual-time-budget=4000", "http://footage.example/page"],
                           capture_output=True, timeout=90)
            return (os.path.getsize(out) if os.path.exists(out) else 0), list(AUTH_LOG)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    size, log = chrome_shot(fl)
    check(f"login proxy: a real headless-Chrome screenshot through chrome_flags works ({size} bytes, page + picture with the login)",
          size > 5000 and ("http://footage.example/page", True) in log and ("http://footage.example/img.png", True) in log
          and all(ok for _, ok in log))
    old = [f"--proxy-server={LOGIN_PROXY}"] + fl[1:]    # the flags before the fix: the login inside --proxy-server
    size0, log0 = chrome_shot(old)
    check("login proxy: control - the old flags (login inside --proxy-server) never got an authorised page (the bug)",
          not any(ok for p, ok in log0 if p.endswith("/page")))
    # a page its scripts build, through the login proxy (bug report mwd4we5l, 2026-11-12): the real web_screenshot (DevTools,
    # the relay, the consent hiding) waits until it SHOWS its post - its text and its picture came through the proxy, with the login
    import numpy as np
    from PIL import Image
    from studio import fetch as F
    AUTH_LOG.clear()
    tmp = tempfile.mkdtemp(prefix="zzwire_")
    t0, px, meta = time.time(), {}, None
    try:
        dest = os.path.join(tmp, "wire.png")
        meta = F.web_screenshot("http://footage.example/wire", dest)
        if meta:
            with Image.open(dest) as im:
                a = np.asarray(im.convert("RGB")).astype(int)
            px = {k: int((np.abs(a - np.array(c)).max(axis=2) <= 8).sum()) for k, c in (("post", POST_BG), ("picture", POST_PX))}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    log = list(AUTH_LOG)
    check(f"login proxy: a page its scripts build (its post's text 4.5 s late, then its picture, both through the proxy) - the "
          f"real web_screenshot waits until it shows the post ({'kept' if meta else 'no screenshot'}, post px {px.get('post', 0)}, "
          f"picture px {px.get('picture', 0)}, {time.time() - t0:.1f} s)",
          bool(meta) and px.get("post", 0) > 200000 and px.get("picture", 0) > 150000
          and ("http://footage.example/api/post.json", True) in log and ("http://footage.example/post.png", True) in log
          and all(ok for _, ok in log))
else:
    check("login proxy: no headless Chrome on this PC (npx hyperframes browser ensure) - the real screenshot is skipped", True)
os.environ[NP.KEY] = PROXY

# 3. ON without a proxy: refused (ConnectionError), never the home internet; Chrome screenshots skipped
os.environ.pop(NP.KEY, None)
DIRECT.clear(); SEEN.clear()
err = None
try:
    requests.get("http://footage.example/c.jpg", timeout=5)
except requests.exceptions.ConnectionError as e:
    err = str(e)
check("on, no proxy: the call is refused as a ConnectionError", err and "none is saved" in err)
check("on, no proxy: nothing went out directly", DIRECT == [] and SEEN == [])
check("on, no proxy: chrome_flags = None (the screenshot is skipped)", NP.chrome_flags("https://news.example/") is None)
check("on, no proxy: Gemini still goes (not footage traffic)", NP.web_proxy("https://generativelanguage.googleapis.com/v1") == "")

# 4. the setting's words
for v, want in (("1", True), ("true", True), ("on", True), ("0", False), ("", False), ("no", False)):
    os.environ[NP.WEB] = v
    check(f"web_only({v!r}) == {want}", NP.web_only() is want)

print(f"\n{ok} ok, {bad} failed")
sys.exit(1 if bad else 0)
