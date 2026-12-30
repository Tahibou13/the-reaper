"""HTTP guard (security report 1: H-03, L-01, L-02, M-02 - 2026-11-22): what the studio answers to another web site, to an id that
is a network share path (%5C), to a *.localhost name, and the headers on every answer. In-process only: Flask's test client on
app.server's own app - no studio starts, no window opens, nothing reaches the network (socket connects are refused); every file it
serves is a fake in a temp folder, and every file check of a network share path (or of a probe id) is recorded and refused - never
asked of Windows.

  .venv\\Scripts\\python.exe tools\\http_guard_selftest.py     -> "ALL OK (N checks)" or every failed check, then "FAILED: x of N"

  0. the wiring: _this_pc_only is still the first before_request (tools/update_gate_selftest.py relies on it), one after_request;
     the test client turns %5C into a backslash exactly like the studio's server (the harness itself)
  a. H-03: the 7 URL shapes with %5C%5Cunc.invalid%5Cs (a script, its voice.mp3, a format - plain, addon:, builtin: -, a style's
     poster, an add-on's poster) answer 404 and look at no network share path - sent by a script on this PC, by the page and by
     another site alike; each route's own id check refuses such an id (and a drive id C:..., a script id "_...") before the disk
  b. L-01: another web site's <img> of /api/gta6 (cross-site, Sec-Fetch-Dest image) -> 403, its handler never runs - and the same
     for every GET route of the studio (a same-site one too)
  c. a same-site GET (another port of this PC) of /api/version -> 403
  d. the page's own GET (same-origin), a typed URL / bookmark (none) and one with no Sec-Fetch header (curl, Python, app.open,
     autoupdate, the bug report) of /api/version -> 200; /ideation's own frames (/niche, /scripts, /voices) -> 200
  e. a link on another site (navigate + document) to / and /gta6 -> 200, and to every page; the same in a frame (navigate +
     iframe) -> 403; a link to /api/, /media/, /user_styles/ or /addons/<x>/ -> 403; HEAD / OPTIONS from another site -> 403
  f. L-02: Host x.localhost:8765 -> 403; localhost, 127.0.0.1 and [::1] on :8765 -> 200
  g. a POST with Origin http://x.localhost:8765 -> 403 (and the rebinding case: Host + Origin x.localhost); the page's own POST -> 200
  h. the real ids still answer 200: a script, its voice.mp3, formats (plain, addon:, gta6:, builtin:), a style's poster (a reaped
     style and an Animation Builder id), an add-on's poster
  i. M-02: nosniff, X-Frame-Options SAMEORIGIN and CSP frame-ancestors 'self'; object-src 'none'; base-uri 'self' on /,
     /static/i18n.js, /ideation, an API answer, a refused one and a 404; /media/<slug>/x.jpg inline + sandbox; x.mp4 (a range
     and a 304 too), x.webm and x.mp3 inline WITHOUT the sandbox (review 2026-11-23: a video / sound opened in its own tab loads
     again from the studio - sandboxed, that request came from no origin and was refused; tools/media_tab_selftest.py plays them
     in a real browser) - a request from no origin is still refused; x.html, x.svg, x.xml, x.xhtml and x.js attachment (their
     file name kept) + sandbox
  j. a bad registry (mimetypes maps .js, .css, .json, .svg, the fonts, .mp4, .webm, .mp3, .wav, .m4a and .html to text/plain
     before the studio loads): /static/*.js is still served as text/javascript, the css as text/css, ... (the studio pins the
     types when it loads)
  k. Cache-Control unchanged: no-cache, must-revalidate on html, js, css and the i18n texts; not on a picture or a video"""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import builtins, json, mimetypes, os, shutil, socket, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
