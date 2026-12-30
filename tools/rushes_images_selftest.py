"""studio.rushes images + studio.photodl: free-licence photos are downloaded politely and a failed one is never dropped silently.
A local test HTTP server (127.0.0.1 and [::1], temp folders only) - no internet, no Wikimedia, no Flickr.
  .venv\\Scripts\\python.exe tools\\rushes_images_selftest.py        -> "ALL OK (N checks)" or the failed checks (exit 1)
2026-11-08 (a Learjet crash video): `rushes images` sent a bare "Mozilla/5.0", so Wikimedia's upload servers answered HTTP 429 and
Flickr refused; every failed download was dropped without a word and two photo agents fetched 21 of ~70 photos by hand.
1. the User-Agent: the tool's own (name/version + where it lives, no e-mail) on Wikimedia / Flickr / Openverse, the old one elsewhere
2. photodl.get: 429 then 200 (Retry-After in seconds and as a date, honoured; a huge one capped), 503 / 500 with backoff, a 404 asked
   once, a timeout once more, one site paced (AT_ONCE at a time, GAP_S apart), a 429 holds back the site's other URLs (not another
   site's), a site that keeps answering 429 is left alone ("not tried"), a bad URL answered, never raised
   (2026-11-08 review: a site answering 503 to everything was asked 4 times per URL behind site-wide holds - 56 URLs ~31 min): a
   site that keeps answering 503, any 5xx or nothing at all is left alone too, one broken URL never stops its site, a URL's last
   try holds the site for no backoff of ours (the server's own Retry-After still), a 429 / 503 slows the site's pace (capped, eased
   back by every photo) - under a strict limit the photos come with few 429s; plan() says about how long a run takes
3. rushes.images end to end: every failed URL printed with why + in the result + red on the sheet; a re-run fetches only what is
   missing; a second urls.json keeps the first one's index rows; the start line says about how long; one line per URL as it is
   done; a run KILLED midway (a child process, like a console timeout) has printed its photos' lines and put their rows in
   img_index.json, and the next run keeps them
4. fetch.web_image: Wikimedia / Flickr results get the tool's User-Agent, other hosts and the Bing search keep theirs
"""
import contextlib, email.utils, html as _html, http.server, io, json, os, re, shutil, socket, socketserver, subprocess, sys, tempfile, \
    threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
    os.environ.pop(k, None)
os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,::1,localhost"   # never a system proxy for the test server
from PIL import Image  # noqa: E402
from studio import photodl, rushes  # noqa: E402

N, BAD = [0], []


def ok(cond, what):
    N[0] += 1
    if not cond:
        BAD.append(what); print("FAIL", what)
    else:
        print("  ok ", what)


def run(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **k)
    return r, buf.getvalue()


def jpeg(w, h, rgb=(40, 90, 160)):
    buf = io.BytesIO(); Image.new("RGB", (w, h), rgb).save(buf, "JPEG", quality=85); return buf.getvalue()


OK_JPG, SMALL_JPG = jpeg(900, 500), jpeg(400, 300)
LK = threading.Lock()
LOG = []                     # (path, server time the request came in, its User-Agent)
SENT = {}                    # path -> [(status, server time it was answered)]
COUNT = {}                   # path -> requests
FLY = {}                     # route -> [requests being worked on now, the most at once]
MIX, LIMIT, LIMIT_S = [0], [0.0], 0.5    # /mix5xx/'s turn; /limit/'s last free answer and its limit (one photo per 0.5 s)


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        t, p = time.monotonic(), self.path
        with LK:
            n = COUNT[p] = COUNT.get(p, 0) + 1
            LOG.append((p, t, self.headers.get("User-Agent")))
            f = FLY.setdefault(p.split("/")[1], [0, 0]); f[0] += 1; f[1] = max(f[1], f[0])
        self._fly = f
        try:
            self.route(p.split("/")[1], n)
        finally:
            self._done()

    def _done(self):
        if self._fly:
            with LK:
                self._fly[0] -= 1
            self._fly = None

    def send(self, code, body=b"", ctype="image/jpeg", hdrs=()):
        self._done()                                    # (worked on until the answer goes out)
        self.send_response(code)
        self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        for k, v in hdrs:
            self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
        with LK:
            SENT.setdefault(self.path, []).append((code, time.monotonic()))

    def route(self, kind, n):
        if kind == "ok":
            return self.send(200, OK_JPG)
        if kind == "small":
            return self.send(200, SMALL_JPG)
        if kind == "html":
            return self.send(200, b"<html><body>no picture here</body></html>", "text/html; charset=utf-8")
        if kind == "404":
            return self.send(404, b"gone", "text/plain")
        if kind == "500":
            return self.send(500, b"boom", "text/plain")
        if kind == "always429":
            return self.send(429, b"slow down", "text/plain")
        if kind == "ra1":                               # 429 + Retry-After: 1, then the photo
            return self.send(429, b"", "text/plain", [("Retry-After", "1")]) if n == 1 else self.send(200, OK_JPG)
        if kind == "ra2":                               # 429 + Retry-After: 2, then the photo (the hold test)
            return self.send(429, b"", "text/plain", [("Retry-After", "2")]) if n == 1 else self.send(200, OK_JPG)
        if kind == "radate":                            # 429 + Retry-After as an HTTP date ~2 s ahead, then the photo
            return (self.send(429, b"", "text/plain", [("Retry-After", email.utils.formatdate(time.time() + 2, usegmt=True))])
                    if n == 1 else self.send(200, OK_JPG))
        if kind == "rahuge":                            # 429 + Retry-After: 3600, then the photo
            return self.send(429, b"", "text/plain", [("Retry-After", "3600")]) if n == 1 else self.send(200, OK_JPG)
        if kind == "503x2":
            return self.send(503, b"busy", "text/plain") if n <= 2 else self.send(200, OK_JPG)
        if kind == "slow":
            time.sleep(1.2)
            return self.send(200, OK_JPG)
        if kind == "hold":
            time.sleep(0.3)
            return self.send(200, OK_JPG)
        if kind == "always503":                         # a site in an outage (or behind a bot wall): 503 to everything
            return self.send(503, b"busy", "text/plain")
        if kind == "mix5xx":                            # 500, 502, 504 in turn (one counter for the whole route)
            with LK:
                MIX[0] += 1; code = (500, 502, 504)[MIX[0] % 3]
            return self.send(code, b"err", "text/plain")
        if kind == "ra1always":                         # 429 + Retry-After: 1, every time
            return self.send(429, b"", "text/plain", [("Retry-After", "1")])
        if kind == "limit":                             # a strict limit: one photo per LIMIT_S, else 429 (no Retry-After)
            with LK:
                now = time.monotonic(); free = now - LIMIT[0] >= LIMIT_S
                if free:
                    LIMIT[0] = now
            return self.send(200, OK_JPG) if free else self.send(429, b"slow down", "text/plain")
        if kind == "stall":                             # the first request hangs (the run gets killed meanwhile), later ones answer
            if n == 1:
                time.sleep(15)
            return self.send(200, OK_JPG)
        return self.send(404, b"?", "text/plain")