N, FAILED = [0], []
TMP = tempfile.mkdtemp(prefix="http_guard_selftest_")
BASE = "http://localhost:8765"
CSP = {"frame-ancestors": "frame-ancestors 'self'", "object-src": "object-src 'none'", "base-uri": "base-uri 'self'"}
PINS = {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml",
        ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".mp4": "video/mp4", ".html": "text/html",   # (the plan's list)
        ".webm": "video/webm", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4"}   # (+ the review's: never sandboxed)


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILED.append(what); print(f"  FAIL {what}"); return False
    print(f"  ok  {what}")
    return True


# ------------------------------------------------------------------ before the studio loads: its folders, the network, the registry
for _k, _sub in (("YTA_SCRIPT_LAB", "lab"), ("YTA_USER_STYLES", "user_styles"), ("YTA_AUTOPILOT_DIR", "autopilot"),
                 ("YTA_ANIMBUILDER_DIR", "animbuilder"), ("YTA_VIDEOPOST_DIR", "videopost"), ("YTA_LIVE_MEMORY_DIR", "live"),
                 ("YTA_SMARTLIB_DIR", "smart"), ("YTA_TEAM_HOME", "team")):
    os.environ[_k] = os.path.join(TMP, _sub)                       # every folder the studio writes: this test's own
os.environ["YTA_NO_AUTOPILOT"] = "1"                               # no background loop when app.server is imported
os.environ["YTA_CLOUDKEYS_ENV"] = os.path.join(TMP, "cloud.env")   # no cloud key: no RunPod sweep when the cloud tab loads
for _k in ("RUNPOD_API_KEY", "VAST_API_KEY"):
    os.environ.pop(_k, None)
os.makedirs(os.path.join(TMP, "tmp"))
tempfile.tempdir = os.path.join(TMP, "tmp")                        # (the Script Reaper's start-up sweep of old uploads: only here)


def _no_net(*a, **k):
    raise OSError("network is off in this selftest")


socket.socket.connect = socket.socket.connect_ex = _no_net        # nothing here may reach the network
for _ext in PINS:
    mimetypes.add_type("text/plain", _ext)                         # a bad Windows registry (mimetypes reads it at its first use)

SEEN = []                                                          # every network share path / probe id a file check was asked for


def _bad(p):
    try:
        s = os.fsdecode(os.fspath(p))
    except TypeError:                                              # (a file descriptor)
        return False
    return s.startswith(("\\\\", "//")) or "unc.invalid" in s or "h03probe" in s


def _watch(fn, refuse):
    def w(*a, **k):
        p = a[0] if a else (k.get("path") if "path" in k else k.get("file"))
        if p is not None and _bad(p):
            SEEN.append(os.fsdecode(os.fspath(p)))
            return refuse()                                        # never asked of Windows (it would open the share)
        return fn(*a, **k)
    w.__wrapped__ = fn
    return w


def _gone(*a):
    raise FileNotFoundError("refused by the selftest: a network share path")


os.path.exists = _watch(os.path.exists, lambda: False)
os.path.isfile = _watch(os.path.isfile, lambda: False)
os.path.isdir = _watch(os.path.isdir, lambda: False)
os.stat = _watch(os.stat, _gone)
os.listdir = _watch(os.listdir, _gone)
os.scandir = _watch(os.scandir, _gone)
builtins.open = _watch(builtins.open, _gone)


def put(p, data=b"x"):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with builtins.open(p, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("utf-8"))


SAME = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty"}           # the page's own fetch()
SAME_IMG = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "image"}    # the page's <img> / <video>
SAME_AUDIO = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "audio"}
SAME_FRAME = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "iframe"}  # /ideation's frames
TYPED = {"Sec-Fetch-Site": "none", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document"}         # typed / bookmark / app.open
X_IMG = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "image", "Referer": "https://evil.example/"}
X_NAV = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document", "Referer": "https://evil.example/"}
X_FRAME = {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "iframe", "Referer": "https://evil.example/"}
S_IMG = {"Sec-Fetch-Site": "same-site", "Sec-Fetch-Mode": "no-cors", "Sec-Fetch-Dest": "image", "Referer": "http://localhost:3000/"}
S_FETCH = {"Sec-Fetch-Site": "same-site", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "empty", "Origin": "http://localhost:3000"}
NOT_PAGES = ("/api/", "/media/", "/user_styles/", "/addons/")


def csp_of(r):
    return {d.strip().split(" ", 1)[0]: d.strip() for d in (r.headers.get("Content-Security-Policy") or "").split(";") if d.strip()}