class Srv(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):  # a client that timed out and left: no traceback
        pass


class Srv6(Srv):
    address_family = socket.AF_INET6

    def server_bind(self):
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)   # [::1] and 127.0.0.1 on one port
        super().server_bind()


try:
    SRV, V6 = Srv6(("::", 0), H), True
except (OSError, AttributeError, ValueError):
    SRV, V6 = Srv(("127.0.0.1", 0), H), False
PORT = SRV.server_address[1]
threading.Thread(target=SRV.serve_forever, daemon=True).start()
B4, B6 = f"http://127.0.0.1:{PORT}", f"http://[::1]:{PORT}"
SITE4 = "127.0.0.1"

TMP = tempfile.mkdtemp(prefix="rushes_images_selftest_")
rushes.ROOT = TMP
_CONST = {k: getattr(photodl, k) for k in ("GAP_S", "AT_ONCE", "TRIES", "NET_TRIES", "BACKOFF_S", "RETRY_AFTER_MAX_S", "STRIKES",
                                            "OFF_S", "FREE_SITES", "ROOT", "SLOW_MAX", "EASE")}
photodl.GAP_S, photodl.AT_ONCE, photodl.TRIES, photodl.NET_TRIES = 0.15, 2, 4, 2
photodl.BACKOFF_S, photodl.RETRY_AFTER_MAX_S, photodl.STRIKES, photodl.OFF_S = 0.2, 1.6, 6, 60.0   # (STRIKES > one URL's failures,
#                                                                         as shipped: TRIES + NET_TRIES - 1 = 5)
photodl.FREE_SITES = _CONST["FREE_SITES"] + (SITE4, "::1")     # the test server counts as a free-licence photo site
photodl.reset()


def times(path):
    return [t for p, t, _ in LOG if p == path]


def answered(path, code):
    return [t for c, t in SENT.get(path, []) if c == code]


try:
    # ============================================================== 1. the User-Agent
    print("1. the User-Agent: the tool's own on Wikimedia / Flickr / Openverse, the old one elsewhere:")
    UA = photodl.UA
    ok(re.fullmatch(r"AutoBRollStudio/(\d{4}\.\d{2}\.\d{2}|1\.0) \(\+https://github\.com/example-owner/example-project\)", UA)
       and "@" not in UA and "Mozilla" not in UA, f"UA = name/version + where the tool lives, no e-mail, no browser disguise: {UA!r}")
    free = ["https://upload.wikimedia.org/wikipedia/commons/6/67/Scrolling_on_phone.jpg",
            "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/14/N722BD.jpg/3840px-N722BD.jpg",
            "https://commons.wikimedia.org/w/api.php", "https://en.wikipedia.org/wiki/Learjet_60",
            "https://live.staticflickr.com/6039/6280037291_c58f775a33_h.jpg", "https://farm66.staticflickr.com/1/2_b.jpg",
            "https://www.flickr.com/photos/62693815@N03/6280037291", "https://api.openverse.org/v1/images/"]
    other = ["https://www.bing.com/images/search?q=x", "https://example.com/learjet.jpg", "https://notwikimedia.org/a.jpg",
             "https://upload.wikimedia.org.evil.example/a.jpg", "https://www.ntsb.gov/a.jpg", "not a url", None]
    photodl.FREE_SITES = _CONST["FREE_SITES"]
    ok(all(photodl.ua_for(u) == UA for u in free), "Wikimedia upload / thumb / commons, Wikipedia, Flickr (live / farm / www), "
                                                   "Openverse -> the tool's User-Agent")
    ok(all(photodl.ua_for(u) == "Mozilla/5.0" for u in other), "Bing, any other host, a look-alike host, a bad URL -> the old "
                                                               "'Mozilla/5.0' (a site serving only browsers keeps working)")
    photodl.FREE_SITES = _CONST["FREE_SITES"] + (SITE4, "::1")
    ok(photodl.site("https://upload.wikimedia.org/x") == photodl.site("https://thumb.wikimedia.org/y") == "wikimedia.org"
       and photodl.site(B4 + "/x") == SITE4 and photodl.site(B6 + "/x") == "::1",
       "one site for Wikimedia's upload. and thumb. hosts (they share a limit); an IP stays whole")
    R = type("R", (), {})

    def ra(v):
        r = R(); r.headers = {} if v is None else {"Retry-After": v}; return photodl.retry_after(r)
    d2 = ra(email.utils.formatdate(time.time() + 2, usegmt=True))
    d0 = ra(email.utils.formatdate(time.time() + 3, usegmt=False).rsplit(" ", 1)[0] + " -0000")
    ok(ra("7") == 7.0 and ra("1.5") == 1.5 and d2 is not None and 0.5 <= d2 <= 2.5 and d0 is not None and 0 <= d0 <= 4
       and ra(email.utils.formatdate(time.time() - 60, usegmt=True)) == 0.0 and ra("soon") is None and ra(None) is None,
       f"Retry-After: seconds, an HTTP date ({d2:.2f} s), a '-0000' date, a past date = 0, nonsense / none = None")
    wn = os.path.join(TMP, "wn", "library"); os.makedirs(wn)
    photodl.ROOT = os.path.join(TMP, "wn")
    v_none = photodl._version()
    json.dump([{"id": "b", "date": "2026-11-02"}, {"id": "a", "date": "2026-11-09"}], open(os.path.join(wn, "whatsnew.json"), "w"))
    v_max = photodl._version()
    photodl.ROOT = _CONST["ROOT"]
    ok(v_none == "1.0" and v_max == "2026.11.09", f"the version = the newest release's date ({v_max}; a major release on top of "
                                                  f"a newer fix counts the newer date), 1.0 without whatsnew.json ({v_none})")

    # ============================================================== 2. photodl.get
    print("2. photodl.get against the local test server:")
    t0 = time.monotonic()
    r, why = photodl.get(B4 + "/ra1/a.jpg")
    tt = times("/ra1/a.jpg")
    ok(r is not None and why is None and r.content == OK_JPG and len(tt) == 2 and 0.95 <= tt[1] - answered("/ra1/a.jpg", 429)[0] < 2.2,
       f"429 + Retry-After: 1, then the photo: asked again after {tt[1] - answered('/ra1/a.jpg', 429)[0]:.2f} s (honoured)"
       if len(tt) == 2 else f"429 then 200: {len(tt)} requests, {why}")
    ok({ua for p, _, ua in LOG if p == "/ra1/a.jpg"} == {UA}, "every request to a free-licence site carried the tool's User-Agent")
    r, why = photodl.get(B4 + "/radate/a.jpg")
    tt = times("/radate/a.jpg")
    gap = tt[1] - answered("/radate/a.jpg", 429)[0] if len(tt) == 2 else -1
    ok(r is not None and len(tt) == 2 and 0.9 <= gap <= 2.3, f"429 + Retry-After as an HTTP date (~2 s ahead): asked again after "
                                                             f"{gap:.2f} s, then the photo")
    r, why = photodl.get(B4 + "/rahuge/a.jpg")
    tt = times("/rahuge/a.jpg")
    gap = tt[1] - answered("/rahuge/a.jpg", 429)[0] if len(tt) == 2 else -1
    ok(r is not None and len(tt) == 2 and 1.5 <= gap < 3.0, f"429 + Retry-After: 3600: waited the cap ({gap:.2f} s, cap "
                                                            f"{photodl.RETRY_AFTER_MAX_S} s), never an hour")
    photodl.reset()                                     # (the 429s above slowed this site's pace: a fresh one for the backoff)
    r, why = photodl.get(B4 + "/503x2/a.jpg")
    tt = times("/503x2/a.jpg")
    g1, g2 = (tt[1] - tt[0], tt[2] - tt[1]) if len(tt) == 3 else (-1, -1)
    ok(r is not None and len(tt) == 3 and 0.18 <= g1 < 1.0 and 0.38 <= g2 < 1.6,
       f"503, 503, then the photo: backoff {g1:.2f} s (base {photodl.BACKOFF_S} s), then {g2:.2f} s (2x)")
    r, why = photodl.get(B4 + "/404/a.jpg")
    ok(r is None and why == "HTTP 404 Not Found" and COUNT.get("/404/a.jpg") == 1, f"a permanent 404: '{why}', asked once (never again)")
    r, why = photodl.get(B4 + "/500/a.jpg")
    ok(r is None and why == "HTTP 500 Internal Server Error after 4 tries" and COUNT.get("/500/a.jpg") == 4,
       f"a 500 every time: '{why}' ({COUNT.get('/500/a.jpg')} requests = TRIES)")
    ok(photodl._state(SITE4)["strikes"] == 4 and photodl._state(SITE4)["off"] == 0.0,
       "one broken URL (4 x 500: STRIKES is more than one URL's failures) never leaves its site alone")
    r, why = photodl.get(B4 + "/ok/after500.jpg")
    ok(r is not None and photodl._state(SITE4)["strikes"] == 0, "  ... the site's next URL downloads, and its photo clears the strikes")
    r, why = photodl.get(B4 + "/slow/a.jpg", timeout=0.4)
    ok(r is None and why == "no answer after 2 tries (ReadTimeout)" and COUNT.get("/slow/a.jpg") == 2,
       f"no answer in time: '{why}' ({COUNT.get('/slow/a.jpg')} requests)")
    r, why = photodl.get("not-a-url/a.jpg")
    r2, why2 = photodl.get(None)
    ok(r is None and r2 is None and why.startswith("MissingSchema") and why2, f"a bad URL is answered, never raised: '{why[:60]}'")

    print("   pace: 6 photos from one site at once:")
    photodl.reset()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex:
        out = list(ex.map(lambda n: photodl.get(B4 + f"/hold/p{n}.jpg"), range(6)))
    starts = sorted(t for p, t, _ in LOG if p.startswith("/hold/p"))
    gaps = [b - a for a, b in zip(starts, starts[1:])]
    ok(all(r is not None for r, _ in out) and len(starts) == 6 and FLY["hold"][1] <= photodl.AT_ONCE and min(gaps) >= photodl.GAP_S * 0.6,
       f"all 6 came, at most {photodl.AT_ONCE} at a time (seen {FLY['hold'][1]}), starts >= {photodl.GAP_S} s apart "
       f"(smallest {min(gaps):.2f} s)")

    print("   a 429 holds back the other URLs of its site:")
    photodl.reset()
    th = threading.Thread(target=photodl.get, args=(B4 + "/ra2/h.jpg",)); th.start()
    t_end = time.monotonic() + 5
    while not answered("/ra2/h.jpg", 429) and time.monotonic() < t_end:
        time.sleep(0.01)
    time.sleep(0.25)
    if V6:
        r6, _ = photodl.get(B6 + "/ok/other_site.jpg")      # another site: not held
        t6 = times("/ok/other_site.jpg")
    r, why = photodl.get(B4 + "/ok/held.jpg")
    th.join()
    t429 = answered("/ra2/h.jpg", 429)[0]
    th_ = times("/ok/held.jpg")
    hold = min(2.0, photodl.RETRY_AFTER_MAX_S)
    ok(r is not None and th_ and th_[0] - t429 >= hold - 0.1, f"another URL of the same site waited for the hold ({th_[0] - t429:.2f} s "
                                                              f"after the 429: Retry-After 2, cap {photodl.RETRY_AFTER_MAX_S} s)"
                                                              if th_ else "no request")
    if V6:
        ok(r6 is not None and t6 and t6[0] - t429 < hold - 0.3, f"a URL of ANOTHER site ([::1]) was not held ({t6[0] - t429:.2f} s after the "
                                                         f"429)" if t6 else "no request")
    else:
        print("  --  no IPv6 on this PC: the other-site check is done on the sites' own state")
        ok(photodl._state("::1") is not photodl._state(SITE4), "every site keeps its own pace / holds")

    print("   a site that keeps answering 429 is left alone:")
    photodl.reset()
    photodl.STRIKES = 3                                 # (here one URL's 429s are enough: 3 < TRIES)
    r, why = photodl.get(B4 + "/always429/s1.jpg")
    ok(r is None and re.fullmatch(r"HTTP 429 Too Many Requests after 3 tries - 127\.0\.0\.1 is left alone until \d\d:\d\d", why or "")
       and COUNT.get("/always429/s1.jpg") == 3, f"STRIKES (3) 429s in a row: '{why}'")
    r, why = photodl.get(B4 + "/ok/s2.jpg")
    ok(r is None and (why or "").startswith("not tried: 127.0.0.1 answered HTTP 429 (too many requests) 3 times in a row - it is left "
                                           "alone until ") and not COUNT.get("/ok/s2.jpg"),
       f"its next URL comes back at once, no request: '{why}'")
    if V6:
        r, _ = photodl.get(B6 + "/ok/s3.jpg")
        ok(r is not None, "another site ([::1]) still downloads meanwhile")
    photodl.reset()
    r, why = photodl.get(B4 + "/ra1/s4.jpg")
    ok(r is not None and photodl._state(SITE4)["strikes"] == 0, "a photo that comes after a 429 sets the site's strikes back to 0")
    photodl.STRIKES = 6

    print("   a site that keeps failing - 503, any 5xx, no answer - is left alone like a 429 streak (rushes' 8 threads, 12 URLs):")

    def burst(route, n=12, **kw):
        """n URLs of one route through 8 threads (as rushes images runs them) -> (answers, requests the server saw, seconds)"""
        photodl.reset()
        c0, t0 = sum(v for p, v in COUNT.items() if p.startswith(f"/{route}/")), time.monotonic()
        with ThreadPoolExecutor(8) as ex:
            got = list(ex.map(lambda k: photodl.get(B4 + f"/{route}/b{k}.jpg", **kw), range(n)))
        return got, sum(v for p, v in COUNT.items() if p.startswith(f"/{route}/")) - c0, time.monotonic() - t0
    alone_rx = r" - 127\.0\.0\.1 is left alone until \d\d:\d\d"           # (a URL that was tried)
    off_rx = r" - it is left alone until \d\d:\d\d"                         # (the "not tried" line)
    most = photodl.STRIKES + photodl.AT_ONCE                # (the streak's last answer + the requests already on their way)
    out, reqs, dt = burst("always503")
    nt = [w for _, w in out if w.startswith("not tried: ")]
    ok(all(r is None for r, _ in out) and reqs <= most and len(nt) >= 12 - most and dt < 6
       and len(set(nt)) == 1 and re.fullmatch(r"not tried: 127\.0\.0\.1 answered HTTP 503 \(service unavailable\) 6 times in a row"
                                               + off_rx, nt[0])
       and all(re.fullmatch(r"HTTP 503 Service Unavailable after \d tr(?:y|ies)(?:" + alone_rx + ")?", w) for _, w in out if w not in nt),
       f"a site answering 503 to everything: {reqs} requests in {dt:.1f} s (was 12 x {photodl.TRIES} = 48 behind site-wide holds), "
       f"then left alone - {len(nt)} URLs at once: '{nt[0] if nt else '-'}'")
    out, reqs, dt = burst("mix5xx")
    nt = [w for _, w in out if w.startswith("not tried: ")]
    ok(all(r is None for r, _ in out) and reqs <= most and len(nt) >= 12 - most and len(set(nt)) == 1
       and re.fullmatch(r"not tried: 127\.0\.0\.1 failed 6 times in a row \(HTTP 50[024] x\d(?:, HTTP 50[024] x\d)+\)" + off_rx, nt[0]),
       f"500 / 502 / 504 in turn: {reqs} requests, then left alone: '{nt[0] if nt else '-'}'")
    out, reqs, dt = burst("slow", timeout=0.3)
    nt = [w for _, w in out if w.startswith("not tried: ")]
    ok(all(r is None for r, _ in out) and reqs <= most and len(nt) >= 12 - most and dt < 5
       and len(set(nt)) == 1 and re.fullmatch(r"not tried: 127\.0\.0\.1 did not answer 6 times in a row \(a timeout / a lost "
                                               r"connection\)" + off_rx, nt[0]),
       f"a site that never answers in time: {reqs} requests in {dt:.1f} s, then left alone: '{nt[0] if nt else '-'}'")

    print("   a URL's LAST try holds its site for no backoff of ours (no try follows) - the server's own Retry-After still:")
    photodl.reset(); photodl.SLOW_MAX = 1.0             # (the pace's slow-down off here: only the holds are measured)
    r, why = photodl.get(B4 + "/always503/last.jpg")
    t_last = answered("/always503/last.jpg", 503)[-1]
    r2, _ = photodl.get(B4 + "/ok/after_last.jpg")
    gap = times("/ok/after_last.jpg")[0] - t_last
    ok(r is None and why == "HTTP 503 Service Unavailable after 4 tries" and COUNT.get("/always503/last.jpg") == 4 and r2 is not None
       and gap < 0.5, f"4 x 503: '{why}' - the site's next URL went {gap:.2f} s after the last 503 (the old last-try hold: BACKOFF_S x 8 "
                      f"= {photodl.BACKOFF_S * 8:g} s+, capped at {photodl.RETRY_AFTER_MAX_S:g} s)")
    photodl.reset(); photodl.TRIES = 2
    r, why = photodl.get(B4 + "/ra1always/last.jpg")
    t_last = answered("/ra1always/last.jpg", 429)[-1]
    r2, _ = photodl.get(B4 + "/ok/after_ra.jpg")
    gap = times("/ok/after_ra.jpg")[0] - t_last
    photodl.TRIES, photodl.SLOW_MAX = 4, _CONST["SLOW_MAX"]
    ok(r is None and why == "HTTP 429 Too Many Requests after 2 tries (Retry-After 1 s)" and r2 is not None and 0.9 <= gap < 1.8,
       f"the last try's own Retry-After (1 s) still holds the site: its next URL went {gap:.2f} s after it")

    print("   a 'slow down' (429 / 503) slows its site's pace - capped, and every photo eases it back:")
    photodl.reset()
    r, _ = photodl.get(B4 + "/ra1/slow1.jpg")             # 429 (Retry-After 1), then the photo
    sl = photodl._state(SITE4)["slow"]
    photodl.get(B4 + "/ok/slow2.jpg"); photodl.get(B4 + "/ok/slow3.jpg")
    g23 = times("/ok/slow3.jpg")[0] - times("/ok/slow2.jpg")[0]
    ok(r is not None and abs(sl - 2 * photodl.EASE) < 1e-9 and g23 >= photodl.GAP_S * 2 * photodl.EASE - 0.02,
       f"one 429: the site's gap doubled, then 5 % back per photo ({sl:.2f} x GAP_S); the next two starts {g23:.2f} s apart "
       f"(GAP_S alone: {photodl.GAP_S:g} s)")
    photodl._state(SITE4)["slow"] = 6.0
    r, _ = photodl.get(B4 + "/503x2/cap.jpg")             # 503, 503, then the photo
    ok(r is not None and abs(photodl._state(SITE4)["slow"] - photodl.SLOW_MAX * photodl.EASE) < 1e-9,
       f"never slower than SLOW_MAX ({photodl.SLOW_MAX:g} x GAP_S) - 6 x, two 503s, a photo: {photodl._state(SITE4)['slow']:.2f} x")
    photodl.reset(); LIMIT[0] = 0.0
    with ThreadPoolExecutor(8) as ex:
        out = list(ex.map(lambda k: photodl.get(B4 + f"/limit/l{k}.jpg"), range(10)))
    n429 = sum(1 for p, lst in SENT.items() if p.startswith("/limit/") for c, _ in lst if c == 429)
    ok(all(r is not None for r, _ in out) and n429 <= 6, f"a strict limit (one photo per {LIMIT_S:g} s, else 429; GAP_S {photodl.GAP_S:g} s): "
                                                         f"all 10 photos came with {n429} 429s (a fixed pace: about every 2nd request)")
    g, a = photodl.GAP_S, photodl.AT_ONCE
    photodl.GAP_S, photodl.AT_ONCE = _CONST["GAP_S"], _CONST["AT_ONCE"]
    wm = [f"https://upload.wikimedia.org/w/{k}.jpg" for k in range(40)] + [f"https://thumb.wikimedia.org/w/{k}.jpg" for k in range(16)]
    est, by = photodl.plan(wm)
    est2, by2 = photodl.plan(wm[:8] + [f"https://live.staticflickr.com/{k}_h.jpg" for k in range(8)])
    photodl.GAP_S, photodl.AT_ONCE = g, a
    ok(by == {"wikimedia.org": 56} and 30 <= est <= 40 and by2 == {"wikimedia.org": 8, "staticflickr.com": 8} and est2 < est / 3,
       f"plan(): 56 Wikimedia URLs (upload. + thumb.: one site) = about {est:.0f} s at the shipped pace; 8 + 8 on two sites "
       f"about {est2:.0f} s (each site paced on its own)")

    print("   the old User-Agent where the site is not a free-licence photo site:")
    photodl.FREE_SITES = _CONST["FREE_SITES"]
    r, _ = photodl.get(B4 + "/ok/plain.jpg")
    ok(r is not None and [ua for p, _, ua in LOG if p == "/ok/plain.jpg"] == ["Mozilla/5.0"], "any other host: 'Mozilla/5.0' as before")
    photodl.FREE_SITES = _CONST["FREE_SITES"] + (SITE4, "::1")

    # ============================================================== 3. rushes.images end to end
    print("3. rushes images: every URL that did not make it is printed, returned and red on the sheet:")
    photodl.reset()
    SLUG = "ri"; POOL = os.path.join(TMP, "projects", SLUG, "pool")
    U1 = {"ok": [B4 + "/ok/i1.jpg", B4 + "/ra1/i2.jpg"], "bad": [B4 + "/404/i3.jpg", B4 + "/small/i4.jpg"],
          "odd": [B4 + "/html/i5.jpg", B4 + "/500/i6.jpg"], "str": B4 + "/ok/i7.jpg"}
    uj = os.path.join(TMP, "urls1.json"); json.dump(U1, open(uj, "w", encoding="utf-8"))
    n0 = len(LOG)
    res, out = run(rushes.images, SLUG, uj)
    print("  ---- images:\n" + "\n".join("     " + l for l in out.strip().splitlines()))
    files = sorted(r[2] for r in res["images"])
    why = {f"{f['group']}_{f['n']}": f["why"] for f in res["failed"]}
    ok(files == ["ok_0.jpg", "ok_1.jpg", "str_0.jpg"], f"the 3 photos landed (a 429 then 200 too; a bare string = one URL): {files}")
    ok(why == {"bad_0": "HTTP 404 Not Found", "bad_1": "too small: 400x300 (needs at least 700 px wide)",
               "odd_0": f"not a picture (text/html, 41 bytes)", "odd_1": "HTTP 500 Internal Server Error after 4 tries"},
       f"the result names every URL that did not make it, with why: {why}")
    ok(all(f["url"] in out and f"{f['group']}_{f['n']}.jpg: {f['why']}" in out for f in res["failed"])
       and "3 of 7 images ->" in out and "[rushes] 4 of 7 URL(s) did NOT make it" in out,
       "the output prints each failed URL with its reason (never silent) and '3 of 7 images'")
    ok(all(os.path.exists(os.path.join(POOL, f)) for f in files)
       and not any(os.path.exists(os.path.join(POOL, f"{g}.jpg")) for g in why), "pool/ holds the 3 photos, none of the failed ones")
    idx = json.load(open(os.path.join(POOL, "img_index.json"), encoding="utf-8"))
    ok(sorted((r[2], r[4]) for r in idx) == [("ok_0.jpg", U1["ok"][0]), ("ok_1.jpg", U1["ok"][1]), ("str_0.jpg", U1["str"])],
       "img_index.json: the 3 photos with their URLs (place() reads them)")
    ok({ua for p, _, ua in LOG[n0:]} == {UA}, "every download of the run carried the tool's User-Agent")
    ok(COUNT.get("/ra1/i2.jpg") == 2 and COUNT.get("/404/i3.jpg") == 1 and COUNT.get("/500/i6.jpg") == 4,
       "the 429 asked again once, the 404 once only, the 500 TRIES times")
    sh = Image.open(res["sheet"]).convert("RGB")
    px, px_ok = sh.getpixel((250, 170 + 15)), sh.getpixel((250, 14 + 60))
    ok(px[0] > 150 and px[0] > px[1] + 60 and not (px_ok[0] > 150 and px_ok[0] > px_ok[1] + 60),
       f"the sheet: a red cell where bad_0 failed {px}, the photo's cell is not red {px_ok}")
    first = out.splitlines()[0]
    ok(first.startswith("[rushes] 7 photo URL(s) - 7 to fetch from 1 site(s) (127.0.0.1 7): about ") and " s while no site asks to "
       "slow down" in first and "a stopped run keeps what landed" in first,
       f"the start line: how many URLs on how many sites, about how long - '{first[:96]} ...'")
    each = [l for l in out.splitlines() if re.match(r"\s+\[\d+/7\] ", l)]
    names = sorted(re.match(r"\s+\[\d+/7\] (\S+)", l).group(1) for l in each)
    ok(len(each) == 7 and names == sorted(f"{k}_{i}.jpg" for k, v in U1.items() for i in range(len(v) if isinstance(v, list) else 1))
       and sorted(int(re.match(r"\s+\[(\d+)/7\]", l).group(1)) for l in each) == list(range(1, 8))
       and all(f"{f['group']}_{f['n']}.jpg did NOT make it: {f['why']}\n        {f['url']}" in out for f in res["failed"])
       and all(f"{f} 900x500" in out for f in files) and out.index(each[-1]) < out.index("3 of 7 images ->"),
       "one line per URL as it is done ([1/7] .. [7/7], before the summary): its size, or 'did NOT make it' with why + its URL")

    print("   the same command again: only the missing ones are asked for:")
    c0 = dict(COUNT)
    res2, out2 = run(rushes.images, SLUG, uj)
    ok(res2["kept"] == 3 and all(COUNT.get(p) == c0.get(p) for p in ("/ok/i1.jpg", "/ra1/i2.jpg", "/ok/i7.jpg"))
       and COUNT.get("/404/i3.jpg") == 2 and COUNT.get("/500/i6.jpg") == 8 and len(res2["failed"]) == 4
       and "3 already in pool/ from an earlier run, not fetched again" in out2,
       "the 3 photos in pool/ were kept (no request), the 4 failed ones asked again (and printed again)")
    ok(out2.splitlines()[0].startswith("[rushes] 7 photo URL(s), 3 of them already in pool/ - 4 to fetch from 1 site(s)")
       and sum(l.endswith("900x500 - already in pool/ from an earlier run, kept") for l in out2.splitlines()) == 3,
       "  ... its start line leaves the 3 in pool/ out of the estimate, and each kept photo says so on its own line")
    print("   a second urls.json:")
    U2 = {"more": [B4 + "/ok/j1.jpg"], "str": [B4 + "/ok/j2.jpg"], "ok": [B4 + "/404/j3.jpg"]}
    uj2 = os.path.join(TMP, "urls2.json"); json.dump(U2, open(uj2, "w", encoding="utf-8"))
    res3, out3 = run(rushes.images, SLUG, uj2)
    idx = {r[2]: r[4] for r in json.load(open(os.path.join(POOL, "img_index.json"), encoding="utf-8"))}
    ok(idx == {"ok_0.jpg": U1["ok"][0], "ok_1.jpg": U1["ok"][1], "str_0.jpg": U2["str"][0], "more_0.jpg": U2["more"][0]},
       "img_index.json keeps the first urls.json's rows and adds the new photo; a NEW url for str_0 is fetched (not kept) "
       "and its row has that url")
    ok("ok_0.jpg: HTTP 404 Not Found (a pool/ok_0.jpg from before is still there - not from this run)" in out3,
       "a failed URL whose file name is in pool/ from before says so")
    ip = os.path.join(POOL, "img_index.json")
    rows_ok = json.load(open(ip, encoding="utf-8"))
    json.dump(rows_ok + [["x", 0, ["odd"], [1, 1], "u"], "junk", {"a": 1}, ["y", 0, "y_0.jpg", [900, 500], None]], open(ip, "w"))
    res5, out5 = run(rushes.images, SLUG, uj2)
    files_of = lambda rows: sorted(tuple(r[:3]) for r in rows)
    ok(res5["kept"] == 2 and files_of(json.load(open(ip, encoding="utf-8"))) == files_of(rows_ok),
       "an img_index.json with odd rows: the run still works, the odd rows are dropped")
    e = os.path.join(TMP, "empty.json"); json.dump({}, open(e, "w"))
    res4, out4 = run(rushes.images, SLUG, e)
    ok(res4 == {"images": [], "failed": [], "kept": 0, "sheet": None} and "no URLs in" in out4, "an empty urls.json says so")

    print("   a run STOPPED midway (its process killed, like a console's 2-min timeout) keeps what landed:")
    photodl.reset()
    SL2 = "rk"; POOL2 = os.path.join(TMP, "projects", SL2, "pool")
    U3 = {"k": [B4 + "/ok/k0.jpg", B4 + "/ok/k1.jpg", B4 + "/stall/k2.jpg", B4 + "/ok/k3.jpg"]}
    uj3 = os.path.join(TMP, "urls3.json"); json.dump(U3, open(uj3, "w", encoding="utf-8"))
    boot = ("import sys; sys.path.insert(0, sys.argv[1]); from studio import photodl, rushes; rushes.ROOT = sys.argv[2]; "
            "photodl.GAP_S = 0.15; photodl.FREE_SITES += ('127.0.0.1',); rushes.images(sys.argv[3], sys.argv[4])")
    child = subprocess.Popen([sys.executable, "-c", boot, ROOT, TMP, SL2, uj3], cwd=ROOT, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                             env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    seen = []
    reader = threading.Thread(target=lambda: [seen.append(l.rstrip("\n")) for l in child.stdout], daemon=True)
    reader.start()
    landed = lambda: [l for l in list(seen) if re.fullmatch(r"\s+\[\d/4\] k_[013]\.jpg 900x500", l)]
    t_end = time.monotonic() + 60
    while len(landed()) < 3 and child.poll() is None and time.monotonic() < t_end:
        time.sleep(0.05)
    alive = child.poll() is None
    try:
        mid = json.load(open(os.path.join(POOL2, "img_index.json"), encoding="utf-8"))
    except (OSError, ValueError):
        mid = []
    child.kill(); child.wait(10); reader.join(5)
    ok(alive and sorted((r[2], r[4]) for r in mid) == sorted((f"k_{i}.jpg", U3["k"][i]) for i in (0, 1, 3)),
       f"while one photo still hangs, the 3 that landed are in img_index.json with their URLs ({len(mid)} rows) - then it is killed")
    ok(any(l.startswith("[rushes] 4 photo URL(s) - 4 to fetch from 1 site(s)") for l in seen) and len(landed()) == 3
       and not any("of 4 images" in l for l in seen),
       "  ... the killed run had printed its start line and one line per photo that landed (no summary: it never ended)"
       + ("" if seen else f" - its output: {seen}"))
    c_k = {p: COUNT.get(p, 0) for p in ("/ok/k0.jpg", "/ok/k1.jpg", "/ok/k3.jpg", "/stall/k2.jpg")}
    res6, out6 = run(rushes.images, SL2, uj3)
    ok(res6["kept"] == 3 and len(res6["images"]) == 4 and not res6["failed"] and "4 of 4 images" in out6
       and all(COUNT.get(p, 0) == c_k[p] for p in c_k if p.startswith("/ok/")) and COUNT.get("/stall/k2.jpg", 0) == c_k["/stall/k2.jpg"] + 1,
       "the same command again: the killed run's 3 photos are kept (no request), only the one that hung is fetched - 4 of 4")

    # ============================================================== 4. fetch.web_image
    print("4. fetch.web_image: the User-Agent per host:")
    from studio import fetch
    import numpy as np
    buf = io.BytesIO(); Image.fromarray((np.random.rand(900, 1400, 3) * 255).astype("uint8")).save(buf, "JPEG", quality=90)
    photodl.FREE_SITES = _CONST["FREE_SITES"]
    SEEN = []

    class _R:
        def __init__(self, code=200, text="", content=b""):
            self.status_code, self.text, self.content = code, text, content
    hits = [("Business jet on a runway", "https://commons.wikimedia.org/wiki/File:Jet.jpg",
             "https://upload.wikimedia.org/wikipedia/commons/a/ab/Business_jet_on_a_runway.jpg"),
            ("Business jet on a runway", "https://www.flickr.com/photos/x/1", "https://live.staticflickr.com/1/1_h.jpg"),
            ("Business jet on a runway", "https://example.com/jets", "https://example.com/business-jet-runway.jpg")]
    pg = "".join('<a m="%s"></a>' % _html.escape(json.dumps({"murl": u, "t": t, "purl": p}), quote=True) for t, p, u in hits)

    def fake_get(url, params=None, headers=None, timeout=None):
        SEEN.append((url, (headers or {}).get("User-Agent")))
        if "bing.com" in url:
            return _R(text=pg)
        return _R(content=buf.getvalue()) if "example.com" in url else _R(404)
    _get, _gap = fetch.requests.get, fetch.BING_GAP_S
    fetch.requests.get, fetch.BING_GAP_S = fake_get, 0
    fetch._BING["cache"].clear()
    try:
        m = fetch.web_image("business jet on a runway", os.path.join(TMP, "w.jpg"), line=None)
    finally:
        fetch.requests.get, fetch.BING_GAP_S = _get, _gap
    ua = dict(SEEN)
    ok(m and m["url"] == hits[2][2], f"web_image took the third result (the first two answered 404): {m and m['url']}")
    ok(ua.get(hits[0][2]) == UA and ua.get(hits[1][2]) == UA, "the Wikimedia and the Flickr result were asked with the tool's UA")
    ok(ua.get(hits[2][2]) == "Mozilla/5.0" and "Chrome/" in next(v for u, v in SEEN if "bing.com" in u),
       "another host keeps 'Mozilla/5.0', the Bing search its browser User-Agent (unchanged)")
finally:
    for k, v in _CONST.items():
        setattr(photodl, k, v)
    photodl.reset()
    SRV.shutdown()
    shutil.rmtree(TMP, ignore_errors=True)

print(f"\n{'ALL OK' if not BAD else 'FAILED'} ({N[0]} checks{', ' + str(len(BAD)) + ' failed' if BAD else ''})")
sys.exit(1 if BAD else 0)