def framed_ok(r, sandbox=False):
    """the 3 headers of every answer (+ sandbox on /media only)"""
    c = csp_of(r)
    return (r.headers.get("X-Content-Type-Options") == "nosniff" and r.headers.get("X-Frame-Options") == "SAMEORIGIN"
            and all(c.get(k) == v for k, v in CSP.items()) and (("sandbox" in c) == sandbox))


try:
    from flask import request                                       # noqa: E402
    from werkzeug.exceptions import NotFound                        # noqa: E402
    from app import server, jobs                                    # noqa: E402
    from app import scripts_api as SA, addons_api as AA              # noqa: E402
    from studio import scripter as SC, addons as A, gta6 as G6      # noqa: E402
    C = server.app.test_client()

    def call(path, h=None, method="GET", base=BASE, **kw):
        r = C.open(path, method=method, headers=dict(h or {}), base_url=base, buffered=True, **kw)
        r.close()                                                   # (no file of the temp folder stays open)
        return r

    # ------------------------------------------------------------------ the fakes (temp folders only)
    LAB = os.environ["YTA_SCRIPT_LAB"]
    SID, CID = "11221530-real-script", "11221530-real-format"
    put(os.path.join(LAB, "scripts", SID, "script.md"), "# Real script\nA script about the deep sea, long enough to count.\n")
    put(os.path.join(LAB, "scripts", SID, "meta.json"), json.dumps({"title": "Real script", "created": 1}))
    VOICE = b"ID3\x03\x00\x00\x00\x00\x00\x00" + bytes(range(64))
    put(os.path.join(LAB, "scripts", SID, "voice.mp3"), VOICE)
    put(os.path.join(LAB, "catalogs", CID, "catalog.json"), json.dumps({"name": "Real format", "topic_ideas": []}))
    put(os.path.join(LAB, "catalogs", "_builtin", "fact", "catalog.json"), json.dumps({"name": "Odd Fact Answer", "builtin": True}))
    SC.ROOT = TMP                                                   # addon: formats -> <TMP>/library/addons/<id>/catalog.json
    put(os.path.join(TMP, "library", "addons", "real_addon", "catalog.json"), json.dumps({"name": "Add-on format"}))
    G6.FORMATS_D = os.path.join(TMP, "gta6formats")                 # gta6: formats -> <TMP>/gta6formats/<key>.json
    put(os.path.join(G6.FORMATS_D, "real_key.json"), json.dumps({"name": "GTA 6 format"}))
    US = os.environ["YTA_USER_STYLES"]
    JPG = b"\xff\xd8\xff\xe0" + bytes(32) + b"\xff\xd9"
    for sid in ("my_style_1", "Ab-Style_2"):
        put(os.path.join(US, sid, "poster.jpg"), JPG)
    A.MARKET = os.path.join(TMP, "market")                          # the add-ons market folder of this test
    put(os.path.join(A.MARKET, "real_addon", "poster.jpg"), JPG)
    jobs.PROJ = os.path.join(TMP, "projects")
    MP4 = b"\x00\x00\x00\x18ftypmp42" + bytes(40)
    MEDIA = {"x.mp4": MP4, "x.webm": b"\x1aE\xdf\xa3" + bytes(40), "x.mp3": b"ID3\x03\x00\x00\x00\x00\x00\x00" + bytes(40), "x.jpg": JPG,
             "x.html": b"<html><script>parent.alert(1)</script></html>",
             "x.svg": b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>', "x.xml": b"<a/>",
             "x.xhtml": b'<html xmlns="http://www.w3.org/1999/xhtml"/>', "x.js": b"alert(1)"}
    for n, b in MEDIA.items():
        put(os.path.join(jobs.PROJ, "hg-slug", n), b)

    # ================================================================== 0. the wiring
    print("0. the wiring")
    ok([f.__name__ for f in server.app.before_request_funcs[None]][:3] == ["_this_pc_only", "_update_gate", "_count_in"],
       "app.server: _this_pc_only is still the first before_request, then _update_gate, _count_in")
    ok(len(server.app.after_request_funcs.get(None, [])) == 1, "app.server: ONE after_request sets every answer's headers")
    n0 = len(SEEN)
    probe = os.path.exists("\\\\unc.invalid\\s\\x") or os.path.isfile("\\\\unc.invalid\\s\\x")
    ok(probe is False and len(SEEN) == n0 + 2, "the harness: a network share path is recorded and refused, never asked of Windows")
    del SEEN[:]
    with server.app.test_request_context("/api/scripts/script/%5C%5Cunc.invalid%5Cs"):
        va = dict(request.view_args or {})
    ok(va == {"sid": "\\\\unc.invalid\\s"}, f"the harness: %5C reaches the route as a backslash, as with the studio's server ({va})")

    # ================================================================== a. H-03: a network share path as an id
    print("a. H-03: an id that is a network share path (%5C) - 404, no file check")
    U = "%5C%5Cunc.invalid%5Cs"
    SHAPES = [f"/api/scripts/script/{U}", f"/api/scripts/script/{U}/voice.mp3", f"/api/scripts/catalog/{U}",
              f"/api/scripts/catalog/addon:{U}", f"/api/scripts/catalog/builtin:{U}", f"/user_styles/{U}/poster.jpg",
              f"/addons/{U}/poster.jpg"]
    for u in SHAPES:
        got = []
        for h in (None, SAME, X_IMG):
            n0 = len(SEEN)
            got.append((call(u, h).status_code, SEEN[n0:][:1]))
        ok(all(s == 404 and not seen for s, seen in got), f"GET {u} (no header / the page / another site's <img>) -> 404, no share "
                                                          f"path looked at {got}")
    BAD, DRIVE = "\\\\unc.invalid\\s", "C:h03probe"
    for bad in (BAD, DRIVE):
        for name, fn, args in (("script", SA.script, (bad,)), ("voice.mp3", SA.voice_file, (bad,)), ("format", SA.catalog, (bad,)),
                               ("addon: format", SA.catalog, ("addon:" + bad,)), ("builtin: format", SA.catalog, ("builtin:" + bad,)),
                               ("gta6: format", SA.catalog, ("gta6:" + bad,)), ("style file", server.user_style_file, (bad, "poster.jpg")),
                               ("add-on file", AA.addon_file, (bad, "poster.jpg"))):
            n0 = len(SEEN)
            with server.app.test_request_context("/"):
                try:
                    fn(*args)
                    res = "answered"
                except NotFound:
                    res = "404"
            ok(res == "404" and len(SEEN) == n0, f"the route's own id check ({name}, {bad!r}; the guard bypassed) -> 404 before any "
                                                 f"file check ({res}, {SEEN[n0:][:1]})")
    for u in (f"/api/scripts/script/{DRIVE}", f"/api/scripts/script/{DRIVE}/voice.mp3", f"/api/scripts/catalog/{DRIVE}",
              f"/api/scripts/catalog/addon:{DRIVE}", f"/api/scripts/catalog/builtin:{DRIVE}", f"/user_styles/{DRIVE}/poster.jpg",
              f"/addons/{DRIVE}/poster.jpg", "/api/scripts/script/_h03probe", "/api/scripts/script/_h03probe/voice.mp3"):
        n0 = len(SEEN)
        r = call(u, SAME)
        ok(r.status_code == 404 and len(SEEN) == n0, f"GET {u} (a drive / reserved id, no backslash) -> 404, no file check "
                                                     f"({r.status_code}, {SEEN[n0:][:1]})")

    # ================================================================== b. c. e. every GET route, handlers replaced by a recorder
    print("b. L-01: another web site's GET - refused before any handler runs")
    RAN, saved = [], dict(server.app.view_functions)

    def _stub(**kw):
        RAN.append(request.path)
        return "the handler ran"

    rules = []
    for rule in server.app.url_map.iter_rules():
        if "GET" in (rule.methods or ()):
            try:
                u = rule.build({a: "x" for a in rule.arguments}, append_unknown=False)[1]
            except Exception:                                       # noqa: BLE001
                u = None
            if u:
                rules.append(u)
    try:
        for ep in saved:
            server.app.view_functions[ep] = _stub
        r = call("/api/gta6", X_IMG)
        ok(r.status_code == 403 and RAN == [], f"another site's <img> of /api/gta6 -> 403, the GTA 6 refreshes never start "
                                               f"({r.status_code}, ran {RAN})")
        del RAN[:]
        bad = [(u, call(u, X_IMG).status_code) for u in rules]
        bad = [x for x in bad if x[1] != 403]
        ok(len(rules) > 100 and not bad and RAN == [], f"every GET route ({len(rules)}): another site's <img> -> 403, no handler ran "
                                                       f"({bad[:4]}, ran {RAN[:3]})")
        del RAN[:]
        bad = [(u, call(u, S_IMG).status_code) for u in rules]
        bad = [x for x in bad if x[1] != 403]
        ok(not bad and RAN == [], f"every GET route: a same-site <img> (another port of this PC) -> 403 ({bad[:4]}, ran {RAN[:3]})")
        print("e. a link from another site opens a page - never a frame, never an API or a file")
        del RAN[:]
        pages = [u for u in rules if not u.startswith(NOT_PAGES)]
        bad = [(u, call(u, X_NAV).status_code) for u in pages]
        bad = [x for x in bad if x[1] != 200]
        ok(len(pages) >= 12 and "/" in pages and "/gta6" in pages and not bad and len(RAN) == len(pages),
           f"a link (navigate + document) to each of the {len(pages)} pages -> 200 ({bad[:4]})")
        del RAN[:]
        bad = [(u, call(u, X_FRAME).status_code) for u in pages]
        bad = [x for x in bad if x[1] != 403]
        ok(not bad and RAN == [], f"the same pages in another site's frame (navigate + iframe) -> 403 ({bad[:4]}, ran {RAN[:3]})")
        other = [u for u in rules if u.startswith(NOT_PAGES)]
        bad = [(u, call(u, X_NAV).status_code) for u in other]
        bad = [x for x in bad if x[1] != 403]
        ok(len(other) > 80 and not bad and RAN == [], f"a link to each of the {len(other)} /api/, /media/, /user_styles/, /addons/<x>/ "
                                                      f"URLs -> 403 ({bad[:4]}, ran {RAN[:3]})")
        h_ = call("/api/version", X_IMG, method="HEAD").status_code
        o_ = call("/api/version", dict(X_IMG, Origin="https://evil.example"), method="OPTIONS").status_code
        ok(h_ == 403 and o_ == 403 and RAN == [], f"HEAD / OPTIONS from another site -> 403 ({h_}, {o_})")
    finally:
        server.app.view_functions.clear()
        server.app.view_functions.update(saved)

    print("c. d. the studio's own callers")
    r = call("/api/version", S_FETCH)
    ok(r.status_code == 403, f"a same-site fetch of /api/version (a page on another port of this PC) -> 403 ({r.status_code})")
    for h, who in ((SAME, "the page itself (same-origin)"), (TYPED, "a typed URL / bookmark (none)"),
                   (None, "no Sec-Fetch header: curl, Python, app.open, autoupdate, the bug report")):
        r = call("/api/version", h)
        ok(r.status_code == 200 and "loaded" in (r.get_json() or {}), f"GET /api/version by {who} -> 200 ({r.status_code})")
    for u in ("/niche?embed=1", "/scripts?embed=1", "/voices?embed=1"):
        r = call(u, SAME_FRAME)
        ok(r.status_code == 200 and b"<html" in r.data.lower(), f"/ideation's own frame {u} (same-origin iframe) -> 200, the page "
                                                               f"({r.status_code})")
    for u in ("/", "/gta6"):
        r = call(u, X_NAV)
        ok(r.status_code == 200 and b"<html" in r.data.lower(), f"a link on another site to {u} (navigate + document) -> 200, the "
                                                               f"page ({r.status_code})")
        r = call(u, X_FRAME)
        ok(r.status_code == 403, f"{u} in another site's frame (navigate + iframe) -> 403 ({r.status_code})")

    # ================================================================== f. g. L-02: *.localhost
    print("f. g. L-02: only localhost / 127.0.0.1 / [::1]")
    r = call("/api/version", base="http://x.localhost:8765")
    ok(r.status_code == 403, f"Host x.localhost:8765 -> 403 ({r.status_code})")
    for b in ("http://localhost:8765", "http://127.0.0.1:8765", "http://[::1]:8765"):
        r = call("/api/version", base=b)
        ok(r.status_code == 200, f"Host {b[7:]} -> 200 ({r.status_code})")
    r = call("/api/update/seen", {"Origin": "http://x.localhost:8765"}, method="POST", json={})
    ok(r.status_code == 403, f"a POST with Origin http://x.localhost:8765 -> 403 ({r.status_code})")
    r = call("/api/update/seen", {"Origin": "http://x.localhost:8765", "Sec-Fetch-Site": "same-origin"}, method="POST",
             base="http://x.localhost:8765", json={})
    ok(r.status_code == 403, f"the rebinding case: Host + Origin x.localhost:8765, same-origin -> 403 ({r.status_code})")
    r = call("/api/update/seen", {"Origin": "http://localhost:8765", "Sec-Fetch-Site": "same-origin"}, method="POST", json={})
    ok(r.status_code == 200, f"the page's own POST (Origin http://localhost:8765) still works -> 200 ({r.status_code})")

    # ================================================================== h. the real ids
    print("h. the real ids still answer")
    n0 = len(SEEN)
    r = call(f"/api/scripts/script/{SID}", SAME)
    ok(r.status_code == 200 and (r.get_json() or {}).get("meta", {}).get("id") == SID and (r.get_json() or {}).get("meta", {}).get("has_voice"),
       f"GET /api/scripts/script/{SID} -> 200, the script ({r.status_code})")
    r = call(f"/api/scripts/script/{SID}/voice.mp3", SAME_AUDIO)
    ok(r.status_code == 200 and r.data == VOICE, f"its voice.mp3 -> 200, the file ({r.status_code})")
    for cid, name in ((CID, "Real format"), ("addon:real_addon", "Add-on format"), ("gta6:real_key", "GTA 6 format"),
                      ("builtin:fact", "Odd Fact Answer")):
        r = call(f"/api/scripts/catalog/{cid}", SAME)
        ok(r.status_code == 200 and (r.get_json() or {}).get("name") == name and (r.get_json() or {}).get("id") == cid,
           f"GET /api/scripts/catalog/{cid} -> 200, the format ({r.status_code})")
    for u in ("/user_styles/my_style_1/poster.jpg", "/user_styles/Ab-Style_2/poster.jpg", "/addons/real_addon/poster.jpg"):
        r = call(u, SAME_IMG)
        ok(r.status_code == 200 and r.data == JPG and r.mimetype == "image/jpeg", f"GET {u} -> 200, the picture ({r.status_code})")
    ok(len(SEEN) == n0, f"...and none of them looked at a share path ({SEEN[n0:][:2]})")

    # ================================================================== i. j. k. M-02: the headers + the pinned types
    print("i. M-02: the headers of every answer")
    for u, h in (("/", None), ("/static/i18n.js", SAME), ("/ideation", TYPED), ("/api/version", SAME), ("/api/version", X_IMG),
                 ("/nothing-here", None)):
        r = call(u, h)
        ok(framed_ok(r), f"{u} ({r.status_code}): nosniff, X-Frame-Options SAMEORIGIN, CSP frame-ancestors 'self'; object-src 'none'; "
                         f"base-uri 'self' ({r.headers.get('Content-Security-Policy')!r}, {r.headers.get('X-Frame-Options')!r})")
    for n, sb in (("x.mp4", False), ("x.webm", False), ("x.mp3", False), ("x.jpg", True)):
        for h in (SAME_IMG, TYPED):
            r = call(f"/media/hg-slug/{n}", h)
            cd = r.headers.get("Content-Disposition") or ""
            ok(r.status_code == 200 and r.data == MEDIA[n] and framed_ok(r, sandbox=sb) and cd.startswith("inline"),
               f"/media/<slug>/{n} ({r.mimetype}, {h['Sec-Fetch-Dest']}): inline (it plays / shows), the 3 headers, "
               + ("CSP sandbox" if sb else "NO sandbox (its own tab loads it again from the studio)")
               + f" ({r.status_code}, {cd!r}, {r.headers.get('Content-Security-Policy')!r})")
    r = call("/media/hg-slug/x.mp4", dict(SAME_IMG, Range="bytes=0-7"))
    ok(r.status_code == 206 and r.data == MP4[:8] and (r.headers.get("Content-Disposition") or "").startswith("inline")
       and framed_ok(r), f"/media/<slug>/x.mp4 with a Range (the player seeking) -> 206, inline, no sandbox ({r.status_code})")
    et = call("/media/hg-slug/x.mp4", TYPED).headers.get("ETag")
    r = call("/media/hg-slug/x.mp4", dict(TYPED, **{"If-None-Match": et or "-"}))
    ok(bool(et) and r.status_code == 304 and framed_ok(r), f"a 304 of x.mp4 (its tab reloaded): no sandbox either - the browser "
                                                         f"would keep it for the cached video ({r.status_code}, "
                                                         f"{r.headers.get('Content-Security-Policy')!r})")
    PLAYER = {"Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "cors", "Sec-Fetch-Dest": "video", "Range": "bytes=0-7"}
    for n in ("x.mp4", "x.webm", "x.mp3"):
        r = call(f"/media/hg-slug/{n}", PLAYER)
        ok(r.status_code == 206 and r.data == MEDIA[n][:8], f"the player page's own request for {n} (same-origin, as an unsandboxed "
                                                           f"tab sends it) -> 206 ({r.status_code})")
    r = call("/media/hg-slug/x.mp4", dict(PLAYER, **{"Sec-Fetch-Site": "cross-site", "Origin": "null"}))
    ok(r.status_code == 403, f"...the guard is unchanged: the same request from no origin (a sandboxed page, another site) -> 403 "
                             f"({r.status_code})")
    for n in ("x.html", "x.svg", "x.xml", "x.xhtml", "x.js"):
        r = call(f"/media/hg-slug/{n}", TYPED)
        cd = r.headers.get("Content-Disposition") or ""
        ok(r.status_code == 200 and r.data == MEDIA[n] and framed_ok(r, sandbox=True) and cd.startswith("attachment") and n in cd,
           f"/media/<slug>/{n} ({r.mimetype}): a download (attachment, its name kept), CSP sandbox - never a page of the studio "
           f"({r.status_code}, {cd!r})")
    r = call("/media/hg-slug/missing.html", TYPED)
    ok(r.status_code == 404 and "sandbox" in csp_of(r) and not (r.headers.get("Content-Disposition") or "").startswith("attachment"),
       f"a missing /media file: its 404 page shows (sandbox, no download) ({r.status_code})")

    print("j. a bad registry: the studio pins the types")
    got = {e: mimetypes.guess_type("x" + e)[0] for e in PINS}
    ok(got == PINS, f"mimetypes after the studio loaded: {got}")
    vids = sorted(f for f in os.listdir(os.path.join(ROOT, "app", "static", "styles")) if f.endswith(".mp4"))[:1]
    served = [("/static/i18n.js", "text/javascript"), ("/static/copytext.js", "text/javascript"), ("/static/theme.css", "text/css"),
              ("/static/i18n/en.json", "application/json"), ("/static/px/PressStart2P.ttf", "font/ttf"), ("/", "text/html"),
              ("/media/hg-slug/x.svg", "image/svg+xml"), ("/media/hg-slug/x.mp4", "video/mp4"), ("/media/hg-slug/x.webm", "video/webm"),
              ("/media/hg-slug/x.mp3", "audio/mpeg")]
    served += [(f"/static/styles/{v}", "video/mp4") for v in vids]
    for u, want in served:
        r = call(u, SAME)
        ok(r.status_code == 200 and r.mimetype == want, f"{u} is served as {want} ({r.status_code}, {r.mimetype})")

    print("k. Cache-Control unchanged (with that bad registry too: the pinned types keep the rule)")
    for u in ("/", "/ideation", "/static/i18n.js", "/static/theme.css", "/static/i18n/en.json"):
        r = call(u, SAME)
        ok(r.headers.get("Cache-Control") == "no-cache, must-revalidate", f"{u}: no-cache, must-revalidate "
                                                                          f"({r.headers.get('Cache-Control')!r})")
    for u in ("/static/px/emerald.png", "/media/hg-slug/x.mp4"):
        r = call(u, SAME_IMG)
        ok(r.status_code == 200 and r.headers.get("Cache-Control") != "no-cache, must-revalidate",
           f"{u}: not forced to revalidate ({r.headers.get('Cache-Control')!r})")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if FAILED:
    print(f"FAILED: {len(FAILED)} of {N[0]} checks")
    sys.exit(1)
print(f"ALL OK ({N[0]} checks)")
